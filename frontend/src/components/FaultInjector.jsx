import React, { useState } from 'react'

const FAULTS = [
  { id: 'overheating',       label: '⚡ OVERHEATING',       sub: 'Top-oil > 100°C' },
  { id: 'partial_discharge', label: '⚡ PARTIAL DISCHARGE',  sub: 'C₂H₂ rise / PF drop' },
  { id: 'overload',          label: '⚡ OVERLOAD',           sub: 'Load current > 500A' },
]

export default function FaultInjector() {
  const [loading,  setLoading]  = useState(null)
  const [injected, setInjected] = useState(null)
  const [msg,      setMsg]      = useState('')

  async function inject(faultId) {
    setLoading(faultId)
    setMsg('')
    try {
      const res  = await fetch('/simulator/inject', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ fault: faultId }),
      })
      const data = await res.json()
      if (data.success) {
        setInjected(faultId)
        setMsg(`INJECTED: ${faultId.toUpperCase().replace('_', ' ')}`)
        setTimeout(() => { setInjected(null); setMsg('') }, 12000)
      } else {
        setMsg('INJECTION FAILED')
      }
    } catch {
      setMsg('NETWORK ERROR')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div style={{
      borderTop:  '0.5px solid #1c1c1c',
      padding:    '10px 18px',
      background: '#0a0a0a',
      display:    'flex',
      alignItems: 'center',
      gap:        16,
      flexWrap:   'wrap',
    }}>
      <span style={{ fontSize: 8, color: '#444', letterSpacing: '2px', textTransform: 'uppercase' }}>
        INJECT:
      </span>

      {FAULTS.map((f) => {
        const isActive  = injected === f.id
        const isLoading = loading  === f.id
        return (
          <button
            key={f.id}
            onClick={() => inject(f.id)}
            disabled={!!loading}
            style={{
              fontFamily:    "'IBM Plex Mono', monospace",
              fontSize:      9,
              letterSpacing: '1.5px',
              textTransform: 'uppercase',
              background:    isActive ? 'transparent' : 'transparent',
              border:        `0.5px solid ${isActive ? '#cc4444' : '#333'}`,
              color:         isActive ? '#cc4444' : '#888',
              padding:       '5px 12px',
              cursor:        loading ? 'not-allowed' : 'pointer',
              opacity:       loading && !isLoading ? 0.4 : 1,
              transition:    'border-color 0.15s, color 0.15s',
            }}
            onMouseEnter={(e) => {
              if (!loading) {
                e.currentTarget.style.borderColor = '#cc4444'
                e.currentTarget.style.color       = '#cc4444'
              }
            }}
            onMouseLeave={(e) => {
              if (!isActive) {
                e.currentTarget.style.borderColor = '#333'
                e.currentTarget.style.color       = '#888'
              }
            }}
          >
            {isLoading ? 'INJECTING...' : f.label}
          </button>
        )
      })}

      {msg && (
        <span style={{ fontSize: 9, color: '#c9952a', letterSpacing: '1px' }}>{msg}</span>
      )}

      <span style={{ marginLeft: 'auto', fontSize: 8, color: '#333', letterSpacing: '1px' }}>
        SIMULATION MODE · NOT LIVE HARDWARE
      </span>
    </div>
  )
}
