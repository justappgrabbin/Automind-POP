import { useCallback, useEffect, useState } from 'react'
import { AlertTriangle, Braces, CheckCircle2, ChevronRight, Globe2, Play, RefreshCw, Square, TerminalSquare } from 'lucide-react'
import { ApiError } from '@/lib/computer-api'
import { useComputer, errorText } from '@/context/ComputerContext'
import { AuthenticatedImage, BusyButton, EmptyState, InlineError, PageHeader, ProjectPicker, StatusBadge, formatTime } from '@/components/Common'
import type { BrowserResult, Job } from '@/types'

type RunTab = 'shell' | 'browser' | 'automind'

export default function Runs() {
  const [tab, setTab] = useState<RunTab>('shell')
  const { selectedProject } = useComputer()
  return (
    <div className="page runs-page">
      <PageHeader eyebrow="EXECUTION / EVIDENCE" title="Run it. Inspect what actually happened." description="Commands become persistent Linux jobs. Browser checks capture navigation, errors, text, and screenshots. AutoMind Python uses the preserved upstream interpreter." actions={<ProjectPicker />} />
      {!selectedProject ? <EmptyState title="No project selected" detail="Create or select a project before starting execution." /> : <>
        <div className="segmented-tabs" role="tablist" aria-label="Execution modes">
          <button role="tab" aria-selected={tab === 'shell'} className={tab === 'shell' ? 'active' : ''} onClick={() => setTab('shell')}><TerminalSquare size={16} /><span>Shell jobs</span><small>Build · test · media</small></button>
          <button role="tab" aria-selected={tab === 'browser'} className={tab === 'browser' ? 'active' : ''} onClick={() => setTab('browser')}><Globe2 size={16} /><span>Browser check</span><small>Chromium evidence</small></button>
          <button role="tab" aria-selected={tab === 'automind'} className={tab === 'automind' ? 'active' : ''} onClick={() => setTab('automind')}><Braces size={16} /><span>AutoMind Python</span><small>Upstream interpreter</small></button>
        </div>
        {tab === 'shell' && <ShellJobs />}
        {tab === 'browser' && <BrowserCheck />}
        {tab === 'automind' && <AutoMindExecution />}
      </>}
    </div>
  )
}

