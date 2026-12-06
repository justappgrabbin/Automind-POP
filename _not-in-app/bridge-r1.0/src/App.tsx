import { lazy, Suspense, useEffect, useState } from 'react'
import AppShell from '@/components/AppShell'
import ConnectScreen from '@/components/ConnectScreen'
import { ComputerProvider, useComputer } from '@/context/ComputerContext'
import Overview from '@/pages/Overview'
import type { View } from '@/types'

const Projects = lazy(() => import('@/pages/Projects'))
const Editor = lazy(() => import('@/pages/Editor'))
const Plan = lazy(() => import('@/pages/Plan'))
const Runs = lazy(() => import('@/pages/Runs'))
const Artifacts = lazy(() => import('@/pages/Artifacts'))
const Settings = lazy(() => import('@/pages/Settings'))

const views: View[] = ['overview', 'projects', 'editor', 'plan', 'runs', 'artifacts', 'settings']

function currentView(): View {
  const value = window.location.hash.replace(/^#\/?/, '') as View
  return views.includes(value) ? value : 'overview'
}

function ComputerApp() {
  const { connected } = useComputer()
  const [view, setView] = useState<View>(currentView)

  useEffect(() => {
    const change = () => setView(currentView())
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])

  const navigate = (next: View) => {
    window.location.hash = `/${next}`
    setView(next)
    window.scrollTo({ top: 0, behavior: 'instant' })
  }

  if (!connected) return <ConnectScreen />
  return (
    <AppShell view={view} onNavigate={navigate}>
      <Suspense fallback={<div className="route-loading">Loading the live control surface…</div>}>
        {view === 'overview' && <Overview onNavigate={navigate} />}
        {view === 'projects' && <Projects onNavigate={navigate} />}
        {view === 'editor' && <Editor />}
        {view === 'plan' && <Plan />}
        {view === 'runs' && <Runs />}
        {view === 'artifacts' && <Artifacts />}
        {view === 'settings' && <Settings onNavigate={navigate} />}
      </Suspense>
    </AppShell>
  )
}

export default function App() {
  return <ComputerProvider><ComputerApp /></ComputerProvider>
}
