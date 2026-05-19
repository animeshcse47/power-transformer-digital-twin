"""
sensor_simulator.py — Physics-based sensor data simulator for a Power Transformer Digital Twin.

Simulates minute-by-minute (or tick-by-tick) sensor readings for a 11kV power transformer,
following IEEE C57.91 thermal model logic. Supports fault injection for:
  - Overheating   : top-oil temperature spike above 100°C
  - Partial Discharge : C2H2 rises, power factor drops
  - Overload      : load current > 500A, temperature rises

Output is appended to data/sensor_log.csv and exposed via FastAPI GET /sensor/live.
"""

import os
import csv
import math
import random
import time
from datetime import datetime
from pathlib import Path

# Allow running standalone or imported from api/
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulator.config import (
    NORMAL_RANGES, FAULT_THRESHOLDS, CSV_PATH,
    THETA_OIL_RATED, DELTA_THETA_WINDING_RATED,
    TAU_OIL, TAU_WINDING, N_OIL, M_WINDING, THETA_AMBIENT,
    FAULT_DURATION_TICKS
)

# ─── State ────────────────────────────────────────────────────────────────────
_current_fault: str | None = None   # "overheating" | "partial_discharge" | "overload" | None
_fault_ticks_remaining: int = 0
_tick_count: int = 0

# Persistent state for thermal model (IEEE C57.91)
_top_oil_temp: float = 65.0         # initial top-oil temperature (°C)
_winding_temp: float = 75.0         # initial winding temperature (°C)
_insulation_resistance: float = 1800.0  # initial insulation resistance (MΩ)

# Latest reading cache (used by /sensor/live)
_latest_reading: dict = {}


def _noise(value: float, pct: float = 0.02) -> float:
    """
    Add Gaussian noise to a value.
    pct: fraction of value as std-dev (default 2%).
    Electrical sensors always have measurement noise; this models it realistically.
    """
    return value + random.gauss(0, value * pct)


def _clamp(value: float, lo: float, hi: float) -> float:
    """Clamp a value between lo and hi."""
    return max(lo, min(hi, value))


def _ieee_top_oil_rise(load_ratio: float) -> float:
    """
    Compute top-oil temperature rise above ambient using IEEE C57.91 thermal model.

    The top-oil rise at rated load (THETA_OIL_RATED) is scaled by load ratio
    raised to the oil exponent N_OIL (0.8 for ONAN cooling).

    Args:
        load_ratio: per-unit load (e.g. 0.8 for 80% load)

    Returns:
        Top-oil temperature rise (°C) above ambient.
    """
    return THETA_OIL_RATED * (load_ratio ** N_OIL)


def _ieee_winding_gradient(load_ratio: float) -> float:
    """
    Compute winding-to-oil temperature gradient using IEEE C57.91.

    The hot-spot gradient at rated load (DELTA_THETA_WINDING_RATED) is scaled
    by load ratio raised to the winding exponent M_WINDING (0.8 for ONAN).

    Args:
        load_ratio: per-unit load

    Returns:
        Winding-to-oil gradient (°C).
    """
    return DELTA_THETA_WINDING_RATED * (load_ratio ** M_WINDING)


def _update_thermal_state(load_ratio: float, fault: str | None) -> tuple[float, float]:
    """
    Update top-oil and winding temperatures using a simplified IEEE C57.91
    first-order thermal model with exponential approach to steady state.

    Args:
        load_ratio: current per-unit load
        fault: active fault name or None

    Returns:
        (top_oil_temp, winding_temp) in °C
    """
    global _top_oil_temp, _winding_temp

    # Steady-state targets
    oil_rise_ss = _ieee_top_oil_rise(load_ratio)
    winding_grad_ss = _ieee_winding_gradient(load_ratio)

    top_oil_ss = THETA_AMBIENT + oil_rise_ss
    winding_ss = top_oil_ss + winding_grad_ss

    # Fault overrides
    if fault == "overheating":
        top_oil_ss += random.uniform(25, 40)   # spike above 100°C
        winding_ss += random.uniform(30, 50)
    elif fault == "overload":
        top_oil_ss += random.uniform(15, 25)
        winding_ss += random.uniform(20, 35)

    # Exponential approach (dt = 1 tick ≈ 1 minute for thermal model)
    dt = 1.0  # minutes per tick
    alpha_oil     = 1 - math.exp(-dt / TAU_OIL)
    alpha_winding = 1 - math.exp(-dt / TAU_WINDING)

    _top_oil_temp += alpha_oil     * (top_oil_ss - _top_oil_temp)
    _winding_temp += alpha_winding * (winding_ss  - _winding_temp)

    return _noise(_top_oil_temp, 0.01), _noise(_winding_temp, 0.01)


