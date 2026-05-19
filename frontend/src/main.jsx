import React from 'react'
import ReactDOM from 'react-dom/client'
import { Toaster } from 'react-hot-toast'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
    <Toaster
      position="bottom-right"
      toastOptions={{
        style: {
          background: '#000',
          color: '#fff',
          border: '1px solid #333',
          borderRadius: '0',
          fontFamily: "'IBM Plex Mono', monospace",
          fontSize: '10px',
          letterSpacing: '0.08em',
          padding: '10px 14px',
        },
        duration: 3000,
      }}
    />
  </React.StrictMode>
)
