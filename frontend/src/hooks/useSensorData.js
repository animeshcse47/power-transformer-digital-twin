/**
 * useSensorData.js
 * Custom React hook that polls all backend API endpoints every 5 seconds.
 * Returns live sensor data, ML predictions, health score, RUL, and history.
 */

import { useState, useEffect, useCallback, useRef } from 'react'

const API = ''   // empty = use Vite proxy (same origin)
const POLL_MS = 5000

export function useSensorData() {
  const [live, setLive]         = useState(null)
  const [history, setHistory]   = useState([])
  const [prediction, setPred]   = useState(null)
  const [health, setHealth]     = useState(null)
  const [rul, setRul]           = useState(null)
  const [alerts, setAlerts]     = useState([])
  const [loading, setLoading]   = useState(true)
  const [error, setError]       = useState(null)

  const alertsRef = useRef(alerts)
  alertsRef.current = alerts

  const fetchAll = useCallback(async () => {
    try {
      const [liveRes, histRes, healthRes, rulRes] = await Promise.all([
        fetch(`${API}/sensor/live`),
        fetch(`${API}/sensor/history?n=120`),
        fetch(`${API}/ml/health`),
        fetch(`${API}/ml/rul`),
      ])

      if (!liveRes.ok) throw new Error('Backend unreachable')

      const liveData   = await liveRes.json()
      const histData   = await histRes.json()
      const healthData = await healthRes.json()
      const rulData    = await rulRes.json()

      setLive(liveData)
      setHistory(histData)
      setHealth(healthData)
      setRul(rulData)
      setError(null)

      // Run prediction on latest reading
      const predRes = await fetch(`${API}/ml/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),   // use latest live reading on server
      })
      const predData = await predRes.json()
      setPred(predData)

      // Append to alert log if anomaly or fault detected
      if (predData.is_anomaly || predData.fault_id !== 0) {
        const newAlert = {
          id:         Date.now(),
          timestamp:  liveData.timestamp,
          fault_type: predData.fault_type,
          confidence: predData.confidence,
          anomaly:    predData.is_anomaly,
        }
        setAlerts(prev => [newAlert, ...prev].slice(0, 10))
      }

      setLoading(false)
    } catch (err) {
      setError(err.message)
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchAll()
    const id = setInterval(fetchAll, POLL_MS)
    return () => clearInterval(id)
  }, [fetchAll])

  return { live, history, prediction, health, rul, alerts, loading, error }
}
