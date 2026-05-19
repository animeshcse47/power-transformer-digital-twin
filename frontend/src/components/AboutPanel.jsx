import React, { useState } from 'react'

const BLOCKS = [
  {
    label: 'WHAT IS A DIGITAL TWIN',
    body: `A Digital Twin is a real-time virtual replica of a physical asset. It mirrors the asset's live state, simulates its physical behavior using engineering equations, and runs AI models on top to detect faults before they happen. This system replicates an 11kV oil-immersed power transformer — without needing the physical hardware.`,
  },
  {
    label: 'SIMULATION LAYER',
    body: `The sensor simulator generates readings every 5 seconds using the IEEE C57.91 thermal model — the same standard used by real transformer engineers. Top-oil temperature and winding temperature are computed from load ratio using exponential thermal equations, not random numbers. Insulation resistance degrades over time following Arrhenius aging principles.`,
  },
  {
    label: 'AI / ML LAYER',
    body: `Three models run in parallel: (1) Isolation Forest for unsupervised anomaly detection — it learns the normal operating envelope and flags deviations. (2) Random Forest Classifier trained on labeled fault data to identify Overheating, Partial Discharge, and Overload. (3) Linear Regression on insulation resistance trend to predict days until maintenance is needed (RUL — Remaining Useful Life).`,
  },
  {
    label: 'FAULT INJECTION',
    body: `Three real transformer failure modes can be injected on demand: Overheating (cooling failure → top-oil > 100°C), Partial Discharge (dielectric degradation → C₂H₂ rises, power factor drops), and Overload (excessive load current > 500A → thermal stress). Each fault persists for ~1 minute of simulation time, allowing the AI to detect and classify it.`,
  },
  {
    label: 'HEALTH SCORE FORMULA',
    body: `Health = 100 − weighted_penalty. Weights follow IEEE C57.91 condition assessment: Temperature 30% (primary aging mechanism), Dissolved Gas 30% (IEC 60599 fault indicator), Insulation Resistance 20% (dielectric health), Load 10% (operational stress), Vibration 10% (mechanical condition). Score 75–100 = Healthy, 50–75 = Warning, 0–50 = Critical.`,
  },
  {
    label: 'STANDARDS USED',
    body: `IEEE C57.91 — Thermal model for oil-immersed transformers (top-oil rise, winding gradient, time constants). IEC 60599 — Dissolved gas analysis interpretation (H₂ and C₂H₂ thresholds for fault classification). IEC 60076 — Power transformer specifications. IEC 60422 — Insulation resistance monitoring and end-of-life criteria.`,
  },
]

export default function AboutPanel() {
  const [open, setOpen] = useState(null)

  return (
    <div style={{
      borderTop:  '0.5px solid #1c1c1c',
      background: '#0a0a0a',
    }}>
      {/* Header row */}
      <div style={{
        padding:       '8px 18px 5px',
        fontSize:       9,
        color:          '#444',
        letterSpacing:  '2.5px',
        textTransform:  'uppercase',
        borderBottom:   '0.5px solid #1c1c1c',
        display:        'flex',
        justifyContent: 'space-between',
        alignItems:     'center',
      }}>
        <span>About This Digital Twin</span>
        <span style={{ color: '#2a2a2a', fontSize: 8 }}>CLICK SECTION TO EXPAND</span>
      </div>

      {/* Accordion blocks */}
      <div>
        {BLOCKS.map((b, i) => {
          const isOpen = open === i
          return (
            <div key={i} style={{ borderBottom: '0.5px solid #141414' }}>
              <button
                onClick={() => setOpen(isOpen ? null : i)}
                style={{
                  width:         '100%',
                  background:    isOpen ? '#0f0f0f' : 'transparent',
                  border:        'none',
                  padding:       '9px 18px',
                  display:       'flex',
                  justifyContent:'space-between',
                  alignItems:    'center',
                  cursor:        'pointer',
                  textAlign:     'left',
                }}
              >
                <span style={{
                  fontSize:      9,
                  color:         isOpen ? '#e8e8e2' : '#555',
                  letterSpacing: '1.5px',
                  textTransform: 'uppercase',
                  fontFamily:    "'IBM Plex Mono', monospace",
                }}>
                  {b.label}
                </span>
                <span style={{ fontSize: 9, color: '#333', fontFamily: "'IBM Plex Mono', monospace" }}>
                  {isOpen ? '−' : '+'}
                </span>
              </button>

              {isOpen && (
                <div style={{
                  padding:    '0 18px 12px 18px',
                  fontSize:   10,
                  color:      '#888',
                  lineHeight: '1.7',
                  background: '#0f0f0f',
                  borderTop:  '0.5px solid #1a1a1a',
                  paddingTop: 10,
                  maxWidth:   900,
                }}>
                  {b.body}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
