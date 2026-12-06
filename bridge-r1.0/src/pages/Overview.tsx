import { ArrowRight, Bot, Braces, CheckCircle2, CircleDashed, Cpu, FlaskConical, Network, Plus, Radio, ShieldCheck } from 'lucide-react'
import { useComputer } from '@/context/ComputerContext'
import { EmptyState, PageHeader, StatusBadge, formatTime } from '@/components/Common'
import type { View } from '@/types'

export default function Overview({ onNavigate }: { onNavigate: (view: View) => void }) {
  const { projects, selectedProject, jobs, implementations, health, automind } = useComputer()
  const activeJobs = jobs.filter((job) => ['queued', 'running'].includes(job.status)).length
  const steps = selectedProject?.plan?.steps || []
  const verified = steps.filter((step) => step.status === 'verified').length
  const activity = [
    ...jobs.slice(0, 8).map((job) => ({ id: job.id, at: job.created_at, title: job.command, kind: job.kind, status: job.status, project: projects.find((item) => item.id === job.project_id)?.name || 'Project' })),
    ...implementations.slice(0, 5).map((run) => ({ id: run.id, at: run.created_at, title: run.summary || `Autonomous implementation / plan v${run.plan_version}`, kind: 'implementation', status: run.status, project: projects.find((item) => item.id === run.project_id)?.name || 'Project' })),
  ].sort((a, b) => b.at.localeCompare(a.at)).slice(0, 7)

  return (
    <div className="page overview-page">
      <PageHeader
        eyebrow="MISSION CONTROL / LIVE STATE"
        title="The whole system, at a glance."
        description="Projects, approved work, execution evidence, and integration boundaries share one persistent state."
        actions={<button className="button primary" onClick={() => onNavigate('projects')}><Plus size={16} />New project</button>}
      />

      <section className="metric-strip" aria-label="Computer totals">
        <div><span>PROJECTS</span><strong>{String(projects.length).padStart(2, '0')}</strong><small>persistent workspaces</small></div>
        <div><span>ACTIVE RUNS</span><strong>{String(activeJobs).padStart(2, '0')}</strong><small>real Linux processes</small></div>
        <div><span>PLAN VERSION</span><strong>{selectedProject?.plan ? `v${selectedProject.plan.version}` : '—'}</strong><small>{selectedProject?.plan_status || 'unplanned'}</small></div>
        <div><span>VERIFIED STEPS</span><strong>{verified}/{steps.length || 0}</strong><small>{selectedProject?.name || 'no active project'}</small></div>
      </section>

      <div className="overview-grid">
        <section className="panel mission-panel">
          <div className="section-heading"><div><span className="section-index">01</span><h2>Current work order</h2></div>{selectedProject?.plan && <StatusBadge status={selectedProject.plan.status} />}</div>
          {selectedProject ? (
            <>
              <div className="mission-project"><span>ACTIVE PROJECT</span><h3>{selectedProject.name}</h3><p>{selectedProject.goal || 'No project goal recorded yet.'}</p></div>
              {selectedProject.plan ? (
                <div className="outcome-block"><span>INTENDED OUTCOME</span><p>{selectedProject.plan.outcome}</p><div className="plan-meter"><div style={{ width: `${steps.length ? verified / steps.length * 100 : 0}%` }} /></div><small>{verified} of {steps.length} steps verified · plan v{selectedProject.plan.version}</small></div>
              ) : (
                <EmptyState title="No plan has been written" detail="Define the outcome, ordered steps, and proof expected before autonomous implementation." />
              )}
              <div className="inline-actions">
                <button className="button secondary" onClick={() => onNavigate('plan')}><ListChecksIcon />{selectedProject.plan ? 'Review plan' : 'Create plan'}<ArrowRight size={15} /></button>
                <button className="button ghost" onClick={() => onNavigate('editor')}>Open working copy<ArrowRight size={15} /></button>
              </div>
            </>
          ) : <EmptyState title="Create the first persistent project" detail="The computer will create a real workspace, artifact store, and revision history." action={<button className="button primary" onClick={() => onNavigate('projects')}>Create project</button>} />}
        </section>

        <section className="panel topology-panel">
          <div className="section-heading"><div><span className="section-index">02</span><h2>System relationship map</h2></div><Network size={18} /></div>
          <div className="topology">
            <div className="topology-row owner-node"><Radio size={17} /><div><strong>Adaya / owner</strong><span>Approves outcomes and scope</span></div><StatusBadge status="online" label="Authority" /></div>
            <div className="topology-connector"><span>orders + approval</span></div>
            <div className="topology-row core-node"><Cpu size={19} /><div><strong>Personal Linux computer</strong><span>Files · shell · browser · artifacts · MCP</span></div><StatusBadge status={health?.status || 'offline'} /></div>
            <div className="topology-branches">
              <div><Bot size={16} /><strong>External agents</strong><span>Kimi · ChatGPT · Claude · Grok</span><small>Local / remote MCP interface</small></div>
              <div><Braces size={16} /><strong>AutoMind core</strong><span>{automind?.connected_classes.join(' · ') || 'Core imports unavailable'}</span><small>{automind?.core_import ? 'Executable source connected' : 'Requires runtime repair'}</small></div>
              <div><Network size={16} /><strong>Resonance Network</strong><span>Existing user system</span><small>Not integrated · source required</small></div>
              <div><FlaskConical size={16} /><strong>Science lab</strong><span>Existing user system</span><small>Not integrated · source required</small></div>
            </div>
          </div>
        </section>
      </div>

      <div className="overview-grid lower">
        <section className="panel activity-panel">
          <div className="section-heading"><div><span className="section-index">03</span><h2>Recent execution</h2></div><button className="text-button" onClick={() => onNavigate('runs')}>All runs<ArrowRight size={14} /></button></div>
          {activity.length ? <div className="activity-list">{activity.map((item) => <button key={`${item.kind}-${item.id}`} onClick={() => onNavigate(item.kind === 'implementation' ? 'plan' : 'runs')}><span className="activity-kind">{item.kind}</span><div><strong>{item.title}</strong><small>{item.project} · {formatTime(item.at)}</small></div><StatusBadge status={item.status} /></button>)}</div> : <EmptyState title="No execution history yet" detail="Shell commands, tests, builds, and model implementation runs will appear here with their real status." />}
        </section>
        <section className="panel contract-panel">
          <div className="section-heading"><div><span className="section-index">04</span><h2>Operating contract</h2></div><ShieldCheck size={18} /></div>
          <ol className="contract-list">
            <li><CircleDashed size={17} /><div><strong>Plan before implementation</strong><span>Outcome, ordered steps, and verification are explicit.</span></div></li>
            <li><CheckCircle2 size={17} /><div><strong>Owner approves one version</strong><span>Editing the plan invalidates the previous approval.</span></div></li>
            <li><Cpu size={17} /><div><strong>Adapt inside the boundary</strong><span>After approval, implementation may repair and iterate autonomously.</span></div></li>
            <li><ShieldCheck size={17} /><div><strong>Evidence closes the work</strong><span>Successful jobs and verified steps are required, not textual reassurance.</span></div></li>
          </ol>
        </section>
      </div>
    </div>
  )
}

function ListChecksIcon() {
  return <span aria-hidden="true" className="tiny-glyph">≡</span>
}
