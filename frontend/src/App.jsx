import React from 'react'
import { useSensorData } from './hooks/useSensorData'
import KPICard          from './components/KPICard'
import HealthGauge      from './components/HealthGauge'
import SensorChart      from './components/SensorChart'
import FaultPanel       from './components/FaultPanel'
import FaultInjector    from './components/FaultInjector'
import MaintenancePanel from './components/MaintenancePanel'
import AboutPanel       from './components/AboutPanel'

/* Derive a lightweight health history from raw sensor history */
function buildHealthHistory(history) {
  return history.map((row) => {
    const tp = Math.max(0, (row.top_oil_temperature - 80) / 15)
    const gp = Math.max(0, (row.dissolved_gas_C2H2 - 1) / 2)
    return {
      timestamp:    row.timestamp,
      health_score: parseFloat(Math.max(0, 100 - tp * 30 - gp * 30).toFixed(1)),
    }
  })
}

/* Section label — 9px uppercase #444 with hairline divider */
function SectionLabel({ children }) {
  return (
    <div style={{
      fontSize:      9,
      color:         '#444',
      letterSpacing: '2.5px',
      textTransform: 'uppercase',
      padding:       '8px 18px 5px',
      borderBottom:  '0.5px solid #1c1c1c',
    }}>
      {children}
    </div>
  )
}

/* Status pill */
function StatusPill({ label, borderColor, color }) {
  return (
    <span style={{
      fontSize:      9,
      letterSpacing: '2px',
      padding:       '3px 8px',
      border:        `0.5px solid ${borderColor}`,
      color,
      background:    'transparent',
      textTransform: 'uppercase',
      fontFamily:    "'IBM Plex Mono', monospace",
    }}>
      ⬤ {label}
    </span>
  )
}

