import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import '@fontsource/inter/400.css'
import '@fontsource/inter/500.css'
import '@fontsource/inter/600.css'
import '@fontsource/jetbrains-mono/400.css'
import '@fontsource/jetbrains-mono/500.css'
import '@fontsource/jetbrains-mono/600.css'
import './index.css'
import App from './App.tsx'


createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <nav className="unified-nav" aria-label="AutoMind workspace"><a href="/">Resonance</a><a href="/computer/" aria-current="page">Computer</a><a href="/life-tools/">Life Tools</a><a href="/source-lab/">Source Lab</a><a href="/foundry/">Foundry</a></nav>
    <BrowserRouter basename="/computer">
      <App />
    </BrowserRouter>
  </StrictMode>,
)
