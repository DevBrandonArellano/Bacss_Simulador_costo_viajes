import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { ErrorBoundary } from './components/ErrorBoundary.tsx'
import { applyTheme, readStoredPreference } from './hooks/useTheme'

// Aplica el tema guardado antes del primer render (también en login/registro,
// donde no hay selector de tema montado).
applyTheme(readStoredPreference())

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </StrictMode>,
)
