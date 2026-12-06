import { useState, type FormEvent } from 'react'
import { ArrowRight, FolderPlus, GitBranch, Pencil, Plus, Save, X } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, CopyButton, EmptyState, InlineError, PageHeader, StatusBadge, formatTime } from '@/components/Common'
import type { Project, View } from '@/types'

function getEndeavorDraft(): { name: string; goal: string } | null {
  try {
    const value = JSON.parse(sessionStorage.getItem('automind-computer-draft-v1') || 'null')
    return typeof value?.name === 'string' && typeof value?.goal === 'string'
      ? { name: value.name.slice(0, 100), goal: value.goal.slice(0, 4000) }
      : null
  } catch { return null }
}

export default function Projects({ onNavigate }: { onNavigate: (view: View) => void }) {
  const { api, projects, selectedProject, selectProject, refresh, flash } = useComputer()
  const [draft] = useState(getEndeavorDraft)
  const [creating, setCreating] = useState(Boolean(draft))
  const [name, setName] = useState(draft?.name ?? '')
  const [goal, setGoal] = useState(draft?.goal ?? '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const create = async (event: FormEvent) => {
    event.preventDefault()
    if (!api) return
    setBusy(true)
    setError('')
    try {
      const project = await api.post<Project>('/api/v1/projects', { name, goal })
      await refresh()
      await selectProject(project.id)
      sessionStorage.removeItem('automind-computer-draft-v1')
      setName('')
      setGoal('')
      setCreating(false)
      flash(`Created persistent workspace “${project.name}”`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page">
      <PageHeader eyebrow="PERSISTENT WORKSPACES" title="Projects are real directories." description="Each project owns a working copy, plan history, source integrations, job records, and downloadable artifacts." actions={<button className="button primary" onClick={() => { if (creating) sessionStorage.removeItem('automind-computer-draft-v1'); setCreating((value) => !value) }}>{creating ? <X size={16} /> : <Plus size={16} />}{creating ? 'Close' : 'New project'}</button>} />
      {(creating || !projects.length) && (
        <form className="panel create-project-form" onSubmit={create}>
          <div className="section-heading"><div><span className="section-index">NEW</span><h2>Start a bounded project</h2></div><FolderPlus size={19} /></div>
          <div className="form-grid two">
            <label className="field-label">Project name<input required maxLength={100} value={name} onChange={(event) => setName(event.target.value)} placeholder="Resonance Network integration" /></label>
            <label className="field-label wide-field">Intended project goal<textarea required rows={3} value={goal} onChange={(event) => setGoal(event.target.value)} placeholder="What should exist when this project is finished?" /></label>
          </div>
          <InlineError message={error} />
          <div className="form-footer"><span>Creating a project does not approve implementation. A separate work plan is still required.</span><BusyButton busy={busy} type="submit" disabled={!name.trim() || !goal.trim()}><Plus size={16} />Create workspace</BusyButton></div>
        </form>
      )}

      {projects.length > 0 && <div className="projects-layout">
        <section className="project-list" aria-label="Project list">
          <div className="list-caption">{projects.length} PERSISTENT {projects.length === 1 ? 'PROJECT' : 'PROJECTS'}</div>
          {projects.map((project, index) => (
            <button key={project.id} className={`project-list-item ${selectedProject?.id === project.id ? 'active' : ''}`} onClick={() => selectProject(project.id).catch((reason) => flash(errorText(reason), 'error'))}>
              <span className="project-number">{String(index + 1).padStart(2, '0')}</span>
              <div><strong>{project.name}</strong><p>{project.goal}</p><small>Updated {formatTime(project.updated_at)}</small></div>
              <StatusBadge status={project.plan_status || 'unplanned'} />
            </button>
          ))}
        </section>
        {selectedProject && <ProjectDetail key={selectedProject.id} project={selectedProject} onNavigate={onNavigate} />}
      </div>}
      {!projects.length && !creating && <EmptyState title="No persistent projects" detail="Use the form above to create the first working directory." />}
    </div>
  )
}

function ProjectDetail({ project, onNavigate }: { project: Project; onNavigate: (view: View) => void }) {
  const { api, refresh, flash } = useComputer()
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState(project.name)
  const [goal, setGoal] = useState(project.goal)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const save = async () => {
    if (!api) return
    setBusy(true)
    setError('')
    try {
      await api.patch(`/api/v1/projects/${project.id}`, { name, goal })
      await refresh()
      setEditing(false)
      flash('Project identity updated; the plan was not changed', 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="panel project-detail">
      <div className="section-heading"><div><span className="section-index">ACTIVE</span><h2>{project.name}</h2></div><button className="button ghost compact" onClick={() => setEditing((value) => !value)}>{editing ? <X size={14} /> : <Pencil size={14} />}{editing ? 'Cancel' : 'Edit'}</button></div>
      {editing ? <div className="stack-form"><label className="field-label">Name<input value={name} onChange={(event) => setName(event.target.value)} /></label><label className="field-label">Goal<textarea rows={5} value={goal} onChange={(event) => setGoal(event.target.value)} /></label><InlineError message={error} /><BusyButton busy={busy} onClick={save} disabled={!name.trim()}><Save size={15} />Save project identity</BusyButton></div> : <>
        <p className="project-goal">{project.goal}</p>
        <dl className="metadata-grid"><div><dt>PROJECT ID</dt><dd>{project.id}<CopyButton value={project.id} label="" /></dd></div><div><dt>CREATED</dt><dd>{formatTime(project.created_at)}</dd></div><div><dt>PLAN</dt><dd>{project.plan ? `Version ${project.plan.version}` : 'Not written'}</dd></div><div><dt>WORKING POLICY</dt><dd>Copies only</dd></div></dl>
      </>}
      <div className="detail-subsection">
        <h3>Source integrations</h3>
        {project.source_integrations?.length ? <div className="integration-list">{project.source_integrations.map((item, index) => <div key={`${item.source_id}-${index}`}><GitBranch size={16} /><div><strong>{item.source_name}</strong><span>{item.target_path}</span><small>{item.original_sha256_verified ? 'Original hashes verified before copy' : 'Warning: original hash verification failed'}</small></div></div>)}</div> : <p className="muted-copy">No imported sources have been copied into this workspace.</p>}
      </div>
      <div className="project-open-grid">
        <button onClick={() => onNavigate('plan')}><span>01</span><strong>Work plan</strong><small>Define and approve execution</small><ArrowRight size={15} /></button>
        <button onClick={() => onNavigate('editor')}><span>02</span><strong>Editor Mode</strong><small>Import, inspect, and edit files</small><ArrowRight size={15} /></button>
        <button onClick={() => onNavigate('runs')}><span>03</span><strong>Execution</strong><small>Run commands and browser checks</small><ArrowRight size={15} /></button>
        <button onClick={() => onNavigate('artifacts')}><span>04</span><strong>Artifacts</strong><small>Package and download real output</small><ArrowRight size={15} /></button>
      </div>
    </section>
  )
}
