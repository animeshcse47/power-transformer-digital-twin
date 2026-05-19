import React from 'react'
import {
  ResponsiveContainer, LineChart, AreaChart,
  Line, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ReferenceLine,
} from 'recharts'

function fmtTime(ts) {
  if (!ts) return ''
  try { return new Date(ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) }
  catch { return '' }
}

const TooltipBox = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background:  '#111',
      border:      '0.5px solid #333',
      padding:     '6px 10px',
      fontSize:    10,
      fontFamily:  "'IBM Plex Mono', monospace",
      color:       '#e8e8e2',
    }}>
      <div style={{ color: '#555', marginBottom: 4, fontSize: 9 }}>{fmtTime(label)}</div>
      {payload.map((p, i) => (
        <div key={i} style={{ color: p.color, lineHeight: '18px' }}>
          {p.name}: <span style={{ color: '#e8e8e2' }}>
            {typeof p.value === 'number' ? p.value.toFixed(3) : p.value}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function SensorChart({ title, data = [], series = [], type = 'line', height = 120 }) {
  const Chart = type === 'area' ? AreaChart : LineChart

  return (
    <div style={{
      background:   'transparent',
      borderBottom: '0.5px solid #1c1c1c',
      padding:      '10px 14px 12px',
    }}>
      <div style={{
        fontSize:      8,
        color:         '#555',
        letterSpacing: '2px',
        textTransform: 'uppercase',
        marginBottom:  10,
      }}>
        {title}
      </div>

      <ResponsiveContainer width="100%" height={height}>
        <Chart data={data} margin={{ top: 2, right: 6, left: -24, bottom: 0 }}>
          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#1a1a1a"
            vertical={false}
          />
          <XAxis
            dataKey="timestamp"
            tickFormatter={fmtTime}
            tick={{ fill: '#555', fontSize: 8, fontFamily: "'IBM Plex Mono', monospace" }}
            axisLine={{ stroke: '#1c1c1c' }}
            tickLine={false}
            interval="preserveStartEnd"
          />
          <YAxis
            tick={{ fill: '#555', fontSize: 8, fontFamily: "'IBM Plex Mono', monospace" }}
            axisLine={false}
            tickLine={false}
            width={38}
          />
          <Tooltip content={<TooltipBox />} />
          <Legend
            wrapperStyle={{
              fontSize:   8,
              color:      '#555',
              fontFamily: "'IBM Plex Mono', monospace",
              paddingTop: 6,
            }}
            iconType="plainline"
            iconSize={10}
          />

          {series.map((s) => {
            if (type === 'area') return (
              <Area key={s.key} type="monotone" dataKey={s.key} name={s.label}
                stroke={s.color} fill={s.color} fillOpacity={s.fillOpacity ?? 0.12}
                strokeWidth={1} dot={false} isAnimationActive={false} />
            )
            return (
              <Line key={s.key} type="monotone" dataKey={s.key} name={s.label}
                stroke={s.color} strokeWidth={1} dot={false} isAnimationActive={false} />
            )
          })}

          {series.map((s) => s.threshold ? (
            <ReferenceLine key={`ref-${s.key}`} y={s.threshold}
              stroke="#8b2020" strokeDasharray="4 4"
              label={{ value: String(s.threshold), fill: '#8b2020', fontSize: 7, fontFamily: "'IBM Plex Mono', monospace" }}
            />
          ) : null)}
        </Chart>
      </ResponsiveContainer>
    </div>
  )
}