export default function App() {
  const { live, history, prediction, health, rul, alerts, loading, error } = useSensorData()

  const prevLive    = history.length >= 2 ? history[history.length - 2] : null
  const riskLevel   = health?.risk_level  ?? 'Healthy'
  const healthScore = health?.health_score ?? 0

  const statusLabel =
    error            ? 'OFFLINE' :
    riskLevel === 'Critical' ? 'FAULT'   :
    riskLevel === 'Warning'  ? 'WARNING' :
    'ONLINE'

  const statusBorder =
    statusLabel === 'FAULT'   ? '#8b2020' :
    statusLabel === 'WARNING' ? '#b8860b' :
    statusLabel === 'OFFLINE' ? '#333'    :
    '#2a6640'

  const statusColor =
    statusLabel === 'FAULT'   ? '#cc4444' :
    statusLabel === 'WARNING' ? '#c9952a' :
    statusLabel === 'OFFLINE' ? '#555'    :
    '#3a9455'

  /* Loading screen */
  if (loading && !live) {
    return (
      <div style={{
        minHeight:      '100vh',
        background:     '#0a0a0a',
        display:        'flex',
        alignItems:     'center',
        justifyContent: 'center',
        flexDirection:  'column',
        gap:            12,
      }}>
        <div style={{ fontSize: 9, color: '#333', letterSpacing: '3px', textTransform: 'uppercase' }}>
          INITIALIZING DIGITAL TWIN
        </div>
        <div style={{ fontSize: 8, color: '#1a1a1a', letterSpacing: '2px' }}>
          CONNECTING TO BACKEND...
        </div>
        {error && (
          <div style={{
            marginTop:  12,
            fontSize:   9,
            color:      '#cc4444',
            border:     '0.5px solid #8b2020',
            padding:    '5px 12px',
            letterSpacing: '1px',
          }}>
            !! {error}
          </div>
        )}
      </div>
    )
  }

  return (
    <div style={{ minHeight: '100vh', background: '#0a0a0a', color: '#e8e8e2' }}>

      {/* ── TOPBAR ─────────────────────────────────────────────────────────── */}
      <header style={{
        borderBottom: '0.5px solid #1c1c1c',
        padding:      '10px 18px',
        display:      'flex',
        alignItems:   'center',
        justifyContent: 'space-between',
        flexWrap:     'wrap',
        gap:          12,
        background:   '#0a0a0a',
      }}>
        {/* Left */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <div style={{ fontSize: 9, color: '#555', letterSpacing: '2px', textTransform: 'uppercase' }}>
            PTDT // SUBSTATION A // BAY 3
          </div>
          <div style={{ fontSize: 15, fontWeight: 600, color: '#e8e8e2', letterSpacing: '0.5px', textTransform: 'uppercase' }}>
            Transformer T1 — Digital Twin
          </div>
          <div style={{ fontSize: 9, color: '#444', letterSpacing: '1.5px', textTransform: 'uppercase' }}>
            11KV · IEEE C57.91 THERMAL MODEL · IEC 60599 DGA · REAL-TIME AI MONITORING
          </div>
        </div>

        {/* Right */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 5 }}>
            <StatusPill label={statusLabel} borderColor={statusBorder} color={statusColor} />
            {live && (
              <span style={{ fontSize: 8, color: '#2a2a2a', letterSpacing: '1px' }}>
                TICK #{live.tick} · {new Date(live.timestamp).toLocaleTimeString()}
                <span className="blink" style={{ marginLeft: 4 }}>_</span>
              </span>
            )}
            {live?.active_fault && live.active_fault !== 'none' && (
              <span className="blink" style={{ fontSize: 8, color: '#cc4444', letterSpacing: '1px' }}>
                !! ACTIVE: {live.active_fault.toUpperCase().replace(/_/g, ' ')}
              </span>
            )}
          </div>
          <HealthGauge score={healthScore} riskLevel={riskLevel} />
        </div>
      </header>

      {/* Error banner */}
      {error && (
        <div style={{
          background:    '#110000',
          borderBottom:  '0.5px solid #8b2020',
          padding:       '6px 18px',
          fontSize:       9,
          color:          '#cc4444',
          letterSpacing:  '1px',
        }}>
          !! BACKEND UNREACHABLE — {error} — Start uvicorn on port 8000
        </div>
      )}

      {/* ── KPI GRID ───────────────────────────────────────────────────────── */}
      <SectionLabel>Live Sensor Readings</SectionLabel>
      <div style={{
        display:             'grid',
        gridTemplateColumns: 'repeat(5, 1fr)',
        borderBottom:        '0.5px solid #1c1c1c',
      }}>
        {[
          { label: 'Top Oil Temp',    value: live?.top_oil_temperature,  unit: '°C',   key: 'top_oil_temperature'  },
          { label: 'Winding Temp',    value: live?.winding_temperature,   unit: '°C',   key: 'winding_temperature'  },
          { label: 'Load Current',    value: live?.load_current,          unit: 'A',    key: 'load_current'         },
          { label: 'Power Factor',    value: live?.power_factor,          unit: '',     key: 'power_factor'         },
          { label: 'H₂ Gas',          value: live?.dissolved_gas_H2,      unit: 'ppm',  key: 'dissolved_gas_H2'     },
          { label: 'C₂H₂ Gas',        value: live?.dissolved_gas_C2H2,    unit: 'ppm',  key: 'dissolved_gas_C2H2'   },
          { label: 'Voltage',         value: live?.voltage,               unit: 'kV',   key: 'voltage'              },
          { label: 'Vibration RMS',   value: live?.vibration_rms,         unit: 'mm/s', key: 'vibration_rms'        },
          { label: 'Insulation Res.', value: live?.insulation_resistance,  unit: 'MΩ',   key: 'insulation_resistance'},
          { label: 'Load',            value: live?.load_percentage,        unit: '%',    key: 'load_percentage'      },
        ].map((kpi) => (
          <div key={kpi.key} style={{ borderRight: '0.5px solid #1c1c1c' }}>
            <KPICard
              label={kpi.label}
              value={kpi.value}
              unit={kpi.unit}
              sensorKey={kpi.key}
              prevValue={prevLive?.[kpi.key]}
            />
          </div>
        ))}
      </div>

      {/* ── CHARTS ─────────────────────────────────────────────────────────── */}
      <SectionLabel>Trend Analysis</SectionLabel>
      <div style={{
        display:             'grid',
        gridTemplateColumns: '1fr 1fr',
        borderBottom:        '0.5px solid #1c1c1c',
      }}>
        <div style={{ borderRight: '0.5px solid #1c1c1c' }}>
          <SensorChart
            title="Temperature — Oil & Winding (°C)"
            data={history} type="line"
            series={[
              { key: 'top_oil_temperature', label: 'Top Oil',  color: '#888888', threshold: 95  },
              { key: 'winding_temperature',  label: 'Winding', color: '#c9952a', threshold: 110 },
            ]}
          />
        </div>
        <div>
          <SensorChart
            title="Load Current (A)"
            data={history} type="area"
            series={[{
              key: 'load_current', label: 'Current (A)',
              color: '#3a9455', fillOpacity: 0.12, threshold: 500,
            }]}
          />
        </div>
        <div style={{ borderRight: '0.5px solid #1c1c1c' }}>
          <SensorChart
            title="Dissolved Gas Analysis — DGA (ppm)"
            data={history} type="line"
            series={[
              { key: 'dissolved_gas_H2',   label: 'H₂ (ppm)',    color: '#c9952a', threshold: 300 },
              { key: 'dissolved_gas_C2H2', label: 'C₂H₂ (ppm)',  color: '#cc4444', threshold: 3   },
            ]}
          />
        </div>
        <div>
          <SensorChart
            title="Health Score (%)"
            data={buildHealthHistory(history)} type="area"
            series={[{ key: 'health_score', label: 'Health (%)', color: '#555555', fillOpacity: 0.15, threshold: 50 }]}
          />
        </div>
      </div>

      {/* ── FAULT DETECTION ────────────────────────────────────────────────── */}
      <SectionLabel>Fault Detection &amp; Alert Log</SectionLabel>
      <FaultPanel prediction={prediction} alerts={alerts} />

      {/* ── PREDICTIVE MAINTENANCE ─────────────────────────────────────────── */}
      <SectionLabel>Predictive Maintenance — RUL</SectionLabel>
      <MaintenancePanel rul={rul} history={history} />

      {/* ── FAULT INJECTION BAR ────────────────────────────────────────────── */}
      <FaultInjector />

      {/* ── ABOUT PANEL ────────────────────────────────────────────────────── */}
      <AboutPanel />

      {/* ── FOOTER ─────────────────────────────────────────────────────────── */}
      <div style={{
        borderTop:     '0.5px solid #141414',
        padding:       '8px 18px',
        display:       'flex',
        justifyContent:'space-between',
        fontSize:       8,
        color:          '#222',
        letterSpacing:  '1.5px',
        textTransform:  'uppercase',
      }}>
        <span>Power Transformer Digital Twin · IEEE C57.91 · IEC 60599</span>
        <span>FastAPI + React + Scikit-Learn</span>
      </div>
    </div>
  )
}
