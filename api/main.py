"""
api/main.py — FastAPI backend for the Power Transformer Digital Twin.

Exposes REST endpoints for:
  - Live sensor data (GET /sensor/live)
  - Sensor history from CSV (GET /sensor/history)
  - Fault classification (POST /ml/predict)
  - Health score (GET /ml/health)
  - Remaining Useful Life (GET /ml/rul)
  - Fault injection (POST /simulator/inject)

A background task runs every SIMULATOR_TICK_SECONDS seconds to:
  1. Generate a new sensor reading
  2. Append it to the CSV
  3. Run ML inference
  4. Trigger model retraining if needed
"""

import asyncio
import json
from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulator.config import CSV_PATH, SIMULATOR_TICK_SECONDS
from simulator.sensor_simulator import (
    generate_reading,
    append_to_csv,
    inject_fault,
    get_latest_reading,
)
from ml.fault_detector import (
    classify_fault,
    compute_health_score,
    predict_rul,
    maybe_retrain,
    _ensure_models_loaded,
)

# ─── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Power Transformer Digital Twin API",
    description="Real-time monitoring, fault detection, and predictive maintenance for a power transformer.",
    version="1.0.0",
)

# Allow React frontend (any origin in dev; restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Pydantic models ──────────────────────────────────────────────────────────

class FaultInjectionRequest(BaseModel):
    """Request body for POST /simulator/inject."""
    fault: str   # "overheating" | "partial_discharge" | "overload"


class SensorInput(BaseModel):
    """
    Optional manual sensor input for POST /ml/predict.
    If not provided, the latest live reading is used.
    """
    top_oil_temperature:   Optional[float] = None
    winding_temperature:   Optional[float] = None
    load_current:          Optional[float] = None
    voltage:               Optional[float] = None
    power_factor:          Optional[float] = None
    dissolved_gas_H2:      Optional[float] = None
    dissolved_gas_C2H2:    Optional[float] = None
    vibration_rms:         Optional[float] = None
    insulation_resistance: Optional[float] = None
    load_percentage:       Optional[float] = None


# ─── Background simulation loop ───────────────────────────────────────────────

_simulation_running = False


async def _simulation_loop():
    """
    Background coroutine that runs the sensor simulator every SIMULATOR_TICK_SECONDS.

    Each tick:
      1. Generates a new sensor reading (with IEEE C57.91 thermal model)
      2. Appends it to the CSV log
      3. Checks if ML models need retraining (sliding window)
    """
    global _simulation_running
    _simulation_running = True
    print(f"[SIM] Background simulation started (tick every {SIMULATOR_TICK_SECONDS}s)")

    while True:
        try:
            reading = generate_reading()
            append_to_csv(reading)
            maybe_retrain()
        except Exception as e:
            print(f"[SIM] Error in simulation loop: {e}")

        await asyncio.sleep(SIMULATOR_TICK_SECONDS)


@app.on_event("startup")
async def startup_event():
    """
    On startup:
      1. Ensure ML models are loaded (or bootstrapped)
      2. Start the background simulation loop
    """
    print("[API] Starting up Power Transformer Digital Twin API...")
    _ensure_models_loaded()
    asyncio.create_task(_simulation_loop())
    print("[API] Ready.")


# ══════════════════════════════════════════════════════════════════════════════
# SENSOR ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/sensor/live", tags=["Sensor"])
async def sensor_live():
    """
    Return the latest sensor reading from the transformer simulator.

    Includes all 10 sensor parameters plus timestamp, tick count,
    active fault name, and ground-truth fault label.
    """
    return get_latest_reading()


@app.get("/sensor/history", tags=["Sensor"])
async def sensor_history(n: int = 100):
    """
    Return the last N rows from the sensor CSV log as JSON.

    Args:
        n: number of rows to return (default 100, max 5000)

    Returns:
        List of sensor reading dicts ordered oldest-first.
    """
    n = min(n, 5000)
    path = Path(CSV_PATH)
    if not path.exists() or path.stat().st_size == 0:
        return []

    df = pd.read_csv(path).tail(n)
    return df.to_dict(orient="records")