function ShellJobs() {
  const { api, selectedProject, jobs, refresh, flash } = useComputer()
  const projectJobs = jobs.filter((job) => job.project_id === selectedProject?.id)
  const [command, setCommand] = useState('python3 --version && printf "\\nWorkspace: " && pwd && printf "\\nFiles:\\n" && find . -maxdepth 2 -type f | sort | head -30')
  const [kind, setKind] = useState<'shell' | 'build' | 'test' | 'media'>('shell')
  const [timeout, setTimeoutValue] = useState(120)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [riskCommand, setRiskCommand] = useState('')
  const [selectedId, setSelectedId] = useState('')
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)

  const loadJob = useCallback(async (id: string) => {
    if (!api || !id) return
    try {
      setSelectedJob(await api.get<Job>(`/api/v1/jobs/${id}`))
    } catch (reason) {
      setError(errorText(reason))
    }
  }, [api])

  useEffect(() => {
    if (!selectedId) return
    loadJob(selectedId).catch(() => undefined)
    const timer = window.setInterval(() => {
      if (selectedJob?.status && !['queued', 'running'].includes(selectedJob.status)) return
      loadJob(selectedId).catch(() => undefined)
    }, 1000)
    return () => window.clearInterval(timer)
  }, [selectedId, loadJob, selectedJob?.status])

  useEffect(() => {
    if (!selectedJob || !['succeeded', 'failed', 'stopped', 'timed_out'].includes(selectedJob.status)) return
    const timer = window.setTimeout(() => refresh().catch(() => undefined), 0)
    return () => window.clearTimeout(timer)
  }, [selectedJob, refresh])

  const run = async (approved = false) => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    try {
      const job = await api.post<Job>('/api/v1/jobs', { project_id: selectedProject.id, command, kind, timeout, approved })
      setSelectedId(job.id)
      setSelectedJob(job)
      setRiskCommand('')
      await refresh()
      flash(`Started real ${kind} job ${job.id}`, 'success')
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 409 && typeof reason.detail !== 'string' && reason.detail.code === 'explicit_approval_required') {
        setRiskCommand(command)
      } else {
        setError(errorText(reason))
      }
    } finally {
      setBusy(false)
    }
  }

  const stop = async () => {
    if (!api || !selectedId) return
    try {
      await api.post(`/api/v1/jobs/${selectedId}/stop`)
      await loadJob(selectedId)
      await refresh()
      flash(`Stop requested for job ${selectedId}`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    }
  }

  return (
    <div className="execution-layout">
      <section className="panel command-panel">
        <div className="section-heading"><div><span className="section-index">BASH</span><h2>New process</h2></div><TerminalSquare size={18} /></div>
        <label className="field-label">Command<textarea className="code-input" rows={7} value={command} onChange={(event) => setCommand(event.target.value)} spellCheck={false} /></label>
        <div className="form-grid two"><label className="field-label">Job type<select value={kind} onChange={(event) => setKind(event.target.value as typeof kind)}><option value="shell">Shell</option><option value="build">Build</option><option value="test">Test</option><option value="media">Media</option></select></label><label className="field-label">Timeout (seconds)<input type="number" min={1} max={3600} value={timeout} onChange={(event) => setTimeoutValue(Number(event.target.value))} /></label></div>
        <InlineError message={error} />
        {riskCommand && <div className="risk-review"><AlertTriangle size={20} /><div><strong>This command requires explicit owner review.</strong><p>It can affect external or system state. Nothing was executed.</p><code>{riskCommand}</code><div className="inline-actions"><button className="button ghost compact" onClick={() => setRiskCommand('')}>Cancel</button><button className="button danger compact" onClick={() => run(true)}>Approve this command once</button></div></div></div>}
        <BusyButton busy={busy} onClick={() => run(false)} disabled={!command.trim()}><Play size={16} />Run in working copy</BusyButton>
        <p className="security-note">Runs with a sanitized environment and a separate process group. Owner/model tokens are not passed into the child process. Development execution is host-level, not a production sandbox.</p>
      </section>
      <section className="panel jobs-panel">
        <div className="section-heading"><div><span className="section-index">PROCESS LOG</span><h2>Persistent jobs</h2></div><button className="icon-button" onClick={() => refresh().catch(() => undefined)} aria-label="Refresh jobs"><RefreshCw size={16} /></button></div>
        <div className="job-browser">
          <div className="job-list">{projectJobs.length ? projectJobs.map((job) => <button key={job.id} className={selectedId === job.id ? 'active' : ''} onClick={() => { setSelectedId(job.id); setSelectedJob(null) }}><div><strong>{job.command}</strong><small>{job.kind} · {formatTime(job.created_at)}</small></div><StatusBadge status={job.status} /><ChevronRight size={14} /></button>) : <p className="muted-copy padded">No jobs have run in this project.</p>}</div>
          <div className="job-log">
            {selectedJob ? <><div className="job-log-header"><div><span>{selectedJob.id}</span><StatusBadge status={selectedJob.status} /><small>exit {selectedJob.exit_code ?? '—'} · PID {selectedJob.pid || '—'}</small></div>{['queued', 'running'].includes(selectedJob.status) && <button className="button danger compact" onClick={stop}><Square size={13} />Stop</button>}</div><pre>{selectedJob.log || 'Waiting for process output…'}</pre>{selectedJob.log_truncated && <small>The display contains only the final 96 KB; the persistent log remains on the computer.</small>}</> : <div className="editor-placeholder"><TerminalSquare size={26} /><span>Select a job to inspect its complete terminal state.</span></div>}
          </div>
        </div>
      </section>
    </div>
  )
}

