import { useState, type FormEvent } from 'react'
import { Activity, Eye, Github, KeyRound, LogOut, Network, Plus, Radar, RefreshCw, ScrollText, ShieldCheck } from 'lucide-react'
import './App.css'
import { useOperator } from '@/hooks/useOperator'
import { operatorApi } from '@/lib/operator-api'
import type { Mission, Step } from '@/types/operator'
import NowPage from '@/pages/NowPage'
import MissionsPage from '@/pages/MissionsPage'
import ScreenPage from '@/pages/ScreenPage'
import ProvidersPage from '@/pages/ProvidersPage'
import UpdatesPage from '@/pages/UpdatesPage'
import MissionDialog from '@/components/MissionDialog'
import NewMissionDialog, { type NewMissionPayload } from '@/components/NewMissionDialog'
import { InlineNotice, Modal } from '@/components/operator-ui'

const navigation = [
  { id: 'now', label: 'Now', icon: Radar },
  { id: 'missions', label: 'Missions', icon: ScrollText },
  { id: 'screen', label: 'Screen', icon: Eye },
  { id: 'providers', label: 'Providers', icon: Network },
  { id: 'updates', label: 'Updates', icon: RefreshCw },
]

function parseCommand(value: string) {
  const parts: string[] = []
  const pattern = /"([^"]*)"|'([^']*)'|(\S+)/g
  let match: RegExpExecArray | null
  while ((match = pattern.exec(value))) parts.push(match[1] ?? match[2] ?? match[3])
  return parts
}

