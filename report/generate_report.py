"""
generate_report.py  —  Power Transformer Digital Twin  —  Project Report
Strict 5-page layout. No subscripts. No empty pages. Images embedded.
Run: python generate_report.py
"""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Image, KeepTogether
)

OUT   = Path(__file__).parent / "project_report.pdf"
IMG_D = Path(__file__).parent / "dashboard.png"
IMG_I = Path(__file__).parent / "inject.png"
W, H  = A4
M     = 1.8 * cm

BLK  = colors.HexColor("#0a0a0a")
DGR  = colors.HexColor("#333333")
MGR  = colors.HexColor("#666666")
LGR  = colors.HexColor("#aaaaaa")
RUL  = colors.HexColor("#cccccc")
WHT  = colors.white
HDR  = colors.HexColor("#1a1a1a")
ALT  = colors.HexColor("#f7f7f7")
BDR  = colors.HexColor("#dddddd")

def sty(name, **kw):
    return ParagraphStyle(name, **kw)

H1  = sty("h1",  fontName="Helvetica-Bold",    fontSize=13, leading=17, textColor=BLK,  spaceBefore=8,  spaceAfter=4,  alignment=TA_LEFT)
H2  = sty("h2",  fontName="Helvetica-Bold",    fontSize=9,  leading=13, textColor=DGR,  spaceBefore=7,  spaceAfter=3,  alignment=TA_LEFT)
BD  = sty("bd",  fontName="Helvetica",         fontSize=8,  leading=12, textColor=DGR,  spaceAfter=3,   alignment=TA_JUSTIFY)
BU  = sty("bu",  fontName="Helvetica",         fontSize=8,  leading=12, textColor=DGR,  spaceAfter=2,   alignment=TA_LEFT, leftIndent=10)
CP  = sty("cp",  fontName="Helvetica-Oblique", fontSize=7,  leading=10, textColor=LGR,  spaceAfter=4,   alignment=TA_CENTER)
PG  = sty("pg",  fontName="Helvetica",         fontSize=7,  leading=9,  textColor=LGR,  spaceAfter=2,   alignment=TA_LEFT, letterSpacing=1)
TH  = sty("th",  fontName="Helvetica-Bold",    fontSize=7,  leading=10, textColor=WHT)
TC  = sty("tc",  fontName="Helvetica",         fontSize=7,  leading=10, textColor=DGR)
CV1 = sty("cv1", fontName="Helvetica-Bold",    fontSize=20, leading=24, textColor=BLK,  spaceAfter=4,   alignment=TA_LEFT)
CV2 = sty("cv2", fontName="Helvetica",         fontSize=9,  leading=13, textColor=MGR,  spaceAfter=3,   alignment=TA_LEFT)
CV3 = sty("cv3", fontName="Helvetica",         fontSize=8,  leading=12, textColor=DGR,  alignment=TA_LEFT)
SML = sty("sml", fontName="Helvetica-Bold",    fontSize=7,  leading=9,  textColor=LGR,  spaceAfter=2,   alignment=TA_LEFT, letterSpacing=1.5)

def sp(n=4):   return Spacer(1, n)
def rule():    return HRFlowable(width="100%", thickness=0.4, color=RUL, spaceAfter=4, spaceBefore=2)
def p(t, s=BD): return Paragraph(t, s)
def b(t):      return Paragraph(f"- {t}", BU)

def embed_img(path, max_w, max_h):
    from PIL import Image as PI
    if not Path(path).exists():
        return sp(4)
    im = PI.open(path)
    iw, ih = im.size
    ratio = iw / ih
    w = min(max_w, max_h * ratio)
    h = w / ratio
    return Image(str(path), width=w, height=h)