def _update_insulation(fault: str | None) -> float:
    """
    Model insulation resistance degradation over time.

    Insulation degrades slowly under normal conditions (Arrhenius aging model
    simplified to linear drift). Partial discharge accelerates degradation.

    Args:
        fault: active fault name or None

    Returns:
        Current insulation resistance (MΩ)
    """
    global _insulation_resistance

    # Normal aging: ~0.05 MΩ per tick
    degradation = 0.05
    if fault == "partial_discharge":
        degradation = random.uniform(5.0, 15.0)   # rapid degradation
    elif fault == "overheating":
        degradation = random.uniform(1.0, 3.0)    # thermal aging

    _insulation_resistance = max(50.0, _insulation_resistance - degradation)
    return _noise(_insulation_resistance, 0.005)


def generate_reading() -> dict:
    """
    Generate one tick of sensor readings for the transformer.

    Combines IEEE C57.91 thermal model with realistic noise and fault injection.
    All parameters reflect real electrical/chemical measurements used in
    transformer condition monitoring per IEC 60076 and IEC 60599.

    Returns:
        dict with all sensor parameters + timestamp + fault_label
    """
    global _current_fault, _fault_ticks_remaining, _tick_count, _latest_reading

    _tick_count += 1

    # ── Fault tick countdown ──────────────────────────────────────────────────
    if _fault_ticks_remaining > 0:
        _fault_ticks_remaining -= 1
        if _fault_ticks_remaining == 0:
            _current_fault = None

    fault = _current_fault

    # ── Load percentage (40–100%, slow random walk) ───────────────────────────
    # Transformer load varies with grid demand; modelled as bounded random walk
    base_load = _clamp(
        random.gauss(70, 10),
        NORMAL_RANGES["load_percentage"]["min"],
        NORMAL_RANGES["load_percentage"]["max"]
    )
    if fault == "overload":
        base_load = _clamp(random.uniform(95, 115), 40, 115)
    load_pct = round(base_load, 2)
    load_ratio = load_pct / 100.0

    # ── Temperatures (IEEE C57.91) ────────────────────────────────────────────
    top_oil_temp, winding_temp = _update_thermal_state(load_ratio, fault)
    top_oil_temp = round(_clamp(top_oil_temp, 20, 150), 2)
    winding_temp = round(_clamp(winding_temp, 20, 180), 2)

    # ── Load current (A) ─────────────────────────────────────────────────────
    # Rated current ~400A at 100% load; scales linearly with load
    rated_current = 400.0
    load_current = _noise(rated_current * load_ratio, 0.02)
    if fault == "overload":
        load_current = _noise(random.uniform(510, 580), 0.01)
    load_current = round(_clamp(load_current, 0, 700), 2)

    # ── Voltage (kV) — 11kV ± 5% ─────────────────────────────────────────────
    # Voltage is regulated by tap changer; small fluctuations are normal
    voltage = round(_noise(11.0, 0.015), 3)

    # ── Power factor ─────────────────────────────────────────────────────────
    # Power factor degrades with partial discharge (dielectric losses increase)
    pf_base = random.uniform(0.90, 0.98)
    if fault == "partial_discharge":
        pf_base = random.uniform(0.72, 0.82)
    power_factor = round(_clamp(pf_base, 0.5, 1.0), 4)

    # ── Dissolved Gas Analysis (DGA) — IEC 60599 ─────────────────────────────
    # H2 (hydrogen): produced by partial discharge and thermal faults
    h2_base = random.uniform(20, 80)
    if fault == "overheating":
        h2_base = random.uniform(200, 450)
    elif fault == "partial_discharge":
        h2_base = random.uniform(150, 350)
    dissolved_gas_H2 = round(_clamp(_noise(h2_base, 0.05), 0, 1000), 2)

    # C2H2 (acetylene): key arcing indicator — even small amounts are significant
    c2h2_base = random.uniform(0.1, 0.8)
    if fault == "partial_discharge":
        c2h2_base = random.uniform(3.5, 8.0)
    elif fault == "overheating":
        c2h2_base = random.uniform(1.5, 4.0)
    dissolved_gas_C2H2 = round(_clamp(_noise(c2h2_base, 0.05), 0, 50), 3)

    # ── Vibration RMS (mm/s) ──────────────────────────────────────────────────
    # Core vibration at 100/120 Hz; increases with overload or mechanical faults
    vib_base = random.uniform(0.5, 2.5)
    if fault == "overload":
        vib_base = random.uniform(3.5, 6.0)
    vibration_rms = round(_clamp(_noise(vib_base, 0.05), 0, 20), 3)

    # ── Insulation resistance (MΩ) ────────────────────────────────────────────
    insulation_resistance = round(_update_insulation(fault), 2)

    # ── Fault label (ground truth for ML training) ────────────────────────────
    fault_label = 0
    if fault == "overheating":
        fault_label = 1
    elif fault == "partial_discharge":
        fault_label = 2
    elif fault == "overload":
        fault_label = 3

    reading = {
        "timestamp":             datetime.utcnow().isoformat(),
        "tick":                  _tick_count,
        "top_oil_temperature":   top_oil_temp,
        "winding_temperature":   winding_temp,
        "load_current":          load_current,
        "voltage":               voltage,
        "power_factor":          power_factor,
        "dissolved_gas_H2":      dissolved_gas_H2,
        "dissolved_gas_C2H2":    dissolved_gas_C2H2,
        "vibration_rms":         vibration_rms,
        "insulation_resistance": insulation_resistance,
        "load_percentage":       load_pct,
        "fault_label":           fault_label,
        "active_fault":          fault or "none",
    }

    _latest_reading = reading
    return reading


