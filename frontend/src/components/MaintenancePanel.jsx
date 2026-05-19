import React, { useMemo } from 'react'
import {
  ResponsiveContainer, LineChart, Line,
  XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine,
} from 'recharts'

/* Linear regression computed in JS as specified */
function linearRegression(values) {
  const n = values.length
  if (n < 2) return { slope: 0, intercept: values[0] ?? 0 }
  let sumX = 0, sumY = 0, sumXY = 0, sumX2 = 0
  for (let i = 0; i < n; i++) {
    sumX  += i
    sumY  += values[i]
    sumXY += i * values[i]
    sumX2 += i * i
  }
  const slope     = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX)
  const intercept = (sumY - slope * sumX) / n
  return { slope, intercept }
}

const TooltipBox = ({ active, payload }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background: '#111', border: '0.5px solid #333',
      padding: '5px 9px', fontSize: 9,
      fontFamily: "'IBM Plex Mono', monospace", color: '#e8e8e2',
    }}>
      {payload.map((p, i) => (
        <div key={i} style={{ color: p.color }}>
          {p.name}: <span style={{ color: '#e8e8e2' }}>
            {typeof p.value === 'number' ? p.value.toFixed(1) : p.value}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function MaintenancePanel({ rul, history = [] }) {
  const insulSlice = history.slice(-80)

  const { slope, intercept } = useMemo(() => {
    const vals = insulSlice.map((r) => r.insulation_resistance).filter(Boolean)
    return linearRegression(vals)
  }, [insulSlice.length])

  const chartData = insulSlice.map((row, i) => ({
    i,
    insulation: row.insulation_resistance,
    trend:      parseFloat((intercept + slope * i).toFixed(2)),
  }))

  const days    = rul?.days_to_maintenance ?? 999
  const urgency = days < 7 ? 'CRITICAL' : days < 30 ? 'WARNING' : 'NOMINAL'
  const daysColor =
    urgency === 'CRITICAL' ? '#cc4444' :
    urgency === 'WARNING'  ? '#c9952a' :
    '#888'
  const pillBorder =
    urgency === 'CRITICAL' ? '#8b2020' :
    urgency === 'WARNING'  ? '#b8860b' :
    '#2a6640'
  const pillColor =
    urgency === 'CRITICAL' ? '#cc4444' :
    urgency === 'WARNING'  ? '#c9952a' :
    '#3a9455'

  const slopePerDay = slope * (86400 / 5)   // ticks → days

  return (
    <div style={{
      display:     'grid',
      gridTemplateColumns: '220px 1fr',
      borderTop:   '0.5px solid #1c1c1c',
      background:  '#0f0f0f',
    }}>

      {/* LEFT — stats */}
      <div style={{
        padding:     '14px 18px',
        borderRight: '0.5px solid #1c1c1c',
        display:     'flex',
        flexDirection: 'column',
        gap:         12,
      }}>
        <div style={{ fontSize: 9, color: '#444', letterSpacing: '2.5px', textTransform: 'uppercase' }}>
          Predictive Maintenance
        </div>

        {/* Days counter */}
        <div>
          <div style={{ fontSize: 36, fontWeight: 700, color: daysColor, lineHeight: 1, fontFamily: "'IBM Plex Mono', monospace" }}>
            {days >= 999 ? '∞' : days.toFixed(0)}
          </div>
          <div style={{ fontSize: 9, color: '#555', letterSpacing: '1.5px', textTransform: 'uppercase', marginTop: 4 }}>
            Days to Maintenance
          </div>
        </div>

        {/* Risk pill */}
        <span style={{
          fontSize:      9,
          letterSpacing: '2px',
          padding:       '3px 8px',
          border:        `0.5px solid ${pillBorder}`,
          color:         pillColor,
          background:    'transparent',
          alignSelf:     'flex-start',
          textTransform: 'uppercase',
        }}>
          ⬤ {urgency}
        </span>

        {/* Stats */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
          <StatRow label="INSULATION NOW"    value={`${rul?.current_insulation?.toFixed(0) ?? '—'} MΩ`} />
          <StatRow label="FAULT THRESHOLD"   value={`${rul?.fault_threshold ?? 200} MΩ`} />
          <StatRow
            label="INSULATION TREND"
            value={`${slopePerDay >= 0 ? '+' : ''}${slopePerDay.toFixed(2)} MΩ/day`}
            color={slopePerDay < 0 ? '#c9952a' : '#3a9455'}
          />
        </div>

        {rul?.message && rul.message !== 'OK' && (
          <div style={{ fontSize: 8, color: '#c9952a', letterSpacing: '1px', borderTop: '0.5px solid #1c1c1c', paddingTop: 8 }}>
            !! {rul.message.toUpperCase()}
          </div>
        )}
      </div>

      {/* RIGHT — chart */}
      <div style={{ padding: '14px 14px 10px' }}>
        <div style={{ fontSize: 8, color: '#555', letterSpacing: '2px', textTransform: 'uppercase', marginBottom: 10 }}>
          Insulation Resistance Trend — Last 80 Readings
        </div>
        <ResponsiveContainer width="100%" height={140}>
          <LineChart data={chartData} margin={{ top: 2, right: 6, left: -24, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1a1a1a" vertical={false} />
            <XAxis dataKey="i"
              tick={{ fill: '#555', fontSize: 8, fontFamily: "'IBM Plex Mono', monospace" }}
              axisLine={{ stroke: '#1c1c1c' }} tickLine={false} />
            <YAxis
              tick={{ fill: '#555', fontSize: 8, fontFamily: "'IBM Plex Mono', monospace" }}
              axisLine={false} tickLine={false} width={38} />
            <Tooltip content={<TooltipBox />} />
            <ReferenceLine y={rul?.fault_threshold ?? 200}
              stroke="#8b2020" strokeDasharray="4 4"
              label={{ value: 'LIMIT', fill: '#8b2020', fontSize: 7, fontFamily: "'IBM Plex Mono', monospace" }} />
            <Line type="monotone" dataKey="insulation" name="Insulation (MΩ)"
              stroke="#888" strokeWidth={1} dot={false} isAnimationActive={false} />
            <Line type="monotone" dataKey="trend" name="Regression"
              stroke="#c9952a" strokeWidth={1} strokeDasharray="4 3"
              dot={false} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

function StatRow({ label, value, color = '#888' }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
      <span style={{ fontSize: 8, color: '#444', letterSpacing: '1px', textTransform: 'uppercase' }}>{label}</span>
      <span style={{ fontSize: 9, color, fontFamily: "'IBM Plex Mono', monospace" }}>{value}</span>
    </div>
  )
}
