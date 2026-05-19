# Power Transformer Digital Twin

A full-stack AI-powered Digital Twin for an 11 kV oil-immersed power transformer.  
Built on top of the open-source [PTDT](https://github.com/EngineersTools/ptdt) project as part of a placement technical design task.

> **Problem Statement 7** — Digital Twin of Transformer / Electrical Equipment  
> **Author** — Animesh Muduli (AP23110011096) · animesh.cse1@gmail.com  
> **Branch** — B.Tech CSE (AI/ML)

---

## What is this?

A Digital Twin is a real-time virtual replica of a physical asset. This system replicates an 11 kV power transformer — without needing the physical hardware.

Instead of waiting for a real transformer to fail (which costs crores), you can:
- Monitor all sensor parameters live on a SCADA-style dashboard
- Inject fault scenarios (overheating, partial discharge, overload) with a button click
- Get AI-powered fault classification and anomaly detection in real time
- Predict how many days until maintenance is needed (Remaining Useful Life)

---

## Architecture

```
Simulation Layer  →  Data Layer  →  AI/ML Layer  →  Visualization Layer
  (IEEE C57.91)      (CSV + API)    (Scikit-Learn)    (React + Recharts)
```

| Layer | Tech | What it does |
|---|---|---|
| Simulation | Python, IEEE C57.91 | Generates realistic sensor readings every 5 seconds using real thermal equations |
| Data | FastAPI, CSV | Stores time-series data, streams live readings via REST API |
| AI / ML | Scikit-Learn, NumPy | Anomaly detection, fault classification, health score, RUL prediction |
| Visualization | React 18, Recharts, Vite | Live industrial dashboard with charts, KPIs, fault controls |

---

## Features

- **10 live sensor parameters** — top-oil temperature, winding temperature, load current, voltage, power factor, dissolved gas H2, dissolved gas C2H2, vibration RMS, insulation resistance, load percentage
- **IEEE C57.91 thermal model** — temperatures computed from load ratio using real exponential equations, not random numbers
- **3 fault injection scenarios** — Overheating, Partial Discharge, Overload
- **Isolation Forest** — unsupervised anomaly detection, no labels needed
- **Random Forest Classifier** — 4-class fault classification (Normal / Overheating / Partial Discharge / Overload)
- **Health Score (0–100%)** — weighted deviation formula per IEEE C57.91 condition assessment
- **RUL Prediction** — linear regression on insulation resistance degradation trend
- **Auto-retraining** — models retrain automatically every 1000 rows (sliding window)
- **SCADA-style dashboard** — IBM Plex Mono, monochrome industrial aesthetic, severity-coded colors

---

## Standards Used

| Standard | Applied For |
|---|---|
| IEEE C57.91 | Thermal model (top-oil rise, winding gradient, time constants), health score weights |
| IEC 60599 | Dissolved gas analysis — H2 and C2H2 thresholds for fault classification |
| IEC 60076 | Power transformer specifications, voltage and current ratings |
| IEC 60422 | Insulation resistance monitoring and end-of-life criteria |

---

## Project Structure

```
digital-twin-transformer/
├── simulator/
│   ├── config.py              # All thresholds, weights, IEEE constants
│   └── sensor_simulator.py    # Physics-based sensor data generator
├── ml/
│   ├── fault_detector.py      # Isolation Forest + Random Forest + Health Score + RUL
│   └── models/                # Saved .pkl model files (auto-generated on first run)
├── api/
│   └── main.py                # FastAPI backend — all 6 endpoints + background simulation
├── data/
│   └── sensor_log.csv         # Auto-generated sensor time-series log
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main dashboard layout
│   │   ├── components/
│   │   │   ├── KPICard.jsx         # Live sensor value cards
│   │   │   ├── SensorChart.jsx     # Recharts time-series charts
│   │   │   ├── HealthGauge.jsx     # SVG circular health gauge
│   │   │   ├── FaultPanel.jsx      # AI classification + alert log
│   │   │   ├── FaultInjector.jsx   # Fault injection buttons
│   │   │   ├── MaintenancePanel.jsx # RUL + insulation trend chart
│   │   │   └── AboutPanel.jsx      # Accordion explainer panel
│   │   └── hooks/
│   │       └── useSensorData.js    # Polling hook (5s interval)
│   └── package.json
├── report/
│   └── project_report.pdf     # 5-page project report
├── requirements.txt           # Pinned Python dependencies
└── README.md
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### Step 1 — Clone the repo

```bash
git clone https://github.com/animeshcse47/power-transformer-digital-twin.git
cd power-transformer-digital-twin
```

### Step 2 — Create and activate a Python virtual environment

```bash
# Create venv (use a drive with enough space)
python -m venv venv

# Activate — Windows CMD
venv\Scripts\activate

# Activate — Windows PowerShell
venv\Scripts\Activate.ps1

# Activate — Linux / Mac
source venv/bin/activate
```

### Step 3 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Start the FastAPI backend

```bash
cd digital-twin-transformer
uvicorn api.main:app --reload --port 8000
```

The backend will:
- Bootstrap ML models on first startup (takes ~5 seconds)
- Start generating sensor data every 5 seconds automatically
- Be available at **http://localhost:8000**
- Show interactive API docs at **http://localhost:8000/docs**

### Step 5 — Install and start the React frontend

Open a second terminal:

```bash
cd digital-twin-transformer/frontend
npm install
npm run dev
```

Dashboard available at **http://localhost:5173**

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /sensor/live | Latest sensor reading (all 10 parameters) |
| GET | /sensor/history?n=100 | Last N rows from CSV as JSON |
| POST | /ml/predict | Fault classification + anomaly score |
| GET | /ml/health | Health score (0–100%) + risk level |
| GET | /ml/rul | Days to maintenance + degradation slope |
| POST | /simulator/inject | Inject a fault scenario |

### Inject a fault

```bash
curl -X POST http://localhost:8000/simulator/inject \
  -H "Content-Type: application/json" \
  -d '{"fault": "overheating"}'

# Options: "overheating" | "partial_discharge" | "overload"
```

---

## Dashboard Sections

| Section | Description |
|---|---|
| Header | Equipment name, status badge (ONLINE/WARNING/FAULT), health gauge |
| Live KPI Grid | 10 sensor cards — turn amber/red when thresholds exceeded |
| Trend Charts | Temperature, load current, DGA gases, health score over time |
| Fault Detection | AI classification badge, confidence bar, anomaly score, alert log |
| Predictive Maintenance | Days to maintenance, insulation trend with regression line |
| Fault Injection | Three buttons to inject fault scenarios into the running simulation |
| About Panel | Accordion explaining the digital twin, standards, and ML models |

---

## How the AI Works

```
Sensor Reading (10 features)
        │
        ├──► Isolation Forest ──► anomaly_score (0-1), is_anomaly (bool)
        │
        ├──► Random Forest ──────► fault_type, confidence, probabilities
        │
        ├──► Health Formula ─────► health_score (0-100%), risk_level
        │
        └──► Linear Regression ──► days_to_maintenance, trend_slope
```

Models are saved to `ml/models/` as `.pkl` files and auto-retrained every 1000 rows using a sliding window of the most recent data.

---

## Tech Stack

**Backend**
- Python 3.10+
- FastAPI 0.110
- Scikit-Learn 1.4
- Pandas 2.2
- NumPy 1.26
- Uvicorn 0.27

**Frontend**
- React 18
- Vite 5
- Recharts 2.10
- IBM Plex Mono (@fontsource)

---

## License

MIT License — see [LICENSE](../LICENSE)
