import React from 'react'

function faultBorderColor(ft) {
  if (!ft || ft === 'Normal') return '#2a6640'
  if (ft === 'Overheating' || ft === 'Overload') return '#8b2020'
  return '#b8860b'
}
function faultTextColor(ft) {
  if (!ft || ft === 'Normal') return '#3a9455'
  if (ft === 'Overheating' || ft === 'Overload') return '#cc4444'
  return '#c9952a'
}

function FaultBadge({ faultType }) {
  return (
    <span style={{
      fontSize:      9,
      letterSpacing: '1.5px',
      textTransform: 'uppercase',
      padding:       '3px 10px',
      border:        `0.5px solid ${faultBorderColor(faultType)}`,
      color:         faultTextColor(faultType),
      background:    'transparent',
      fontFamily:    "'IBM Plex Mono', monospace",
    }}>
      {faultType || 'UNKNOWN'}
    </span>
  )
}

function AlertRow({ alert }) {
  const color =
    alert.fault_type === 'Normal' ? '#888' :
    alert.fault_type === 'Overheating' || alert.fault_type === 'Overload' ? '#cc4444' :
    '#c9952a'

  return (
    <div style={{
      display:       'flex',
      gap:           12,
      alignItems:    'center',
      padding:       '4px 0',
      borderBottom:  '0.5px solid #141414',
      fontSize:      9,
      fontFamily:    "'IBM Plex Mono', monospace",
    }}>
      <span style={{ color: '#444', minWidth: 64, flexShrink: 0 }}>
        {alert.timestamp ? new Date(alert.timestamp).toLocaleTimeString() : '—'}
      </span>
      <span style={{ color, flex: 1 }}>
        {alert.fault_type?.toUpperCase()}
        {alert.anomaly ? ' · ANOMALY' : ''}
      </span>
      <span style={{ color: '#444' }}>
        {(alert.confidence * 100).toFixed(0)}%
      </span>
    </div>
  )
}

export default function FaultPanel({ prediction, alerts = [] }) {
  const confPct    = prediction ? (prediction.confidence * 100).toFixed(1) : '—'
  const anomalyPct = prediction ? (prediction.anomaly_score * 100).toFixed(1) : '—'
  const isAnomaly  = prediction?.is_anomaly

  return (
    <div style={{
      display: 'grid',
      gridTemplateColumns: '1fr 1fr',
      borderTop: '0.5px solid #1c1c1c',
    }}>

      {/* LEFT — AI Classification */}
      <div style={{
        padding:     '10px 14px',
        borderRight: '0.5px solid #1c1c1c',
        background:  '#0f0f0f',
      }}>
        <div style={{ fontSize: 9, color: '#444', letterSpacing: '2.5px', textTransform: 'uppercase', marginBottom: 10 }}>
          AI Fault Classification
        </div>

        {!prediction ? (
          <div style={{ color: '#333', fontSize: 9 }}>WAITING FOR DATA...</div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <FaultBadge faultType={prediction.fault_type} />

            {/* Confidence */}
            <div>
              <div style={{ fontSize: 8, color: '#555', letterSpacing: '1px', marginBottom: 4 }}>CONFIDENCE</div>
              <div style={{ fontSize: 13, color: '#e8e8e2', fontWeight: 600, marginBottom: 5 }}>{confPct}%</div>
              <div style={{ height: 3, background: '#1c1c1c', width: '100%' }}>
                <div style={{
                  height: 3,
                  width:  `${confPct}%`,
                  background: '#c9952a',
                  transition: 'width 0.6s ease',
                }} />
              </div>
            </div>

            {/* Anomaly score */}
            <div>
              <div style={{ fontSize: 8, color: '#555', letterSpacing: '1px', marginBottom: 3 }}>ANOMALY SCORE</div>
              <div style={{
                fontSize:   13,
                fontWeight: 600,
                color:      parseFloat(anomalyPct) > 50 ? '#cc4444' : '#888',
              }}>
                {anomalyPct}%
                {isAnomaly && (
                  <span className="blink" style={{ marginLeft: 8, fontSize: 9, color: '#cc4444', letterSpacing: '1px' }}>
                    !! ANOMALY
                  </span>
                )}
              </div>
            </div>

            {/* Probability breakdown */}
            {prediction.probabilities && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 5, marginTop: 2 }}>
                {Object.entries(prediction.probabilities).map(([label, prob]) => (
                  <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                    <span style={{ fontSize: 8, color: '#444', width: 110, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                      {label}
                    </span>
                    <div style={{ flex: 1, height: 1, background: '#1a1a1a', position: 'relative' }}>
                      <div style={{
                        position:   'absolute',
                        top:        0, left: 0,
                        height:     1,
                        width:      `${(prob * 100).toFixed(0)}%`,
                        background: '#555',
                        transition: 'width 0.6s ease',
                      }} />
                    </div>
                    <span style={{ fontSize: 8, color: '#444', width: 24, textAlign: 'right' }}>
                      {(prob * 100).toFixed(0)}%
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* RIGHT — Alert log */}
      <div style={{ padding: '10px 14px', background: '#0f0f0f' }}>
        <div style={{ fontSize: 9, color: '#444', letterSpacing: '2.5px', textTransform: 'uppercase', marginBottom: 10 }}>
          Alert Log
        </div>
        <div style={{ maxHeight: 160, overflowY: 'auto' }}>
          {alerts.length === 0 ? (
            <div style={{ fontSize: 9, color: '#2a2a2a' }}>NO ALERTS RECORDED</div>
          ) : (
            alerts.map((a) => <AlertRow key={a.id} alert={a} />)
          )}
        </div>
      </div>
    </div>
  )
}
