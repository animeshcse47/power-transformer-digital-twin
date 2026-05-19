import React from 'react'

export default function HealthGauge({ score = 0, riskLevel = 'Healthy' }) {
  const r   = 22
  const cx  = 26
  const cy  = 26
  const circ = 2 * Math.PI * r
  const clamped = Math.max(0, Math.min(100, score))
  const offset  = circ * (1 - clamped / 100)

  const arcColor =
    riskLevel === 'Critical' ? '#cc4444' :
    riskLevel === 'Warning'  ? '#c9952a' :
    '#2a6640'

  const textColor =
    riskLevel === 'Critical' ? '#cc4444' :
    riskLevel === 'Warning'  ? '#c9952a' :
    '#3a9455'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
      <svg width="52" height="52" viewBox="0 0 52 52">
        <circle cx={cx} cy={cy} r={r} fill="none" stroke="#1c1c1c" strokeWidth="4" />
        <circle
          cx={cx} cy={cy} r={r}
          fill="none"
          stroke={arcColor}
          strokeWidth="4"
          strokeLinecap="butt"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          transform={`rotate(-90 ${cx} ${cy})`}
          style={{ transition: 'stroke-dashoffset 0.8s ease, stroke 0.4s ease' }}
        />
        <text x={cx} y={cy - 2} textAnchor="middle" fill={textColor}
          fontSize="11" fontWeight="700" fontFamily="'IBM Plex Mono', monospace">
          {clamped.toFixed(0)}
        </text>
        <text x={cx} y={cy + 9} textAnchor="middle" fill="#555"
          fontSize="6" fontFamily="'IBM Plex Mono', monospace" letterSpacing="1">
          HEALTH %
        </text>
      </svg>
    </div>
  )
}