def inject_fault(fault_name: str) -> bool:
    """
    Inject a named fault scenario into the simulator.

    Fault scenarios correspond to real transformer failure modes:
      - overheating:        thermal runaway, often from cooling failure
      - partial_discharge:  dielectric degradation in insulation
      - overload:           excessive load current beyond rated capacity

    Args:
        fault_name: one of "overheating", "partial_discharge", "overload"

    Returns:
        True if fault was accepted, False if unknown fault name.
    """
    global _current_fault, _fault_ticks_remaining

    valid = {"overheating", "partial_discharge", "overload"}
    if fault_name not in valid:
        return False

    _current_fault = fault_name
    _fault_ticks_remaining = FAULT_DURATION_TICKS
    return True


def get_latest_reading() -> dict:
    """
    Return the most recently generated sensor reading.
    Used by the FastAPI /sensor/live endpoint.
    """
    if not _latest_reading:
        return generate_reading()
    return _latest_reading


def append_to_csv(reading: dict) -> None:
    """
    Append a sensor reading dict to the CSV log file.

    The CSV file is the primary data store for ML training and history queries.
    Creates the file with headers if it does not exist.

    Args:
        reading: sensor reading dict from generate_reading()
    """
    path = Path(CSV_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)

    file_exists = path.exists() and path.stat().st_size > 0
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(reading.keys()))
        if not file_exists:
            writer.writeheader()
        writer.writerow(reading)


# ─── Standalone runner (for testing without FastAPI) ─────────────────────────
if __name__ == "__main__":
    print("Starting sensor simulator standalone (Ctrl+C to stop)...")
    while True:
        r = generate_reading()
        append_to_csv(r)
        print(r)
        time.sleep(5)
