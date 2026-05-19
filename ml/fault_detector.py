"""
fault_detector.py — AI/ML pipeline for Power Transformer fault detection.

Implements four ML capabilities:
  A. Anomaly Detection    — Isolation Forest (unsupervised, no labels needed)
  B. Fault Classification — Random Forest Classifier (4 classes)
  C. Health Score         — Weighted deviation formula (IEEE-aligned)
  D. RUL Prediction       — Linear regression on insulation resistance trend

All models are saved to ml/models/ and auto-retrained when CSV exceeds
RETRAIN_THRESHOLD rows (sliding window of last 1000 rows).
"""

import os
import pickle
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

# Allow running standalone or imported from api/
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulator.config import (
    CSV_PATH, MODEL_DIR, RETRAIN_THRESHOLD,
    NORMAL_RANGES, FAULT_THRESHOLDS, HEALTH_WEIGHTS, RISK_LEVELS, FAULT_LABELS
)

# ─── Feature columns used by all ML models ────────────────────────────────────
FEATURE_COLS = [
    "top_oil_temperature",
    "winding_temperature",
    "load_current",
    "voltage",
    "power_factor",
    "dissolved_gas_H2",
    "dissolved_gas_C2H2",
    "vibration_rms",
    "insulation_resistance",
    "load_percentage",
]

# ─── Model file paths ─────────────────────────────────────────────────────────
MODEL_PATH_CLASSIFIER  = Path(MODEL_DIR) / "fault_classifier.pkl"
MODEL_PATH_IFOREST     = Path(MODEL_DIR) / "isolation_forest.pkl"
MODEL_PATH_SCALER      = Path(MODEL_DIR) / "scaler.pkl"

# ─── In-memory model cache ────────────────────────────────────────────────────
_clf: RandomForestClassifier | None = None
_iforest: IsolationForest | None = None
_scaler: StandardScaler | None = None


# ══════════════════════════════════════════════════════════════════════════════
# SECTION A — Anomaly Detection (Isolation Forest)
# ══════════════════════════════════════════════════════════════════════════════

def train_isolation_forest(df: pd.DataFrame) -> IsolationForest:
    """
    Train an Isolation Forest on normal operating data.

    Isolation Forest is well-suited for transformer anomaly detection because:
    - It works without fault labels (unsupervised)
    - It handles high-dimensional sensor data efficiently
    - It is robust to the rare-fault imbalance typical in transformer datasets

    Training uses only rows labelled as Normal (fault_label == 0) to establish
    the normal operating envelope.

    Args:
        df: DataFrame with FEATURE_COLS columns

    Returns:
        Trained IsolationForest model
    """
    normal_df = df[df["fault_label"] == 0][FEATURE_COLS].dropna()
    if len(normal_df) < 10:
        normal_df = df[FEATURE_COLS].dropna()

    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,   # expect ~5% anomalies in training window
        random_state=42,
        n_jobs=-1,
    )
    model.fit(normal_df)
    return model


def detect_anomaly(reading: dict) -> tuple[float, bool]:
    """
    Run anomaly detection on a single sensor reading.

    The anomaly score is the negative average path length from Isolation Forest.
    Scores closer to 1.0 indicate anomalies; scores near 0.5 are normal.

    Args:
        reading: dict with sensor parameter keys

    Returns:
        (anomaly_score: float 0–1, is_anomaly: bool)
    """
    global _iforest, _scaler
    _ensure_models_loaded()

    X = _reading_to_array(reading)
    X_scaled = _scaler.transform(X)

    # decision_function returns negative anomaly score; convert to 0–1
    raw_score = _iforest.decision_function(X_scaled)[0]
    # Normalize: typical range is roughly -0.5 to 0.5
    anomaly_score = float(np.clip(0.5 - raw_score, 0.0, 1.0))
    is_anomaly = bool(_iforest.predict(X_scaled)[0] == -1)

    return round(anomaly_score, 4), is_anomaly


# ══════════════════════════════════════════════════════════════════════════════
# SECTION B — Fault Classification (Random Forest)
# ══════════════════════════════════════════════════════════════════════════════