function BrowserCheck() {
  const { api, selectedProject, refresh, flash } = useComputer()
  const [url, setUrl] = useState('http://127.0.0.1:3000')
  const [width, setWidth] = useState(390)
  const [height, setHeight] = useState(844)
  const [allowPrivate, setAllowPrivate] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<BrowserResult | null>(null)

  const check = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    setResult(null)
    try {
      const checked = await api.post<BrowserResult>('/api/v1/browser/check', { project_id: selectedProject.id, url, viewport_width: width, viewport_height: height, wait_ms: 700, full_page: true, allow_private: allowPrivate })
      setResult(checked)
      await refresh()
      flash(`Browser check finished: HTTP ${checked.http_status ?? 'unknown'}; ${checked.page_errors.length} page errors`, checked.passed ? 'success' : 'error')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="browser-layout">
      <section className="panel browser-controls">
        <div className="section-heading"><div><span className="section-index">CHROMIUM</span><h2>Browser destination</h2></div><Globe2 size={18} /></div>
        <label className="field-label">HTTP(S) URL<input type="url" value={url} onChange={(event) => setUrl(event.target.value)} /></label>
        <div className="form-grid two"><label className="field-label">Viewport width<input type="number" min={320} max={1920} value={width} onChange={(event) => setWidth(Number(event.target.value))} /></label><label className="field-label">Viewport height<input type="number" min={480} max={1600} value={height} onChange={(event) => setHeight(Number(event.target.value))} /></label></div>
        <div className="viewport-presets"><span>PRESETS</span><button className="button ghost compact" onClick={() => { setWidth(390); setHeight(844) }}>Phone 390×844</button><button className="button ghost compact" onClick={() => { setWidth(1440); setHeight(1000) }}>Desktop 1440×1000</button></div>
        <label className="checkbox-label"><input type="checkbox" checked={allowPrivate} onChange={(event) => setAllowPrivate(event.target.checked)} /><span>Allow local/private destinations for this check</span></label>
        <p className="security-note">Private, loopback, link-local, and reserved addresses are rejected unless explicitly allowed. Leave this off for ordinary public sites.</p>
        <InlineError message={error} />
        <BusyButton busy={busy} onClick={check} disabled={!url.startsWith('http://') && !url.startsWith('https://')}><Play size={16} />{busy ? 'Running Chromium…' : 'Run browser check'}</BusyButton>
      </section>
      <section className="panel browser-result">
        <div className="section-heading"><div><span className="section-index">OBSERVED RESULT</span><h2>{result?.title || 'No check run yet'}</h2></div>{result && <StatusBadge status={result.passed ? 'succeeded' : 'failed'} label={result.passed ? 'Passed' : 'Needs inspection'} />}</div>
        {result ? <>
          <dl className="metadata-grid browser-metadata"><div><dt>HTTP</dt><dd>{result.http_status ?? 'No response'}</dd></div><div><dt>DURATION</dt><dd>{result.duration_ms} ms</dd></div><div><dt>PAGE ERRORS</dt><dd>{result.page_errors.length}</dd></div><div><dt>FAILED REQUESTS</dt><dd>{result.failed_requests.length}</dd></div></dl>
          <code className="result-url">{result.final_url}</code>
          <AuthenticatedImage path={result.screenshot.download_url} alt={`Browser screenshot of ${result.final_url}`} />
          <details className="evidence-details"><summary>Body text excerpt</summary><pre>{result.body_excerpt || 'No body text captured.'}</pre></details>
          <details className="evidence-details"><summary>Console messages ({result.console.length})</summary><pre>{result.console.map((item) => `${item.type}: ${item.text}`).join('\n') || 'No console messages captured.'}</pre></details>
          <details className="evidence-details"><summary>Page errors ({result.page_errors.length})</summary><pre>{result.page_errors.join('\n') || 'No uncaught page errors captured.'}</pre></details>
          <details className="evidence-details"><summary>Failed requests ({result.failed_requests.length})</summary><pre>{result.failed_requests.map((item) => `${item.url}\n${item.error}`).join('\n\n') || 'No failed requests captured.'}</pre></details>
        </> : <EmptyState title="Evidence will appear here" detail="A completed check returns the actual HTTP response, final URL, rendered body text, console, page errors, failed requests, and a protected screenshot artifact." />}
      </section>
    </div>
  )
}

function AutoMindExecution() {
  const { api, selectedProject, automind } = useComputer()
  const [code, setCode] = useState('from pathlib import Path\nprint("AutoMind interpreter is executing in:", Path.cwd())\nprint("Workspace files:", sorted(p.name for p in Path.cwd().iterdir()))')
  const [timeout, setTimeoutValue] = useState(60)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState<Record<string, unknown> | null>(null)
  const writable = selectedProject?.plan?.status === 'approved' || selectedProject?.plan?.status === 'implementing'

  const execute = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    try {
      const executed = await api.post<Record<string, unknown>>('/api/v1/automind/execute', { project_id: selectedProject.id, code, timeout, reset_session: true })
      setResult(executed)
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="automind-run-layout">
      <section className="panel">
        <div className="section-heading"><div><span className="section-index">PRESERVED UPSTREAM</span><h2>AutoMind interpreter</h2></div><StatusBadge status={automind?.core_import ? 'online' : 'failed'} label={automind?.core_import ? 'Core connected' : 'Import failed'} /></div>
        <p className="muted-copy">This executes Python through AutoMind’s own <code>Interpreter</code>. It is not a simulated terminal and does not invoke the ML benchmark verifier.</p>
        {!writable && <div className="permission-banner"><StatusBadge status={selectedProject?.plan?.status || 'unplanned'} /><span>Owner approval of the current plan is required before interpreter execution.</span></div>}
        <label className="field-label">Python code<textarea className="code-input" rows={12} value={code} onChange={(event) => setCode(event.target.value)} spellCheck={false} /></label>
        <label className="field-label small-field">Timeout (seconds)<input type="number" min={1} max={3600} value={timeout} onChange={(event) => setTimeoutValue(Number(event.target.value))} /></label>
        <InlineError message={error} />
        <BusyButton busy={busy} onClick={execute} disabled={!writable || !code.trim()}><Play size={16} />Execute through AutoMind</BusyButton>
      </section>
      <section className="panel">
        <div className="section-heading"><div><span className="section-index">RESULT</span><h2>Interpreter output</h2></div>{result && <StatusBadge status={result.succeeded ? 'succeeded' : 'failed'} />}</div>
        {result ? <pre className="json-result">{JSON.stringify(result, null, 2)}</pre> : <EmptyState title="No interpreter result" detail="The returned execution record will include captured output, exception state, and the upstream engine identifier." />}
        <div className="scope-note"><CheckCircle2 size={16} /><p>{automind?.scope || 'Application verification uses real job and browser evidence, not the ML submission verifier.'}</p></div>
      </section>
    </div>
  )
}
