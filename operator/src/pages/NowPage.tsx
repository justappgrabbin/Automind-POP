import { Activity, ArrowRight, BellRing, CheckCircle2, Download, Eye, FileArchive, Radar, X } from 'lucide-react'
import type { Mission, OperatorState } from '@/types/operator'
import { EmptyState, SectionHeading, StatusBadge, formatBytes, formatTime } from '@/components/operator-ui'

interface Props {
  data: OperatorState
  busy: boolean
  onNew: () => void
  onMission: (mission: Mission) => void
  onAccept: (id: string) => void
  onDismiss: (id: string) => void
  onDownload: (id: string, name: string) => void
}

export default function NowPage({ data, busy, onNew, onMission, onAccept, onDismiss, onDownload }: Props) {
  const open = data.recommendations.filter((item) => item.status === 'open')
  const active = data.missions.find((item) => ['running', 'awaiting_device', 'approved'].includes(item.status)) || data.missions[0]
  const latestObservation = data.observations[0]
  return <div className="page now-page">
    <section className="operator-hero">
      <div className="hero-radar" aria-hidden="true"><Radar size={32} /><span /></div>
      <div className="hero-copy"><span className="eyebrow">LINUX AUTHORITY · ONLINE</span><h1>Your operator is<br /><em>within bounds.</em></h1><p>Watching for useful work. Acting only inside the plans you approve.</p></div>
      <div className="hero-metrics"><div><strong>{open.length}</strong><span>needs you</span></div><div><strong>{data.missions.filter((m) => m.status === 'running').length}</strong><span>running</span></div><div><strong>{data.audit.entries}</strong><span>audited</span></div></div>
    </section>

    <section>
      <SectionHeading eyebrow="ATTENTION QUEUE" title="Worth your decision" action={<span className="live-label"><span className="status-dot" />LIVE</span>} />
      {open.length ? <div className="recommendation-list">{open.slice(0, 5).map((item) => <article className="recommendation" key={item.id}>
        <div className="recommendation-top"><span className={`signal-icon signal-${item.kind}`}><BellRing size={17} /></span><span className="eyebrow">{item.kind}</span><time>{formatTime(item.created_at)}</time></div>
        <h3>{item.title}</h3><p>{item.detail}</p>
        <div className="recommendation-actions"><button className="text-button quiet" onClick={() => onDismiss(item.id)} disabled={busy}><X size={16} />Dismiss</button><button className="text-button" onClick={() => onAccept(item.id)} disabled={busy}>{item.action.type === 'resume' ? 'Resume' : item.action.type === 'upload' ? 'Choose mission' : 'Review plan'}<ArrowRight size={16} /></button></div>
      </article>)}</div> : <EmptyState icon={<CheckCircle2 size={24} />} title="Nothing is competing for your attention" detail="New observations and unfinished approved work will appear here with a concrete next action." />}
    </section>

    {active && <section>
      <SectionHeading eyebrow="CURRENT MISSION" title="Execution contract" />
      <button className="mission-feature" onClick={() => onMission(active)}>
        <div className="mission-feature-head"><StatusBadge status={active.status} /><span className="mono">v{active.version} · {active.plan_sha256.slice(0, 10)}</span></div>
        <h3>{active.objective}</h3>
        <div className="step-rail">{active.steps.map((step, index) => <span key={step.id} className={index === 0 && active.status === 'running' ? 'current' : ''}>{String(index + 1).padStart(2, '0')} {step.kind}</span>)}</div>
        <div className="mission-feature-foot"><span>{active.steps.length} bounded steps</span><span>Open mission <ArrowRight size={15} /></span></div>
      </button>
    </section>}

    <section className="context-grid">
      <div className="context-panel"><SectionHeading eyebrow="DEVICE CONTEXT" title="Latest observation" />{latestObservation ? <div className="observation-summary"><Eye size={20} /><div><strong>{latestObservation.package_name || latestObservation.kind}</strong><p>{latestObservation.text || 'Event received without text'}</p><time>{formatTime(latestObservation.created_at)}</time></div></div> : <p className="muted">Pair the Android companion to begin permission-based observation.</p>}</div>
      <div className="context-panel"><SectionHeading eyebrow="SHARED OUTPUT" title="Recent artifacts" />{data.artifacts.length ? <div className="artifact-list">{data.artifacts.slice(0, 3).map((artifact) => <button key={artifact.id} onClick={() => onDownload(artifact.id, artifact.name)}><FileArchive size={18} /><span><strong>{artifact.name}</strong><small>{formatBytes(artifact.size)} · {artifact.sha256.slice(0, 10)}</small></span><Download size={17} /></button>)}</div> : <p className="muted">Approved package steps will place downloadable evidence here.</p>}</div>
    </section>

    <button className="primary-button full-width new-mission-main" onClick={onNew}><Activity size={18} />Define a new mission</button>
  </div>
}
