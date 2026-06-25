import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: '#14141f',
            color: '#e2e8f0',
            border: '1px solid #1e1e2e',
          },
          success: { iconTheme: { primary: '#22c55e', secondary: '#14141f' } },
          error: { iconTheme: { primary: '#ef4444', secondary: '#14141f' } },
        }}
      />
    </BrowserRouter>
  </React.StrictMode>,
)
