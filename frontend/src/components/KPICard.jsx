import React from 'react'

const THRESHOLDS = {
  top_oil_temperature:   { hi: 95,    warn: 80  },
  winding_temperature:   { hi: 110,   warn: 90  },
  load_current:          { hi: 500,   warn: 380 },
  voltage:               { hi: 11.55, lo: 10.45 },
  power_factor:          { lo: 0.80,  warnLo: 0.88 },
  dissolved_gas_H2:      { hi: 300,   warn: 150 },
  dissolved_gas_C2H2:    { hi: 3,     warn: 1.5 },
  vibration_rms:         { hi: 4.5,   warn: 3.0 },
  insulation_resistance: { lo: 200,   warnLo: 500 },
  load_percentage:       { hi: 100,   warn: 90  },
}

function getState(key, value) {
  const t = THRESHOLDS[key]
  if (!t) return 'normal'
  if (t.hi  !== undefined && value > t.hi)   return 'fault'
  if (t.lo  !== undefined && value < t.lo)   return 'fault'
  if (t.warn   !== undefined && value > t.warn)   return 'warning'
  if (t.warnLo !== undefined && value < t.warnLo) return 'warning'
  return 'normal'
}

const STATE_STYLES = {
  normal:  { bg: '#0f0f0f',  valueColor: '#d4d0c8', border: '#1c1c1c' },
  warning: { bg: '#110e00',  valueColor: '#c9952a', border: '#3a2e00' },
  fault:   { bg: '#110000',  valueColor: '#cc4444', border: '#3a0000' },
}

export default function KPICard({ label, value, unit, sensorKey, prevValue }) {
  const state  = getState(sensorKey, value)
  const styles = STATE_STYLES[state]

  const trend =
    prevValue == null ? null :
    value > prevValue + 0.01 ? 'up' :
    value < prevValue - 0.01 ? 'down' : null

  const trendColor = trend === 'up' ? '#c9952a' : '#3a9455'

  const threshVal =
    THRESHOLDS[sensorKey]?.hi  ??
    THRESHOLDS[sensorKey]?.lo  ?? null

  return (
    <div style={{
      background:  styles.bg,
      border:      `0.5px solid ${styles.border}`,
      padding:     '10px 14px',
      position:    'relative',
      minHeight:   72,
      display:     'flex',
      flexDirection: 'column',
      gap:         4,
    }}>
      {/* Trend arrow — top right */}
      {trend && (
        <span style={{
          position:   'absolute',
          top:        8,
          right:      10,
          fontSize:   9,
          color:      trendColor,
          fontFamily: "'IBM Plex Mono', monospace",
        }}>
          {trend === 'up' ? '↑' : '↓'}
        </span>
      )}

      {/* Label */}
      <span style={{
        fontSize:      8,
        color:         '#555',
        letterSpacing: '1.5px',
        textTransform: 'uppercase',
      }}>
        {label}
      </span>

      {/* Value + unit */}
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 5 }}>
        <span style={{
          fontSize:   22,
          fontWeight: 700,
          color:      styles.valueColor,
          fontFamily: "'IBM Plex Mono', monospace",
          lineHeight: 1,
        }}>
          {typeof value === 'number' ? value.toFixed(2) : '—'}
        </span>
        <span style={{ fontSize: 9, color: '#555' }}>{unit}</span>
      </div>

      {/* Threshold exceeded */}
      {state === 'fault' && threshVal !== null && (
        <span style={{
          fontSize:      8,
          color:         '#cc4444',
          letterSpacing: '1px',
          textTransform: 'uppercase',
        }}>
          !! THRESHOLD {threshVal}
        </span>
      )}
    </div>
  )
}
