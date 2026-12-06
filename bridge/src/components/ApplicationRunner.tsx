import { useCallback, useEffect, useState } from 'react'
import { AppWindow, ChevronDown, ChevronUp, CircleStop, FileCode2, Play, RefreshCw, RotateCcw, ScanSearch, SquareTerminal } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, CopyButton, EmptyState, InlineError, StatusBadge, formatTime } from './Common'
import type { ApplicationRecord, BrowserResult, Job } from '@/types'

type InspectorTab = 'recipe' | 'logs' | 'address'

export default function ApplicationRunner() {
  const { api, credentials, selectedProject, refresh, flash } = useComputer()
  const [applications, setApplications] = useState<ApplicationRecord[]>([])
  const [selectedId, setSelectedId] = useState('')
  const [selected, setSelected] = useState<ApplicationRecord | null>(null)
  const [buildJob, setBuildJob] = useState<Job | null>(null)
  const [path, setPath] = useState('.')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [previewUrl, setPreviewUrl] = useState('')
  const [inspector, setInspector] = useState<InspectorTab>('recipe')
  const [inspectorOpen, setInspectorOpen] = useState(true)

  const load = useCallback(async (showErrors = false) => {
    if (!api || !selectedProject) return
    try {
      const items = await api.get<ApplicationRecord[]>(`/api/v1/applications?project_id=${selectedProject.id}`)
      setApplications(items)
      const id = selectedId || items[0]?.id || ''
      if (!selectedId && id) setSelectedId(id)
      const detail = id ? await api.get<ApplicationRecord>(`/api/v1/applications/${id}`) : null
      setSelected(detail)
      setBuildJob(detail?.build_job_id ? await api.get<Job>(`/api/v1/jobs/${detail.build_job_id}`) : null)
      if (showErrors) setError('')
    } catch (reason) {
      if (showErrors) setError(errorText(reason))
    }
  }, [api, selectedProject, selectedId])

  useEffect(() => {
    setSelectedId('')
    setSelected(null)
    setPreviewUrl('')
    setPath('.')
    void load(true)
    // Project changes reset the selected application before loading its own runtime records.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedProject?.id])

  useEffect(() => {
    void load(true)
    const timer = window.setInterval(() => void load(), selected?.status === 'preparing' || selected?.status === 'starting' ? 1200 : 4000)
    return () => window.clearInterval(timer)
  }, [load, selected?.status])

  const issuePreview = useCallback(async () => {
    if (!api || !selected || selected.status !== 'running') {
      setPreviewUrl('')
      return
    }
    try {
      const ticket = await api.post<{ url: string }>(`/api/v1/applications/${selected.id}/preview-ticket`)
      setPreviewUrl(`${credentials?.baseUrl || ''}${ticket.url}`)
    } catch (reason) {
      setPreviewUrl('')
      setError(errorText(reason))
    }
  }, [api, credentials, selected])

  useEffect(() => {
    void issuePreview()
    // A new run receives a fresh short-lived owner-issued preview ticket.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selected?.id, selected?.run_count, selected?.status])

  const detect = async () => {
    if (!api || !selectedProject) return
    setBusy('detect')
    setError('')
    try {
      const application = await api.post<ApplicationRecord>('/api/v1/applications/detect', { project_id: selectedProject.id, path })
      setSelectedId(application.id)
      setSelected(application)
      await refresh()
      flash(`Detected ${application.recipe.framework}; review the recipe before launch`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy('')
    }
  }

  const start = async () => {
    if (!api || !selected || !selectedProject?.plan) return
    setBusy('start')
    setError('')
    try {
      const result = await api.post<ApplicationRecord>(`/api/v1/applications/${selected.id}/start`, { expected_plan_version: selectedProject.plan.version })
      setSelected(result)
      await refresh()
      flash('Approved application preparation started; watch the real build and process state', 'info')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy('')
    }
  }

  const stop = async () => {
    if (!api || !selected) return
    setBusy('stop')
    setError('')
    try {
      const result = await api.post<ApplicationRecord>(`/api/v1/applications/${selected.id}/stop`)
      setSelected(result)
      setPreviewUrl('')
      await refresh()
      flash('Application stop recorded and its process group signalled', 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy('')
    }
  }

  const verify = async () => {
    if (!api || !selectedProject || !selected?.port) return
    setBusy('verify')
    setError('')
    try {
      const result = await api.post<BrowserResult>('/api/v1/browser/check', {
        project_id: selectedProject.id,
        url: `http://127.0.0.1:${selected.port}`,
        viewport_width: 390,
        viewport_height: 844,
        wait_ms: 1000,
        allow_private: true,
      })
      await refresh()
      flash(result.passed ? `Chromium verified HTTP ${result.http_status}; screenshot saved` : 'Chromium captured application errors; inspect the result in Execution', result.passed ? 'success' : 'error')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy('')
    }
  }

  const running = selected?.status === 'running'
  const active = selected?.status === 'preparing' || selected?.status === 'starting'
  const approved = selectedProject?.plan?.status === 'approved' || selectedProject?.plan?.status === 'implementing'

  return (
    <div className="application-runner">
      <section className="panel application-detect">
        <div className="section-heading"><div><span className="section-index">APPLICATION RUNNER</span><h2>From working copy to a running app.</h2></div><AppWindow size={19} /></div>
        <p>Detect static HTML or a Node frontend with a real build script. Dependency lifecycle and build commands run only inside the current owner-approved plan.</p>
        <div className="application-detect-form">
          <label className="field-label">Application root in working copy<input value={path} onChange={(event) => setPath(event.target.value)} placeholder=". or incoming/my-app" /></label>
          <BusyButton busy={busy === 'detect'} className="button primary" onClick={detect} disabled={!selectedProject || !path.trim()}><ScanSearch size={15} />Detect application</BusyButton>
        </div>
        <p className="security-note">Supported now: static HTML and npm frontends producing an index.html in dist, build, or an explicit --outDir. Next.js servers, arbitrary backend processes, and dev-server-only recipes are rejected clearly.</p>
      </section>
      <InlineError message={error} />
      {!applications.length ? <EmptyState title="No application detected in this project" detail="Integrate a ZIP through Source vault, then enter its working-copy path above. Detection does not execute the uploaded code." /> : (
        <div className="application-runtime-layout">
          <aside className="application-list" aria-label="Detected applications">
            <div className="list-caption">PROJECT APPLICATIONS<span>{applications.length}</span></div>
            {applications.map((application) => <button key={application.id} className={selected?.id === application.id ? 'active' : ''} onClick={() => { setSelectedId(application.id); setPreviewUrl('') }}><AppWindow size={15} /><div><strong>{application.name}</strong><small>{application.recipe.framework} · {application.root_path}</small></div><StatusBadge status={application.status} /></button>)}
          </aside>
          {selected && <section className="application-stage panel">
            <header className="application-stage-header">
              <div><span className="section-index">{selected.recipe.framework.toUpperCase()} / RUN {selected.run_count}</span><h2>{selected.name}</h2><code>{selected.root_path}</code></div>
              <StatusBadge status={selected.status} />
            </header>
            <div className="application-toolbar">
              {!running && !active ? <BusyButton busy={busy === 'start'} className="button primary compact" onClick={start} disabled={!approved}><Play size={14} />{selected.run_count ? 'Rebuild & restart' : 'Build & launch'}</BusyButton> : null}
              {running || active ? <BusyButton busy={busy === 'stop'} className="button danger compact" onClick={stop}><CircleStop size={14} />Stop</BusyButton> : null}
              {running ? <><button className="button ghost compact" onClick={() => void issuePreview()}><RefreshCw size={14} />Refresh preview</button><BusyButton busy={busy === 'verify'} className="button secondary compact" onClick={verify}><ScanSearch size={14} />Verify in Chromium</BusyButton></> : null}
            </div>
            {!approved && <div className="inline-message warning">Approve the current work plan before installation, building, or launch. Detection remains available.</div>}
            {selected.error && <InlineError message={selected.error} />}
            <div className="live-preview-surface">
              {running && previewUrl ? <iframe key={`${selected.id}-${selected.run_count}-${previewUrl}`} src={previewUrl} title={`Live preview of ${selected.name}`} sandbox="allow-scripts allow-forms allow-modals allow-downloads allow-pointer-lock" referrerPolicy="no-referrer" /> : <EmptyState title={active ? 'Preparing the real application' : running ? 'Issuing preview access' : 'No live process is running'} detail={active ? 'Dependency installation, build, readiness, and process state are recorded below.' : 'Review the recipe and launch inside the approved plan. The preview will be interactive, not a screenshot.'} />}
            </div>
            <div className="preview-boundary"><span>{running ? `Live process · PID ${selected.pid} · loopback port ${selected.port}` : `Status · ${selected.status}`}</span><small>Sandboxed opaque origin. The uploaded app cannot read the dashboard’s owner token. Apps requiring persistent origin storage or service workers may need a dedicated preview origin later.</small></div>
            <div className="runtime-inspector">
              <button className="inspector-toggle" onClick={() => setInspectorOpen((value) => !value)} aria-expanded={inspectorOpen}><SquareTerminal size={15} />Runtime inspector{inspectorOpen ? <ChevronDown size={14} /> : <ChevronUp size={14} />}</button>
              {inspectorOpen && <>
                <div className="inspector-tabs" role="tablist" aria-label="Application runtime inspector">
                  <button role="tab" aria-selected={inspector === 'recipe'} className={inspector === 'recipe' ? 'active' : ''} onClick={() => setInspector('recipe')}>Recipe</button>
                  <button role="tab" aria-selected={inspector === 'logs'} className={inspector === 'logs' ? 'active' : ''} onClick={() => setInspector('logs')}>Logs</button>
                  <button role="tab" aria-selected={inspector === 'address'} className={inspector === 'address' ? 'active' : ''} onClick={() => setInspector('address')}>Semantic address</button>
                </div>
                {inspector === 'recipe' && <div className="recipe-inspector">
                  <dl className="metadata-grid"><div><dt>INSTALL</dt><dd>{selected.recipe.install_command || 'Not required'}</dd></div><div><dt>BUILD</dt><dd>{selected.recipe.build_command || 'Not required'}</dd></div><div><dt>OUTPUT</dt><dd>{selected.recipe.output_path}</dd></div><div><dt>BUILD JOB</dt><dd>{selected.build_job_id || 'Static / no build job'}</dd></div></dl>
                  {selected.recipe.warnings.map((warning) => <p className="security-note" key={warning}>{warning}</p>)}
                </div>}
                {inspector === 'logs' && <div className="application-logs"><div className="list-caption">PROCESS LOG<span>{formatTime(selected.updated_at)}</span></div><pre>{selected.log || 'No process output yet.'}</pre>{buildJob && <><div className="list-caption">BUILD JOB {buildJob.id}<span>{buildJob.status}</span></div><pre>{buildJob.log || 'Waiting for build output.'}</pre></>}</div>}
                {inspector === 'address' && <div className="application-address"><div className="address-canonical"><code>{selected.semantic.address}</code><CopyButton value={selected.semantic.address} label="Copy address" /></div><p>{selected.semantic.note}</p><div className="address-section-grid">{selected.semantic.sections.map((section) => <div key={section.name}><span>{section.name}</span>{section.fields.map((field) => <code key={field.name}>{field.name}={String(field.value)}</code>)}</div>)}</div></div>}
              </>}
            </div>
            <footer className="application-stage-footer"><FileCode2 size={14} /><span>Edit in Working copy, then choose Rebuild & restart. Original uploaded sources remain in the vault.</span><RotateCcw size={14} /></footer>
          </section>}
        </div>
      )}
    </div>
  )
}