def tbl(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,0),  HDR),
        ("TEXTCOLOR",     (0,0),(-1,0),  WHT),
        ("FONTNAME",      (0,0),(-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0,0),(-1,-1), 7),
        ("TOPPADDING",    (0,0),(-1,-1), 4),
        ("BOTTOMPADDING", (0,0),(-1,-1), 4),
        ("LEFTPADDING",   (0,0),(-1,-1), 6),
        ("RIGHTPADDING",  (0,0),(-1,-1), 6),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [WHT, ALT]),
        ("GRID",          (0,0),(-1,-1), 0.3, BDR),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ("FONTNAME",      (0,1),(-1,-1), "Helvetica"),
        ("TEXTCOLOR",     (0,1),(-1,-1), DGR),
    ]))
    return t

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#e0e0e0"))
    canvas.setLineWidth(0.3)
    canvas.line(M, H - 1.2*cm, W - M, H - 1.2*cm)
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(LGR)
    canvas.drawString(M, H - 1.0*cm, "POWER TRANSFORMER DIGITAL TWIN  //  PROBLEM STATEMENT 7")
    canvas.drawRightString(W - M, H - 1.0*cm, "ANIMESH MUDULI  //  AP23110011096")
    canvas.line(M, 1.3*cm, W - M, 1.3*cm)
    canvas.drawCentredString(W/2, 0.8*cm, f"- {doc.page} -")
    canvas.restoreState()

# ─── PAGE 1: Inputs Considered ────────────────────────────────────────────────
def page1():
    e = []
    # Cover block
    e.append(sp(6))
    e.append(p("PLACEMENT TECHNICAL DESIGN TASK", SML))
    e.append(sp(2))
    e.append(HRFlowable(width="100%", thickness=1.2, color=BLK, spaceAfter=6, spaceBefore=0))
    e.append(p("Power Transformer Digital Twin", CV1))
    e.append(p("AI-Powered Real-Time Monitoring, Fault Detection and Predictive Maintenance", CV2))
    e.append(sp(6))

    meta = [
        ["Problem Statement", "7 - Digital Twin of Transformer / Electrical Equipment"],
        ["Submitted By",      "Animesh Muduli"],
        ["Roll Number",       "AP23110011096"],
        ["Email",             "animesh.cse1@gmail.com"],
        ["Branch",            "B.Tech - Computer Science and Engineering (AI/ML)"],
        ["Standards",         "IEEE C57.91  |  IEC 60599  |  IEC 60076  |  IEC 60422"],
        ["Tech Stack",        "Python, FastAPI, Scikit-Learn, React 18, Recharts, Vite"],
    ]
    mt = Table(meta, colWidths=[3.8*cm, 12.2*cm])
    mt.setStyle(TableStyle([
        ("FONTNAME",      (0,0),(0,-1), "Helvetica-Bold"),
        ("FONTNAME",      (1,0),(1,-1), "Helvetica"),
        ("FONTSIZE",      (0,0),(-1,-1), 8),
        ("TEXTCOLOR",     (0,0),(0,-1),  MGR),
        ("TEXTCOLOR",     (1,0),(1,-1),  BLK),
        ("TOPPADDING",    (0,0),(-1,-1), 4),
        ("BOTTOMPADDING", (0,0),(-1,-1), 4),
        ("LINEBELOW",     (0,0),(-1,-2), 0.3, colors.HexColor("#eeeeee")),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
    ]))
    e.append(mt)
    e.append(sp(8))
    e.append(rule())

    e.append(p("PAGE 1  -  INPUTS CONSIDERED", PG))
    e.append(p("Inputs Considered", H1))
    e.append(p(
        "The system monitors ten sensor parameters that describe the electrical, thermal, "
        "chemical and mechanical state of an 11 kV oil-immersed power transformer. "
        "Each parameter is grounded in international standards and sampled every 5 seconds.",
        BD
    ))
    e.append(sp(3))

    sensor_rows = [
        ["Parameter",              "Unit",  "Normal Range",    "Fault Threshold", "Standard"],
        ["Top-Oil Temperature",    "degC",  "60 - 80",         "> 95",            "IEEE C57.91"],
        ["Winding Temperature",    "degC",  "70 - 90",         "> 110",           "IEEE C57.91"],
        ["Load Current",           "A",     "200 - 400",       "> 500",           "IEC 60076"],
        ["Voltage",                "kV",    "10.45 - 11.55",   "< 10.45 / > 11.55","IEC 60076"],
        ["Power Factor",           "-",     "0.85 - 0.99",     "< 0.80",          "IEC 60270"],
        ["Dissolved Gas H2",       "ppm",   "0 - 100",         "> 300",           "IEC 60599"],
        ["Dissolved Gas C2H2",     "ppm",   "0 - 1",           "> 3",             "IEC 60599"],
        ["Vibration RMS",          "mm/s",  "0 - 2.8",         "> 4.5",           "ISO 10816"],
        ["Insulation Resistance",  "MOhm",  "500 - 2000",      "< 200",           "IEC 60422"],
        ["Load Percentage",        "%",     "40 - 100",        "> 100",           "IEC 60076"],
    ]
    e.append(tbl(sensor_rows, [3.6*cm, 1.4*cm, 2.6*cm, 2.8*cm, 5.6*cm]))
    e.append(sp(6))

    e.append(p("Fault Scenarios as Inputs", H2))
    fault_rows = [
        ["Fault Type",         "Trigger Condition",                     "Affected Parameters"],
        ["Overheating",        "Cooling failure / sustained overload",  "Top-oil > 100 degC, H2 rise, insulation aging"],
        ["Partial Discharge",  "Dielectric degradation in insulation",  "C2H2 > 3 ppm, power factor < 0.80, H2 rise"],
        ["Overload",           "Load current exceeds rated capacity",   "Current > 500A, temperature rise, vibration up"],
    ]
    e.append(tbl(fault_rows, [3.2*cm, 5.4*cm, 7.4*cm]))
    e.append(PageBreak())
    return e

