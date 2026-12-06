import type { ReactNode } from 'react'
import { Boxes, Cable, FileArchive, FolderKanban, LayoutDashboard, ListChecks, RefreshCw, SquareTerminal, Upload } from 'lucide-react'
import { useComputer } from '@/context/ComputerContext'
import type { View } from '@/types'
import { BrandMark } from './Brand'
import { ProjectPicker, StatusBadge } from './Common'

export const navigation: Array<{ id: View; label: string; short: string; icon: typeof LayoutDashboard }> = [
  { id: 'overview', label: 'Mission control', short: 'Home', icon: LayoutDashboard },
  { id: 'projects', label: 'Projects', short: 'Projects', icon: FolderKanban },
  { id: 'editor', label: 'Editor Mode', short: 'Editor', icon: Upload },
  { id: 'plan', label: 'Work plan', short: 'Plan', icon: ListChecks },
  { id: 'runs', label: 'Execution', short: 'Runs', icon: SquareTerminal },
  { id: 'artifacts', label: 'Artifacts', short: 'Files', icon: FileArchive },
  { id: 'settings', label: 'Settings', short: 'Settings', icon: Cable },
]

export default function AppShell({ view, onNavigate, children }: { view: View; onNavigate: (view: View) => void; children: ReactNode }) {
  const { health, selectedProject, projects, refresh, refreshing, notice } = useComputer()
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <button className="brand-lockup" onClick={() => onNavigate('overview')} aria-label="Open mission control"><BrandMark /><span>AUTOMIND<small>PERSONAL COMPUTER</small></span></button>
        <div className="sidebar-section-label">CONTROL SURFACE</div>
        <nav className="side-nav" aria-label="Primary navigation">
          {navigation.map((item, index) => {
            const Icon = item.icon
            return <button key={item.id} className={view === item.id ? 'active' : ''} onClick={() => onNavigate(item.id)}><span className="nav-index">0{index + 1}</span><Icon size={17} /><span>{item.label}</span></button>
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="computer-status"><StatusBadge status={health?.status || 'offline'} /><span>Linux host</span></div>
          <div className="sidebar-meta"><span>CORE</span><strong>AutoMind {health?.version || '—'}</strong></div>
          <div className="sidebar-meta"><span>REMOTE MCP</span><strong>{health?.mcp_remote_url || 'Not configured'}</strong></div>
        </div>
      </aside>
      <div className="main-column">
        <header className="topbar">
          <div className="mobile-brand"><BrandMark size={28} /><span>APC / {view.toUpperCase()}</span></div>
          <div className="topbar-project"><Boxes size={16} /><span>{selectedProject?.name || (projects.length ? 'Select a project' : 'No project selected')}</span></div>
          <div className="topbar-actions">
            <ProjectPicker />
            <button className="icon-button refresh-button" onClick={() => refresh().catch(() => undefined)} disabled={refreshing} aria-label="Refresh computer state" title="Refresh computer state"><RefreshCw className={refreshing ? 'spin' : ''} size={18} /></button>
            <StatusBadge status={health?.status || 'offline'} label={health?.status === 'online' ? 'Online' : 'Offline'} />
          </div>
        </header>
        <main className="main-content">{children}</main>
      </div>
      <nav className="bottom-nav" aria-label="Phone navigation">
        {navigation.map((item) => {
          const Icon = item.icon
          return <button key={item.id} className={view === item.id ? 'active' : ''} onClick={() => onNavigate(item.id)} aria-current={view === item.id ? 'page' : undefined}><Icon size={19} /><span>{item.short}</span></button>
        })}
      </nav>
      {notice && <div className={`toast ${notice.tone}`} role="status" key={notice.id}>{notice.message}</div>}
    </div>
  )
}