def train_fault_classifier(df: pd.DataFrame) -> RandomForestClassifier:
    """
    Train a Random Forest Classifier for transformer fault classification.

    Four classes per IEC 60599 / IEEE C57.104 fault categories:
      0 = Normal
      1 = Overheating   (thermal fault — oil/winding temperature rise)
      2 = Partial Discharge (dielectric fault — C2H2 rise, PF drop)
      3 = Overload      (mechanical/electrical stress — high current)

    Random Forest is chosen because:
    - Handles non-linear decision boundaries between fault types
    - Provides feature importance (useful for root-cause analysis)
    - Robust to noisy sensor data

    Args:
        df: DataFrame with FEATURE_COLS + fault_label column

    Returns:
        Trained RandomForestClassifier
    """
    data = df[FEATURE_COLS + ["fault_label"]].dropna()
    X = data[FEATURE_COLS].values
    y = data["fault_label"].values.astype(int)

    clf = RandomForestClassifier(
        n_estimators=300,
        max_depth=12,
        min_samples_leaf=2,
        class_weight="balanced",   # handle class imbalance (faults are rare)
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(X, y)
    return clf


def classify_fault(reading: dict) -> dict:
    """
    Classify the fault type from a sensor reading.

    Args:
        reading: dict with sensor parameter keys

    Returns:
        dict with keys: fault_type (str), fault_id (int), confidence (float 0–1),
                        anomaly_score (float), is_anomaly (bool)
    """
    global _clf
    _ensure_models_loaded()

    X = _reading_to_array(reading)
    proba = _clf.predict_proba(X)[0]
    fault_id = int(np.argmax(proba))
    confidence = float(proba[fault_id])

    anomaly_score, is_anomaly = detect_anomaly(reading)

    return {
        "fault_type":    FAULT_LABELS.get(fault_id, "Unknown"),
        "fault_id":      fault_id,
        "confidence":    round(confidence, 4),
        "anomaly_score": anomaly_score,
        "is_anomaly":    is_anomaly,
        "probabilities": {FAULT_LABELS[i]: round(float(p), 4) for i, p in enumerate(proba)},
    }


# ══════════════════════════════════════════════════════════════════════════════
# SECTION C — Health Score
# ══════════════════════════════════════════════════════════════════════════════

def compute_health_score(reading: dict) -> dict:
    """
    Compute a transformer health score (0–100%) using a weighted deviation formula.

    Each parameter group is normalized to a 0–1 penalty score based on how far
    the reading deviates from the normal operating range toward the fault threshold.
    The weighted sum of penalties is subtracted from 100.

    Weights follow IEEE C57.91 guidance on relative importance of condition indicators:
      - Temperature (30%): primary aging mechanism (Arrhenius law)
      - Dissolved Gas (30%): key fault indicator per IEC 60599
      - Insulation (20%): direct measure of dielectric health
      - Load (10%): operational stress
      - Vibration (10%): mechanical condition

    Args:
        reading: dict with sensor parameter keys

    Returns:
        dict with health_score (float 0–100) and risk_level (str)
    """
    def _penalty(value: float, normal_max: float, fault_threshold: float) -> float:
        """
        Compute normalized penalty [0, 1] for a parameter.
        0 = within normal range, 1 = at or beyond fault threshold.
        """
        if value <= normal_max:
            return 0.0
        span = fault_threshold - normal_max
        if span <= 0:
            return 1.0
        return float(np.clip((value - normal_max) / span, 0.0, 1.0))

    # Temperature group: average of top-oil and winding penalties
    p_oil     = _penalty(reading["top_oil_temperature"], 80.0, 95.0)
    p_winding = _penalty(reading["winding_temperature"], 90.0, 110.0)
    p_temp    = (p_oil + p_winding) / 2.0

    # Dissolved gas group: H2 and C2H2 (C2H2 weighted more — arcing indicator)
    p_h2   = _penalty(reading["dissolved_gas_H2"],   100.0, 300.0)
    p_c2h2 = _penalty(reading["dissolved_gas_C2H2"], 1.0,   3.0)
    p_gas  = 0.4 * p_h2 + 0.6 * p_c2h2   # C2H2 is more critical

    # Insulation: penalty when resistance drops below normal minimum
    ins = reading["insulation_resistance"]
    ins_normal_min = NORMAL_RANGES["insulation_resistance"]["min"]   # 500 MΩ
    ins_fault      = FAULT_THRESHOLDS["insulation_resistance"]       # 200 MΩ
    if ins >= ins_normal_min:
        p_ins = 0.0
    else:
        span = ins_normal_min - ins_fault
        p_ins = float(np.clip((ins_normal_min - ins) / span, 0.0, 1.0))

    # Load: penalty when load exceeds 100%
    p_load = _penalty(reading["load_percentage"], 100.0, 115.0)

    # Vibration
    p_vib = _penalty(reading["vibration_rms"], 2.8, 4.5)

    # Weighted health score
    w = HEALTH_WEIGHTS
    total_penalty = (
        w["temperature"]   * p_temp +
        w["dissolved_gas"] * p_gas  +
        w["insulation"]    * p_ins  +
        w["load"]          * p_load +
        w["vibration"]     * p_vib
    )

    health_score = round(float(np.clip(100.0 * (1.0 - total_penalty), 0.0, 100.0)), 2)

    # Risk level
    risk_level = "Critical"
    for level, (lo, hi) in RISK_LEVELS.items():
        if lo <= health_score <= hi:
            risk_level = level
            break

    return {
        "health_score": health_score,
        "risk_level":   risk_level,
        "penalties": {
            "temperature":   round(p_temp, 4),
            "dissolved_gas": round(p_gas,  4),
            "insulation":    round(p_ins,  4),
            "load":          round(p_load, 4),
            "vibration":     round(p_vib,  4),
        },
    }


# ══════════════════════════════════════════════════════════════════════════════
# SECTION D — Predictive Maintenance / RUL
# ══════════════════════════════════════════════════════════════════════════════

def predict_rul() -> dict:
    """
    Predict Remaining Useful Life (RUL) based on insulation resistance degradation.

    Uses linear regression on the insulation_resistance time series from the CSV.
    The slope of the regression line gives the degradation rate (MΩ/tick).
    RUL is estimated as the number of ticks until resistance reaches the fault
    threshold (200 MΩ), converted to days assuming 5-second ticks.

    This follows the IEC 60422 guideline that insulation resistance is a primary
    indicator of transformer end-of-life.

    Returns:
        dict with days_to_maintenance (float), trend_slope (float),
              current_insulation (float), fault_threshold (float)
    """
    path = Path(CSV_PATH)
    if not path.exists() or path.stat().st_size == 0:
        return {
            "days_to_maintenance": 999.0,
            "trend_slope":         0.0,
            "current_insulation":  1800.0,
            "fault_threshold":     FAULT_THRESHOLDS["insulation_resistance"],
            "message":             "Insufficient data",
        }

    df = pd.read_csv(path)
    if len(df) < 10:
        return {
            "days_to_maintenance": 999.0,
            "trend_slope":         0.0,
            "current_insulation":  float(df["insulation_resistance"].iloc[-1]) if len(df) > 0 else 1800.0,
            "fault_threshold":     FAULT_THRESHOLDS["insulation_resistance"],
            "message":             "Insufficient data (need ≥10 rows)",
        }

    # Use last 500 rows for trend (recent behavior matters more)
    recent = df["insulation_resistance"].tail(500).dropna().values
    X = np.arange(len(recent)).reshape(-1, 1)
    y = recent

    reg = LinearRegression()
    reg.fit(X, y)
    slope = float(reg.coef_[0])   # MΩ per tick

    current_val = float(recent[-1])
    fault_threshold = FAULT_THRESHOLDS["insulation_resistance"]

    if slope >= 0:
        # Resistance is stable or improving — no maintenance urgency
        days = 999.0
    else:
        ticks_remaining = (current_val - fault_threshold) / abs(slope)
        # Convert ticks to days: 1 tick = 5 seconds → ticks_per_day = 86400/5 = 17280
        ticks_per_day = 86400 / 5
        days = round(ticks_remaining / ticks_per_day, 1)

    return {
        "days_to_maintenance": max(0.0, days),
        "trend_slope":         round(slope, 6),
        "current_insulation":  round(current_val, 2),
        "fault_threshold":     fault_threshold,
        "message":             "OK" if days > 30 else "Maintenance recommended soon",
    }


# ══════════════════════════════════════════════════════════════════════════════
# Training & Persistence Helpers
# ══════════════════════════════════════════════════════════════════════════════

def train_all_models(force: bool = False) -> None:
    """
    Train (or retrain) all ML models from the CSV data.

    Retraining uses a sliding window of the last RETRAIN_THRESHOLD rows to
    keep models current with recent operating conditions.

    Args:
        force: if True, retrain even if models already exist on disk
    """
    global _clf, _iforest, _scaler

    path = Path(CSV_PATH)
    if not path.exists() or path.stat().st_size == 0:
        print("[ML] No CSV data found — skipping training.")
        return

    df = pd.read_csv(path)
    if len(df) < 20:
        print(f"[ML] Only {len(df)} rows — need at least 20 to train.")
        return

    # Sliding window
    df = df.tail(RETRAIN_THRESHOLD)

    # Ensure fault_label exists (default 0 if missing)
    if "fault_label" not in df.columns:
        df["fault_label"] = 0

    print(f"[ML] Training on {len(df)} rows...")

    # Fit scaler on all feature data
    scaler = StandardScaler()
    scaler.fit(df[FEATURE_COLS].dropna())

    iforest = train_isolation_forest(df)
    clf     = train_fault_classifier(df)

    # Save to disk
    Path(MODEL_DIR).mkdir(parents=True, exist_ok=True)
    with open(MODEL_PATH_CLASSIFIER, "wb") as f:
        pickle.dump(clf, f)
    with open(MODEL_PATH_IFOREST, "wb") as f:
        pickle.dump(iforest, f)
    with open(MODEL_PATH_SCALER, "wb") as f:
        pickle.dump(scaler, f)

    _clf     = clf
    _iforest = iforest
    _scaler  = scaler

    print("[ML] Models trained and saved.")


def maybe_retrain() -> None:
    """
    Check if CSV has grown beyond RETRAIN_THRESHOLD and retrain if so.
    Called automatically by the background task in api/main.py.
    """
    path = Path(CSV_PATH)
    if not path.exists():
        return
    df = pd.read_csv(path)
    if len(df) >= RETRAIN_THRESHOLD and len(df) % 100 == 0:
        print(f"[ML] Row count {len(df)} — triggering sliding-window retrain.")
        train_all_models(force=True)


def _ensure_models_loaded() -> None:
    """
    Load models from disk if not already in memory.
    If no saved models exist, train from available CSV data.
    """
    global _clf, _iforest, _scaler

    if _clf is not None and _iforest is not None and _scaler is not None:
        return

    if MODEL_PATH_CLASSIFIER.exists() and MODEL_PATH_IFOREST.exists() and MODEL_PATH_SCALER.exists():
        with open(MODEL_PATH_CLASSIFIER, "rb") as f:
            _clf = pickle.load(f)
        with open(MODEL_PATH_IFOREST, "rb") as f:
            _iforest = pickle.load(f)
        with open(MODEL_PATH_SCALER, "rb") as f:
            _scaler = pickle.load(f)
        print("[ML] Models loaded from disk.")
    else:
        print("[ML] No saved models found — training from CSV...")
        train_all_models()
        if _clf is None:
            # Bootstrap with synthetic normal data so API doesn't crash
            _bootstrap_models()


def _bootstrap_models() -> None:
    """
    Create minimal bootstrap models from synthetic normal data.
    Used when no CSV data is available yet (first startup).
    """
    global _clf, _iforest, _scaler

    print("[ML] Bootstrapping models with synthetic data...")
    rng = np.random.default_rng(42)
    n = 200

    # Generate synthetic normal readings
    data = {
        "top_oil_temperature":   rng.uniform(60, 80, n),
        "winding_temperature":   rng.uniform(70, 90, n),
        "load_current":          rng.uniform(200, 400, n),
        "voltage":               rng.uniform(10.45, 11.55, n),
        "power_factor":          rng.uniform(0.85, 0.99, n),
        "dissolved_gas_H2":      rng.uniform(10, 90, n),
        "dissolved_gas_C2H2":    rng.uniform(0.05, 0.9, n),
        "vibration_rms":         rng.uniform(0.3, 2.5, n),
        "insulation_resistance": rng.uniform(800, 1800, n),
        "load_percentage":       rng.uniform(40, 100, n),
        "fault_label":           np.zeros(n, dtype=int),
    }
    df = pd.DataFrame(data)

    # Add some fault rows so classifier has all classes
    for label, (col, lo, hi) in enumerate([
        ("top_oil_temperature", 100, 130),
        ("dissolved_gas_C2H2",  3.5, 8.0),
        ("load_current",        510, 580),
    ], start=1):
        fault_rows = pd.DataFrame({
            "top_oil_temperature":   rng.uniform(60, 80, 20),
            "winding_temperature":   rng.uniform(70, 90, 20),
            "load_current":          rng.uniform(200, 400, 20),
            "voltage":               rng.uniform(10.45, 11.55, 20),
            "power_factor":          rng.uniform(0.85, 0.99, 20),
            "dissolved_gas_H2":      rng.uniform(10, 90, 20),
            "dissolved_gas_C2H2":    rng.uniform(0.05, 0.9, 20),
            "vibration_rms":         rng.uniform(0.3, 2.5, 20),
            "insulation_resistance": rng.uniform(800, 1800, 20),
            "load_percentage":       rng.uniform(40, 100, 20),
            "fault_label":           np.full(20, label, dtype=int),
        })
        fault_rows[col] = rng.uniform(lo, hi, 20)
        df = pd.concat([df, fault_rows], ignore_index=True)

    scaler = StandardScaler()
    scaler.fit(df[FEATURE_COLS])

    _scaler  = scaler
    _iforest = train_isolation_forest(df)
    _clf     = train_fault_classifier(df)

    Path(MODEL_DIR).mkdir(parents=True, exist_ok=True)
    with open(MODEL_PATH_CLASSIFIER, "wb") as f:
        pickle.dump(_clf, f)
    with open(MODEL_PATH_IFOREST, "wb") as f:
        pickle.dump(_iforest, f)
    with open(MODEL_PATH_SCALER, "wb") as f:
        pickle.dump(_scaler, f)

    print("[ML] Bootstrap models saved.")


def _reading_to_array(reading: dict) -> np.ndarray:
    """Convert a sensor reading dict to a 2D numpy array for sklearn."""
    return np.array([[reading[col] for col in FEATURE_COLS]])