# ─── PAGES 2-4: Process ───────────────────────────────────────────────────────
def pages2to4():
    e = []

    # ── PAGE 2 ────────────────────────────────────────────────────────────────
    e.append(p("PAGE 2  -  PROCESS: ARCHITECTURE AND SIMULATION LAYER", PG))
    e.append(p("Process Overview", H1))
    e.append(p(
        "The system is a four-layer pipeline. Data flows from the simulation layer through "
        "the data layer into the AI/ML layer and is rendered on the visualization layer. "
        "Each layer communicates via REST API, making the architecture extensible to real hardware.",
        BD
    ))
    arch_rows = [
        ["Layer",              "Technology",                    "Responsibility"],
        ["1. Simulation",      "Python, IEEE C57.91",           "Physics-based sensor data generation with fault injection"],
        ["2. Data",            "CSV log, FastAPI background",   "Persistent time-series storage and real-time streaming"],
        ["3. AI / ML",         "Scikit-Learn, NumPy, Pandas",   "Anomaly detection, fault classification, RUL prediction"],
        ["4. Visualization",   "React 18, Recharts, Vite",      "Live SCADA-style dashboard with charts and fault controls"],
    ]
    e.append(tbl(arch_rows, [2.8*cm, 4.2*cm, 9.0*cm]))
    e.append(sp(6))
    e.append(rule())

    e.append(p("Simulation Layer - IEEE C57.91 Thermal Model", H1))
    e.append(p(
        "The sensor simulator generates readings every 5 seconds using the IEEE C57.91 "
        "first-order thermal model. Temperatures are computed from load ratio using exponential "
        "approach equations with real thermal time constants, not random numbers.",
        BD
    ))
    eq_rows = [
        ["Equation",                                                    "Description"],
        ["dTheta_oil = dTheta_oil_rated x K^0.8",                      "Top-oil rise above ambient at load ratio K"],
        ["dTheta_winding = dTheta_winding_rated x K^0.8",              "Winding-to-oil gradient at load ratio K"],
        ["Theta_oil(t) = Theta_oil(t-1) + alpha x (Theta_ss - Theta_oil(t-1))", "Exponential approach to steady state"],
        ["alpha = 1 - exp(-dt / tau_oil),  tau_oil = 210 min",         "Oil thermal time constant (ONAN cooling)"],
        ["Insulation: R(t) = R(t-1) - delta",                          "Arrhenius-simplified linear degradation"],
    ]
    e.append(tbl(eq_rows, [8.5*cm, 7.5*cm]))
    e.append(sp(5))
    e.append(p("Fault Injection Mechanism", H2))
    for bt in [
        "Faults injected via POST /simulator/inject persist for ~1 minute of simulation time",
        "Overheating: steady-state top-oil target raised by +25 to +40 degC above normal",
        "Partial Discharge: C2H2 generation rate increased 10x, power factor degraded",
        "Overload: load current set to 510-580A, thermal model driven to overload steady state",
    ]:
        e.append(b(bt))
    e.append(PageBreak())

    # ── PAGE 3 ────────────────────────────────────────────────────────────────
    e.append(p("PAGE 3  -  PROCESS: AI / ML LAYER", PG))
    e.append(p("AI / ML Pipeline", H1))

    e.append(p("Step A - Anomaly Detection (Isolation Forest)", H2))
    e.append(p(
        "An Isolation Forest (200 estimators, 5% contamination) is trained on normal operating "
        "data (fault_label = 0). It learns the normal operating envelope in 10-dimensional sensor "
        "space. The decision_function score is normalized to a 0-1 anomaly score. "
        "Scores above 0.5 trigger the ANOMALY flag on the dashboard. Isolation Forest is chosen "
        "because it handles high-dimensional non-Gaussian sensor data and is robust to the severe "
        "class imbalance typical in transformer datasets where faults are rare.",
        BD
    ))
    e.append(sp(3))

    e.append(p("Step B - Fault Classification (Random Forest)", H2))
    e.append(p(
        "A Random Forest Classifier (300 estimators, balanced class weights) maps the 10 sensor "
        "features to one of four fault classes. class_weight=balanced compensates for the natural "
        "rarity of fault events in training data.",
        BD
    ))
    cls_rows = [
        ["Class", "Label",             "Key Discriminating Features"],
        ["0",     "Normal",            "All parameters within normal ranges"],
        ["1",     "Overheating",       "Top-oil > 95 degC, H2 > 200 ppm, insulation degrading"],
        ["2",     "Partial Discharge", "C2H2 > 3 ppm, power factor < 0.80, H2 elevated"],
        ["3",     "Overload",          "Load current > 500A, load% > 100, temperature rising"],
    ]
    e.append(tbl(cls_rows, [1.5*cm, 3.5*cm, 11.0*cm]))
    e.append(sp(5))

    e.append(p("Step C - Health Score (Weighted Deviation Formula)", H2))
    e.append(p(
        "Health Score = 100 - (sum of weight_i x penalty_i) x 100. Each penalty is a normalized "
        "deviation from the normal range toward the fault threshold, clamped to [0, 1]. "
        "Weights follow IEEE C57.91 condition assessment guidance.",
        BD
    ))
    hs_rows = [
        ["Component",     "Weight", "Parameters",                  "Basis"],
        ["Temperature",   "30%",    "Top-oil + winding (avg)",     "IEEE C57.91 - primary aging mechanism"],
        ["Dissolved Gas", "30%",    "H2 (40%) + C2H2 (60%)",      "IEC 60599 - fault gas interpretation"],
        ["Insulation",    "20%",    "Insulation resistance",       "IEC 60422 - dielectric health"],
        ["Load",          "10%",    "Load percentage",             "Operational stress factor"],
        ["Vibration",     "10%",    "Vibration RMS",               "ISO 10816 - mechanical condition"],
    ]
    e.append(tbl(hs_rows, [2.8*cm, 1.6*cm, 4.2*cm, 7.4*cm]))
    e.append(sp(5))

    e.append(p("Step D - Remaining Useful Life (Linear Regression on Insulation Trend)", H2))
    e.append(p(
        "Linear regression is fitted on the last 500 insulation resistance readings. "
        "The slope (MOhm/tick) gives the degradation rate. "
        "RUL = (current_value - fault_threshold) / |slope|, converted to days "
        "(1 tick = 5 seconds, so 17280 ticks per day). "
        "The regression line is overlaid on the insulation trend chart in the dashboard. "
        "Risk levels: NOMINAL (> 30 days), WARNING (7-30 days), CRITICAL (< 7 days).",
        BD
    ))
    e.append(PageBreak())

    # ── PAGE 4 ────────────────────────────────────────────────────────────────
    e.append(p("PAGE 4  -  PROCESS: BACKEND API AND VISUALIZATION", PG))
    e.append(p("Backend API (FastAPI)", H1))
    e.append(p(
        "The FastAPI backend (api/main.py) exposes six REST endpoints and runs a background "
        "asyncio coroutine ticking the simulator every 5 seconds. CORS is enabled for all origins.",
        BD
    ))
    api_rows = [
        ["Method", "Endpoint",           "Description"],
        ["GET",    "/sensor/live",        "Latest sensor reading - all 10 parameters + timestamp + fault label"],
        ["GET",    "/sensor/history",     "Last N rows from CSV as JSON array (default N=100, max 5000)"],
        ["POST",   "/ml/predict",         "Fault classification + anomaly score on latest or provided reading"],
        ["GET",    "/ml/health",          "Health score (0-100%), risk level, per-component penalty breakdown"],
        ["GET",    "/ml/rul",             "Days to maintenance, degradation slope, current insulation value"],
        ["POST",   "/simulator/inject",   "Inject fault: overheating / partial_discharge / overload"],
    ]
    e.append(tbl(api_rows, [1.5*cm, 3.8*cm, 10.7*cm]))
    e.append(sp(6))
    e.append(rule())

    e.append(p("Visualization Dashboard (React + Recharts)", H1))
    e.append(p(
        "The React dashboard polls all endpoints every 5 seconds via a custom useSensorData hook. "
        "The UI follows industrial SCADA aesthetics with IBM Plex Mono typography, hairline borders, "
        "and color used only to encode severity: warning = amber, fault = red, ok = green.",
        BD
    ))
    e.append(sp(4))

    # Dashboard image
    e.append(p("Figure 1 - Dashboard Homepage (Live Monitoring)", H2))
    e.append(embed_img(IMG_D, max_w=16*cm, max_h=6.5*cm))
    e.append(p(
        "Fig. 1: Main dashboard showing live KPI grid (10 sensors), trend charts "
        "(temperature, load current, DGA, health score), and fault detection panel "
        "with AI classification confidence and alert log.",
        CP
    ))
    e.append(sp(5))

    # Inject image
    e.append(p("Figure 2 - Predictive Maintenance and Fault Injection Panel", H2))
    e.append(embed_img(IMG_I, max_w=16*cm, max_h=4.5*cm))
    e.append(p(
        "Fig. 2: Predictive maintenance panel showing 1 day to maintenance (CRITICAL), "
        "insulation resistance trend with regression overlay, and fault injection controls "
        "(Overheating / Partial Discharge / Overload).",
        CP
    ))
    e.append(PageBreak())
    return e

