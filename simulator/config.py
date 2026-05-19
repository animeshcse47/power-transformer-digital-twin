"""
config.py — Central configuration for all thresholds, weights, and parameters.
All values are based on IEEE C57.91 and IEC 60076 standards for power transformers.
"""

# ─── Sensor Normal Operating Ranges ───────────────────────────────────────────
NORMAL_RANGES = {
    "top_oil_temperature":      {"min": 60.0,  "max": 80.0,  "unit": "°C"},
    "winding_temperature":      {"min": 70.0,  "max": 90.0,  "unit": "°C"},
    "load_current":             {"min": 200.0, "max": 400.0, "unit": "A"},
    "voltage":                  {"min": 10.45, "max": 11.55, "unit": "kV"},   # 11kV ± 5%
    "power_factor":             {"min": 0.85,  "max": 0.99,  "unit": ""},
    "dissolved_gas_H2":         {"min": 0.0,   "max": 100.0, "unit": "ppm"},
    "dissolved_gas_C2H2":       {"min": 0.0,   "max": 1.0,   "unit": "ppm"},
    "vibration_rms":            {"min": 0.0,   "max": 2.8,   "unit": "mm/s"},
    "insulation_resistance":    {"min": 500.0, "max": 2000.0,"unit": "MΩ"},
    "load_percentage":          {"min": 40.0,  "max": 100.0, "unit": "%"},
}

# ─── Fault Thresholds ─────────────────────────────────────────────────────────
FAULT_THRESHOLDS = {
    "top_oil_temperature":   95.0,   # °C — IEEE C57.91 alarm level
    "winding_temperature":   110.0,  # °C — hot-spot alarm
    "load_current":          500.0,  # A  — overload threshold
    "dissolved_gas_H2":      300.0,  # ppm — IEC 60599 action level
    "dissolved_gas_C2H2":    3.0,    # ppm — arcing indicator (IEC 60599)
    "vibration_rms":         4.5,    # mm/s — mechanical fault indicator
    "insulation_resistance": 200.0,  # MΩ — degraded insulation
    "power_factor":          0.80,   # below this = partial discharge risk
}

# ─── Health Score Weights (must sum to 1.0) ───────────────────────────────────
HEALTH_WEIGHTS = {
    "temperature":  0.30,   # top_oil + winding combined
    "dissolved_gas":0.30,   # H2 + C2H2 combined
    "insulation":   0.20,   # insulation_resistance
    "load":         0.10,   # load_percentage
    "vibration":    0.10,   # vibration_rms
}

# ─── Risk Level Thresholds ────────────────────────────────────────────────────
RISK_LEVELS = {
    "Healthy":  (75, 100),
    "Warning":  (50, 75),
    "Critical": (0,  50),
}

# ─── Fault Labels ─────────────────────────────────────────────────────────────
FAULT_LABELS = {
    0: "Normal",
    1: "Overheating",
    2: "Partial Discharge",
    3: "Overload",
}

# ─── Simulator Settings ───────────────────────────────────────────────────────
SIMULATOR_TICK_SECONDS = 5        # how often the background task fires
FAULT_DURATION_TICKS   = 12       # how many ticks a fault lasts (~1 min)
CSV_PATH               = "data/sensor_log.csv"
MODEL_DIR              = "ml/models"
RETRAIN_THRESHOLD      = 1000     # rows before sliding-window retrain

# ─── IEEE C57.91 Thermal Model Constants ─────────────────────────────────────
# Top-oil temperature rise at rated load (°C)
THETA_OIL_RATED = 55.0
# Winding-to-oil gradient at rated load (°C)
DELTA_THETA_WINDING_RATED = 23.0
# Oil thermal time constant (minutes)
TAU_OIL = 210.0
# Winding thermal time constant (minutes)
TAU_WINDING = 10.0
# Oil exponent (ONAN cooling)
N_OIL = 0.8
# Winding exponent
M_WINDING = 0.8
# Ambient temperature (°C)
THETA_AMBIENT = 25.0