# ══════════════════════════════════════════════════════════════════════════════
# ML ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/ml/predict", tags=["ML"])
async def ml_predict(sensor: SensorInput):
    """
    Run fault classification and anomaly detection on sensor input.

    If all fields are None, uses the latest live reading from the simulator.

    Returns:
        fault_type (str), fault_id (int), confidence (float),
        anomaly_score (float), is_anomaly (bool), probabilities (dict)
    """
    reading = get_latest_reading()

    # Override with any provided values
    provided = sensor.dict(exclude_none=True)
    reading.update(provided)

    # Ensure all feature keys exist
    _fill_defaults(reading)

    return classify_fault(reading)


@app.get("/ml/health", tags=["ML"])
async def ml_health():
    """
    Compute and return the current transformer health score.

    Health score (0–100%) is computed using a weighted deviation formula
    aligned with IEEE C57.91 condition assessment guidelines.

    Returns:
        health_score (float), risk_level (str: Healthy/Warning/Critical),
        penalties (dict of component penalties)
    """
    reading = get_latest_reading()
    _fill_defaults(reading)
    return compute_health_score(reading)


@app.get("/ml/rul", tags=["ML"])
async def ml_rul():
    """
    Predict Remaining Useful Life (RUL) based on insulation resistance trend.

    Uses linear regression on historical insulation_resistance values from the CSV.
    Estimates days until resistance reaches the fault threshold (200 MΩ).

    Returns:
        days_to_maintenance (float), trend_slope (float),
        current_insulation (float), fault_threshold (float), message (str)
    """
    return predict_rul()


# ══════════════════════════════════════════════════════════════════════════════
# SIMULATOR CONTROL ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

@app.post("/simulator/inject", tags=["Simulator"])
async def simulator_inject(body: FaultInjectionRequest):
    """
    Inject a fault scenario into the running simulator.

    Valid fault names:
      - "overheating"        — thermal runaway (top-oil > 100°C)
      - "partial_discharge"  — dielectric fault (C2H2 rise, PF drop)
      - "overload"           — excessive load current (> 500A)

    The fault persists for FAULT_DURATION_TICKS ticks (~1 minute).

    Args:
        body: FaultInjectionRequest with fault name

    Returns:
        success (bool), message (str), fault (str)
    """
    valid = {"overheating", "partial_discharge", "overload"}
    if body.fault not in valid:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown fault '{body.fault}'. Valid options: {sorted(valid)}"
        )

    success = inject_fault(body.fault)
    return {
        "success": success,
        "fault":   body.fault,
        "message": f"Fault '{body.fault}' injected successfully." if success else "Injection failed.",
    }


# ══════════════════════════════════════════════════════════════════════════════
# UTILITY
# ══════════════════════════════════════════════════════════════════════════════

def _fill_defaults(reading: dict) -> None:
    """
    Ensure all required sensor keys exist in a reading dict.
    Missing keys are filled with mid-range normal values.
    """
    defaults = {
        "top_oil_temperature":   70.0,
        "winding_temperature":   80.0,
        "load_current":          300.0,
        "voltage":               11.0,
        "power_factor":          0.95,
        "dissolved_gas_H2":      50.0,
        "dissolved_gas_C2H2":    0.5,
        "vibration_rms":         1.5,
        "insulation_resistance": 1500.0,
        "load_percentage":       70.0,
    }
    for k, v in defaults.items():
        if k not in reading or reading[k] is None:
            reading[k] = v


@app.get("/", tags=["Info"])
async def root():
    """API root — returns basic info."""
    return {
        "name":    "Power Transformer Digital Twin API",
        "version": "1.0.0",
        "docs":    "/docs",
    }