# ─── PAGE 5: Expected Output + Evaluation ─────────────────────────────────────
def page5():
    e = []
    e.append(p("PAGE 5  -  EXPECTED OUTPUT AND EVALUATION CRITERIA", PG))
    e.append(p("Expected Output", H1))
    out_rows = [
        ["Output",                 "Format",              "Description"],
        ["Live Sensor Stream",     "JSON / Dashboard",    "10 parameters updated every 5s with timestamp and fault label"],
        ["Anomaly Flag",           "Boolean + Score",     "is_anomaly (bool) + anomaly_score (0-1) from Isolation Forest"],
        ["Fault Classification",   "Label + Confidence",  "Normal / Overheating / Partial Discharge / Overload + probability"],
        ["Health Score",           "0-100% + Risk Level", "Weighted deviation score: Healthy / Warning / Critical"],
        ["RUL Estimate",           "Days + Slope",        "Days to maintenance from insulation degradation regression"],
        ["Sensor Log CSV",         "data/sensor_log.csv", "Persistent time-series for ML retraining and audit trail"],
        ["Trained ML Models",      ".pkl files",          "Saved Isolation Forest, Random Forest, and StandardScaler"],
    ]
    e.append(tbl(out_rows, [3.5*cm, 3.5*cm, 9.0*cm]))
    e.append(sp(8))
    e.append(rule())

    e.append(p("Evaluation Criteria", H1))
    e.append(sp(2))

    criteria = [
        ("Innovation and Originality", [
            "Physics-based simulation using IEEE C57.91 thermal equations, not random data generation",
            "Three-model AI pipeline: unsupervised anomaly detection + supervised fault classification + regression RUL",
            "Fault injection system allows controlled testing of AI models against real transformer failure modes",
            "Health score formula derived from IEEE C57.91 condition assessment weighting methodology",
            "Sliding-window auto-retraining keeps models current without any manual intervention",
        ]),
        ("Technical Implementation", [
            "Full-stack: Python FastAPI backend + React 18 frontend communicating via REST API",
            "Async background simulation loop (asyncio) - non-blocking, runs alongside API requests",
            "Bootstrap model training on startup ensures API never crashes due to missing models",
            "All thresholds and weights centralized in config.py as single source of truth",
            "SCADA-style dashboard with severity-coded colors per industrial HMI convention",
        ]),
        ("Industrial Relevance", [
            "Addresses real utility industry problem: unplanned transformer outages cause major losses",
            "All thresholds sourced from IEEE C57.91, IEC 60599, IEC 60076, IEC 60422 standards",
            "DGA (Dissolved Gas Analysis) using H2 and C2H2 is the industry-standard fault diagnosis method",
            "RUL prediction enables shift from reactive to predictive maintenance strategy",
            "Dashboard design follows SCADA/HMI conventions used in real substation control rooms",
        ]),
        ("Scalability and Robustness", [
            "Modular 4-layer architecture: each layer replaceable independently (swap simulator for real sensors)",
            "Extensible to generators, exciters and other electrical equipment by adding new sensor configs",
            "Sliding-window retraining handles concept drift as transformer ages over time",
            "FastAPI async architecture scales to multiple transformers with minimal changes",
            "CSV data store can be replaced with InfluxDB or TimescaleDB for production-scale deployment",
        ]),
    ]

    for title, points in criteria:
        e.append(p(title, H2))
        for pt in points:
            e.append(b(pt))
        e.append(sp(3))

    e.append(sp(4))
    e.append(rule())
    e.append(p(
        "This project demonstrates a complete working Digital Twin for an 11 kV power transformer "
        "- from physics-based simulation through AI-powered fault detection to a real-time industrial "
        "dashboard - built entirely within the project virtual environment on the D drive, "
        "with all dependencies pinned and reproducible.",
        BD
    ))
    return e


# ─── Build ────────────────────────────────────────────────────────────────────
def build():
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=M, rightMargin=M,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
        title="Power Transformer Digital Twin - Project Report",
        author="Animesh Muduli",
    )
    story = page1() + pages2to4() + page5()
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    size_kb = OUT.stat().st_size / 1024
    print(f"\nReport generated: {OUT}")
    print(f"Size: {size_kb:.1f} KB  ({size_kb/1024:.2f} MB)")
    print(f"Pages: 5 (strict)")

if __name__ == "__main__":
    build()