export default function App() {
  const operator = useOperator()
  const { data, busy, run, setNotice, setError } = operator
  const [page, setPage] = useState('now')
  const [newMission, setNewMission] = useState(false)
  const [selectedMissionId, setSelectedMissionId] = useState('')
  const [systemOpen, setSystemOpen] = useState(false)
  const [token, setToken] = useState('')

  const createMission = (payload: NewMissionPayload) => run(async () => {
    const steps: Partial<Step>[] = payload.mode === 'command'
      ? [{ title: 'Execute the reviewed command', kind: 'command', command: parseCommand(payload.command), risk: 'sensitive' }, { title: 'Package workspace evidence', kind: 'package' }]
      : payload.mode === 'assemble'
        ? [{ title: 'Prepare the uploaded application', kind: 'package' }]
        : []
    if (payload.repository) steps.push({ title: 'Publish the approved workspace to GitHub', kind: 'github', risk: 'critical', config: { repository: payload.repository, branch: payload.branch, create_private: true } })
    let mission = await operatorApi.createMission(payload.objective, steps)
    if (payload.file) await operatorApi.upload(mission.id, payload.file, payload.mode === 'assemble')
    if (payload.mode === 'assemble') mission = await operatorApi.assemble(mission.id)
    return mission
  }, 'Draft created; no execution has started').then((mission) => {
    if (mission) { setNewMission(false); setSelectedMissionId(mission.id) }
  })

  const missionAction = (mission: Mission, action: 'approve' | 'start' | 'stop') => run(async () => {
    if (action === 'approve') return operatorApi.approve(mission)
    if (action === 'start') return operatorApi.start(mission.id)
    return operatorApi.stop(mission.id)
  }, action === 'approve' ? 'Exact plan approved' : action === 'start' ? 'Autonomous execution started' : 'Stop requested')

  const acceptRecommendation = (id: string) => run(() => operatorApi.acceptRecommendation(id)).then((result) => {
    if (result?.mission) setSelectedMissionId(result.mission.id)
    else if (result?.upload_required) { setNewMission(true); setNotice('Choose Assemble to preserve and inspect the downloaded ZIP') }
  })

  if (operator.checking) return <main className="boot-screen"><Radar size={36} /><span>Restoring operator session…</span></main>

  if (!operator.authenticated || !data) return <main className="login-screen">
    <section className="login-brand"><div className="brand-mark"><Radar size={34} /><span /></div><span className="eyebrow">AUTOMIND · R1.2</span><h1>Your computer.<br /><em>Your boundaries.</em></h1><p>A proactive Linux operator with native phone awareness, real execution, specialist delegation, and owner-controlled evolution.</p><div className="login-principles"><span><ShieldCheck size={16} />Exact-plan approval</span><span><Activity size={16} />Audited execution</span><span><Github size={16} />Bounded publishing</span></div></section>
    <form className="login-form" onSubmit={(event: FormEvent) => { event.preventDefault(); operator.login(token) }}>
      <KeyRound size={24} /><span className="eyebrow">OWNER AUTHORIZATION</span><h2>Connect to this operator</h2><p>Enter the owner token from your Linux service environment or startup log.</p>
      <label>Owner token<input type="password" required autoComplete="current-password" value={token} onChange={(event) => setToken(event.target.value)} placeholder="Paste owner token" /></label>
      {operator.error && <InlineNotice kind="error">{operator.error}</InlineNotice>}
      <button className="primary-button full-width" disabled={busy} type="submit">{busy ? 'Connecting…' : 'Open mission control'}</button>
      <small>The token stays in this browser’s local storage. Provider and GitHub credentials never enter it.</small>
    </form>
  </main>

  const selectedMission = data.missions.find((mission) => mission.id === selectedMissionId)
  return <div className="operator-shell">
    <header className="top-bar"><button className="wordmark" onClick={() => setPage('now')} aria-label="AutoMind home"><span className="mini-radar"><Radar size={20} /></span><span>AUTOMIND<small>OPERATOR · R1.2</small></span></button><div className="top-actions"><span className="connection-pill"><span className="status-dot" />BOUNDED</span><button className="icon-button" onClick={() => setSystemOpen(true)} aria-label="Open system and audit status"><ShieldCheck size={20} /></button></div></header>
    <div className="ambient-grid" aria-hidden="true" />
    <main className="main-content">
      {page === 'now' && <NowPage data={data} busy={busy} onNew={() => setNewMission(true)} onMission={(mission) => setSelectedMissionId(mission.id)} onAccept={acceptRecommendation} onDismiss={(id) => run(() => operatorApi.dismissRecommendation(id), 'Recommendation dismissed')} onDownload={(id, name) => run(() => operatorApi.downloadArtifact(id, name), 'Artifact download started')} />}
      {page === 'missions' && <MissionsPage missions={data.missions} onMission={(mission) => setSelectedMissionId(mission.id)} onNew={() => setNewMission(true)} />}
      {page === 'screen' && <ScreenPage data={data} busy={busy} onPause={(paused) => run(() => operatorApi.setObservationPaused(paused), paused ? 'Observation intake paused' : 'Observation intake resumed')} />}
      {page === 'providers' && <ProvidersPage data={data} busy={busy} onTest={(name) => run(async () => { const result = await operatorApi.testProvider(name); if (!result.ok) throw new Error('Provider responded but did not return the expected confirmation'); return result }, 'Live provider request verified')} />}
      {page === 'updates' && <UpdatesPage data={data} busy={busy} onStage={(version, url, hash) => run(() => operatorApi.stageUpdate(version, url, hash), 'Update bytes verified; awaiting approval')} onAction={(id, action) => run(() => operatorApi.updateAction(id, action), action === 'approve' ? 'Update archive approved' : 'Release applied; restart required')} />}
    </main>
    <button className="floating-action" onClick={() => setNewMission(true)} aria-label="Create a new mission"><Plus size={24} /></button>
    <nav className="bottom-nav" aria-label="Operator navigation">{navigation.map((item) => { const Icon = item.icon; return <button key={item.id} className={page === item.id ? 'active' : ''} onClick={() => setPage(item.id)} aria-current={page === item.id ? 'page' : undefined}><Icon size={20} /><span>{item.label}</span>{item.id === 'now' && data.recommendations.some((rec) => rec.status === 'open') && <i />}</button> })}</nav>
    {newMission && <NewMissionDialog busy={busy} onClose={() => setNewMission(false)} onSubmit={createMission} />}
    {selectedMission && <MissionDialog key={selectedMission.id} initial={selectedMission} artifacts={data.artifacts} busy={busy} onClose={() => setSelectedMissionId('')} onAction={missionAction} onDownload={(id, name) => run(() => operatorApi.downloadArtifact(id, name), 'Artifact download started')} />}
    {systemOpen && <Modal title="System and audit" subtitle="OWNER CONTROL" onClose={() => setSystemOpen(false)}>
      <div className="system-status"><ShieldCheck size={26} /><h3>{data.audit.valid ? 'Audit chain verified' : 'Audit chain failure'}</h3><p>{data.audit.entries} append-only entries. Every approval, execution, provider test, observation, and update transition is hash-linked.</p><code>{data.audit.head || 'No head hash'}</code></div>
      <div className="system-facts"><div><span>Operator</span><strong>r{data.version}</strong></div><div><span>Core adapter</span><strong>{data.automind_adapter.replaceAll('_', ' ')}</strong></div><div><span>Observation</span><strong>{data.observation_paused ? 'paused' : 'accepting events'}</strong></div></div>
      <button className="secondary-button full-width" onClick={operator.logout}><LogOut size={17} />Disconnect this browser</button>
    </Modal>}
    <div className="toast-region" aria-live="polite">{operator.error && <InlineNotice kind="error">{operator.error}<button onClick={() => setError('')} aria-label="Dismiss error">×</button></InlineNotice>}{operator.notice && <InlineNotice kind="success">{operator.notice}</InlineNotice>}</div>
  </div>
}
