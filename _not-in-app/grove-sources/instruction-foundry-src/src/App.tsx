import { useEffect, useMemo, useRef, useState } from 'react'
import * as Dialog from '@radix-ui/react-dialog'
import JSZip from 'jszip'
import {
  Braces,
  Check,
  CheckCircle2,
  ChevronRight,
  Clipboard,
  Code2,
  Download,
  ExternalLink,
  FileCode2,
  FileText,
  FolderOpen,
  Hammer,
  Laptop,
  Library,
  LoaderCircle,
  Monitor,
  Plus,
  RefreshCw,
  RotateCcw,
  Smartphone,
  Sparkles,
  TerminalSquare,
  Trash2,
  X,
} from 'lucide-react'
import { BLUEPRINTS, buildSpec, compileProject, interpretBrief, runChecks } from './lib/compiler'
import type { AppKind, BuildProject } from './lib/compiler'
import './App.css'

type MobileSection = 'brief' | 'plan' | 'studio'
type StudioTab = 'preview' | 'source' | 'checks'
type Device = 'mobile' | 'desktop'

const STORAGE_KEY = 'instruction-foundry-projects-v1'
const BUILD_STAGES = ['Read instruction brief', 'Resolve blueprint contract', 'Generate standalone source', 'Run structural checks']

function readProjects(): BuildProject[] {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    return Array.isArray(stored) ? stored.filter((item) => item && typeof item.code === 'string' && typeof item.brief === 'string') : []
  } catch {
    return []
  }
}

function saveBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.setTimeout(() => URL.revokeObjectURL(url), 1500)
}

function slugify(value: string) {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'foundry-build'
}

async function copyText(text: string) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text)
    return
  }
  const textarea = document.createElement('textarea')
  textarea.value = text
  textarea.style.position = 'fixed'
  textarea.style.opacity = '0'
  document.body.appendChild(textarea)
  textarea.select()
  document.execCommand('copy')
  textarea.remove()
}

function StatusMark({ status }: { status: 'matched' | 'assumed' | 'review' }) {
  if (status === 'matched') return <Check size={15} aria-hidden="true" />
  if (status === 'assumed') return <Sparkles size={14} aria-hidden="true" />
  return <span aria-hidden="true">!</span>
}

export default function App() {
  const [brief, setBrief] = useState(BLUEPRINTS.tasks.example)
  const [projects, setProjects] = useState<BuildProject[]>(readProjects)
  const [project, setProject] = useState<BuildProject | undefined>()
  const [mobileSection, setMobileSection] = useState<MobileSection>('brief')
  const [studioTab, setStudioTab] = useState<StudioTab>('preview')
  const [device, setDevice] = useState<Device>('mobile')
  const [isBuilding, setIsBuilding] = useState(false)
  const [buildStep, setBuildStep] = useState(-1)
  const [previewKey, setPreviewKey] = useState(0)
  const [libraryOpen, setLibraryOpen] = useState(false)
  const [refinement, setRefinement] = useState('')
  const [toast, setToast] = useState('')
  const [selectedKind, setSelectedKind] = useState<AppKind>('tasks')
  const buildTimer = useRef<number[]>([])

  const interpretation = useMemo(() => interpretBrief(brief), [brief])
  const visibleRequirements = project && mobileSection === 'studio' ? project.requirements : interpretation.requirements
  const passedChecks = project?.checks.filter((check) => check.passed).length || 0

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(projects))
  }, [projects])

  useEffect(() => {
    if (!toast) return
    const timeout = window.setTimeout(() => setToast(''), 3200)
    return () => window.clearTimeout(timeout)
  }, [toast])

  useEffect(() => () => buildTimer.current.forEach((timer) => window.clearTimeout(timer)), [])

  function persistProject(next: BuildProject) {
    setProject(next)
    setProjects((current) => {
      const exists = current.some((item) => item.id === next.id)
      return exists ? current.map((item) => item.id === next.id ? next : item) : [next, ...current]
    })
  }

  async function runBuild(sourceBrief = brief, previous = project) {
    const cleaned = sourceBrief.trim()
    if (cleaned.length < 12) {
      setToast('Add a little more detail before compiling.')
      setMobileSection('brief')
      return
    }
    buildTimer.current.forEach((timer) => window.clearTimeout(timer))
    setIsBuilding(true)
    setBuildStep(0)
    setMobileSection('plan')
    const delays = [180, 420, 700]
    delays.forEach((delay, index) => {
      buildTimer.current.push(window.setTimeout(() => setBuildStep(index + 1), delay))
    })
    await new Promise((resolve) => window.setTimeout(resolve, 920))
    try {
      const next = compileProject(cleaned, previous)
      persistProject(next)
      setBrief(cleaned)
      setBuildStep(4)
      setStudioTab('preview')
      setPreviewKey((value) => value + 1)
      setMobileSection('studio')
      setToast(`${next.title} compiled · revision ${next.revision}`)
    } catch (error) {
      setToast(error instanceof Error ? error.message : 'The build could not be compiled.')
    } finally {
      setIsBuilding(false)
    }
  }

  function chooseExample(kind: AppKind) {
    setSelectedKind(kind)
    setBrief(BLUEPRINTS[kind].example)
    setProject(undefined)
    setBuildStep(-1)
    setMobileSection('brief')
  }

  function newBuild() {
    setBrief('')
    setProject(undefined)
    setBuildStep(-1)
    setRefinement('')
    setMobileSection('brief')
    setToast('New instruction sheet ready.')
  }

  function loadProject(next: BuildProject) {
    setProject(next)
    setBrief(next.brief)
    setSelectedKind(next.kind)
    setPreviewKey((value) => value + 1)
    setStudioTab('preview')
    setLibraryOpen(false)
    setMobileSection('studio')
    setToast(`${next.title} loaded.`)
  }

  function deleteProject(id: string) {
    setProjects((current) => current.filter((item) => item.id !== id))
    if (project?.id === id) setProject(undefined)
    setToast('Saved build removed from this browser.')
  }

  function downloadHtml() {
    if (!project) return
    saveBlob(new Blob([project.code], { type: 'text/html;charset=utf-8' }), `${slugify(project.title)}.html`)
    setToast('Standalone HTML downloaded.')
  }

  async function downloadZip() {
    if (!project) return
    const zip = new JSZip()
    zip.file('index.html', project.code)
    zip.file('build-spec.json', buildSpec(project))
    zip.file('README.md', `# ${project.title}\n\nGenerated by Instruction Foundry, revision ${project.revision}.\n\n## Run\nOpen index.html in a modern browser. No installation or network connection is needed.\n\n## Data\nThe app stores its state in this browser's localStorage. Use Export JSON inside the app for a portable data copy.\n\n## Source brief\n${project.brief}\n\n## Scope\nThis is a deterministic ${BLUEPRINTS[project.kind].name.toLowerCase()} blueprint. Review build-spec.json for interpreted requirements and boundaries.\n`)
    const blob = await zip.generateAsync({ type: 'blob' })
    saveBlob(blob, `${slugify(project.title)}-r${project.revision}.zip`)
    setToast('Project ZIP downloaded.')
  }

  function openPreview() {
    if (!project) return
    const url = URL.createObjectURL(new Blob([project.code], { type: 'text/html' }))
    const opened = window.open(url, '_blank', 'noopener,noreferrer')
    if (!opened) setToast('The browser blocked the new tab. Allow pop-ups and retry.')
    window.setTimeout(() => URL.revokeObjectURL(url), 60000)
  }

  function refreshChecks() {
    if (!project) return
    const next = { ...project, checks: runChecks(project.code, project.kind), updatedAt: Date.now() }
    persistProject(next)
    setPreviewKey((value) => value + 1)
    setToast(`${next.checks.filter((check) => check.passed).length} of ${next.checks.length} structural checks passed.`)
  }

  function applyRefinement() {
    if (!project || !refinement.trim()) return
    const nextBrief = `${project.brief}\nRefinement: ${refinement.trim()}`
    setRefinement('')
    void runBuild(nextBrief, project)
  }

  return (
    <div className="foundry-shell">
      <header className="topbar">
        <button className="wordmark" onClick={() => setMobileSection('brief')} aria-label="Instruction Foundry home">
          <span className="wordmark-symbol"><Braces size={19} /></span>
          <span>INSTRUCTION <b>FOUNDRY</b></span>
        </button>
        <div className="topbar-status"><span className="live-dot" />LOCAL BLUEPRINT COMPILER</div>
        <div className="topbar-actions">
          <button className="quiet-button" onClick={() => setLibraryOpen(true)}><Library size={17} /><span>Library</span><span className="count-badge">{projects.length}</span></button>
          <button className="quiet-button" onClick={newBuild}><Plus size={18} /><span>New</span></button>
        </div>
      </header>

      <main className="workspace">
        <div className="left-stack">
          <section className={`brief-pane mobile-pane ${mobileSection === 'brief' ? 'is-active' : ''}`} aria-labelledby="brief-title">
            <div className="section-index"><span>01 / INSTRUCTION SHEET</span><span>{brief.length} CHARS</span></div>
            <h1 id="brief-title">What should I build?</h1>
            <p className="lede">Write the outcome in plain language. Foundry resolves it into an inspectable contract and a working browser app.</p>
            <div className="blueprint-picker" aria-label="Load an example brief">
              {(Object.keys(BLUEPRINTS) as AppKind[]).map((kind) => (
                <button key={kind} className={selectedKind === kind ? 'selected' : ''} onClick={() => chooseExample(kind)} aria-pressed={selectedKind === kind}>{BLUEPRINTS[kind].short}</button>
              ))}
            </div>
            <label className="sr-only" htmlFor="instruction-brief">Application instructions</label>
            <div className="editor-wrap">
              <div className="editor-top"><TerminalSquare size={15} /><span>brief.txt</span><span>PLAIN LANGUAGE</span></div>
              <textarea id="instruction-brief" value={brief} onChange={(event) => { setBrief(event.target.value); setSelectedKind(interpretBrief(event.target.value).kind) }} placeholder="Build a mobile task manager called…" spellCheck="true" />
              <div className="editor-bottom"><span>Deterministic parsing</span><span>No prompt sent anywhere</span></div>
            </div>
            <button className="compile-button" onClick={() => void runBuild()} disabled={isBuilding}>
              {isBuilding ? <LoaderCircle className="spin" size={19} /> : <Hammer size={19} />}
              {isBuilding ? 'Compiling…' : project ? 'Recompile build' : 'Compile build'}
              {!isBuilding && <ChevronRight size={19} />}
            </button>
            <p className="scope-note"><span>SUPPORTED</span> Six standalone web-app blueprints. External accounts, payments, cloud sync, and AI APIs are flagged for backend work.</p>
          </section>

          <section className={`plan-pane mobile-pane ${mobileSection === 'plan' ? 'is-active' : ''}`} aria-labelledby="plan-title">
            <div className="section-index"><span>02 / BUILD CONTRACT</span><span>{visibleRequirements.filter((item) => item.status === 'matched').length} MATCHED</span></div>
            <div className="plan-heading"><div><h2 id="plan-title">Interpreted contract</h2><p>{interpretation.title} · {BLUEPRINTS[interpretation.kind].name}</p></div><FileText size={23} /></div>
            <ol className="pipeline" aria-label="Build pipeline">
              {BUILD_STAGES.map((stage, index) => {
                const complete = buildStep > index || (!!project && buildStep === -1)
                const active = isBuilding && buildStep === index
                return <li key={stage} className={complete ? 'complete' : active ? 'active' : ''}><span>{complete ? <Check size={13} /> : index + 1}</span><p>{stage}</p>{active && <LoaderCircle className="spin" size={14} />}</li>
              })}
            </ol>
            <div className="requirements">
              {visibleRequirements.map((requirement) => (
                <details key={requirement.id} className={`requirement ${requirement.status}`}>
                  <summary><span className="requirement-mark"><StatusMark status={requirement.status} /></span><span>{requirement.label}</span><span className="requirement-status">{requirement.status}</span></summary>
                  <div className="requirement-detail"><p>{requirement.detail}</p><blockquote>{requirement.source}</blockquote></div>
                </details>
              ))}
            </div>
            <div className="contract-key"><span><i className="matched" />Matched to your words</span><span><i className="assumed" />Baseline assumption</span><span><i className="review" />Needs implementation review</span></div>
          </section>
        </div>

        <section className={`studio-pane mobile-pane ${mobileSection === 'studio' ? 'is-active' : ''}`} aria-labelledby="studio-title">
          <div className="studio-head">
            <div><div className="section-index"><span>03 / OUTPUT STUDIO</span></div><h2 id="studio-title">{project?.title || 'Build output'}</h2></div>
            <span className={`build-status ${project ? 'ready' : ''}`}><span />{isBuilding ? 'COMPILING' : project ? `R${project.revision} READY` : 'WAITING'}</span>
          </div>
          <div className="studio-toolbar">
            <div className="studio-tabs" role="tablist" aria-label="Output view">
              <button role="tab" aria-selected={studioTab === 'preview'} className={studioTab === 'preview' ? 'active' : ''} onClick={() => setStudioTab('preview')}><Laptop size={16} />Preview</button>
              <button role="tab" aria-selected={studioTab === 'source'} className={studioTab === 'source' ? 'active' : ''} onClick={() => setStudioTab('source')}><Code2 size={16} />Source</button>
              <button role="tab" aria-selected={studioTab === 'checks'} className={studioTab === 'checks' ? 'active' : ''} onClick={() => setStudioTab('checks')}><CheckCircle2 size={16} />Checks{project && <span>{passedChecks}/{project.checks.length}</span>}</button>
            </div>
            <div className="viewport-actions">
              <div className="device-switch" aria-label="Preview width"><button className={device === 'mobile' ? 'active' : ''} onClick={() => setDevice('mobile')} aria-label="Phone preview" aria-pressed={device === 'mobile'}><Smartphone size={16} /></button><button className={device === 'desktop' ? 'active' : ''} onClick={() => setDevice('desktop')} aria-label="Desktop preview" aria-pressed={device === 'desktop'}><Monitor size={16} /></button></div>
              <button className="icon-button" onClick={() => setPreviewKey((value) => value + 1)} disabled={!project} aria-label="Refresh preview" title="Refresh preview"><RefreshCw size={16} /></button>
              <button className="icon-button" onClick={openPreview} disabled={!project} aria-label="Open generated app in new tab" title="Open in new tab"><ExternalLink size={16} /></button>
            </div>
          </div>

          <div className="studio-body">
            {!project ? (
              <div className="empty-output">
                <div className="empty-grid" aria-hidden="true"><div className="ghost-window"><span /><span /><span /><i /><i /><i /></div><div className="compile-path"><b>brief</b><ChevronRight /><b>contract</b><ChevronRight /><b>app</b></div></div>
                <p className="terminal-line">$ awaiting instruction sheet<span className="cursor" /></p>
                <h3>Your working build lands here.</h3>
                <p>Compile the current brief to generate a real standalone app, inspect its source, and test it in this preview.</p>
                <button className="secondary-button" onClick={() => void runBuild()} disabled={isBuilding}><Hammer size={17} />Compile current brief</button>
              </div>
            ) : studioTab === 'preview' ? (
              <div className={`preview-stage ${device}`}>
                <div className="device-meta"><span>{device === 'mobile' ? 'PHONE / 390 PX' : 'DESKTOP / FLUID'}</span><span>LIVE SRCDOC</span></div>
                <div className="device-frame">
                  <iframe key={`${project.id}-${project.revision}-${previewKey}`} title={`${project.title} generated app preview`} srcDoc={project.code} sandbox="allow-scripts allow-same-origin allow-forms allow-modals allow-downloads" />
                </div>
              </div>
            ) : studioTab === 'source' ? (
              <div className="source-view">
                <div className="source-head"><div><FileCode2 size={17} /><span>index.html</span><span>{(new Blob([project.code]).size / 1024).toFixed(1)} KB</span></div><div><button onClick={() => void copyText(project.code).then(() => setToast('Source copied to clipboard.'))}><Clipboard size={15} />Copy</button><button onClick={downloadHtml}><Download size={15} />HTML</button></div></div>
                <pre tabIndex={0}><code>{project.code}</code></pre>
              </div>
            ) : (
              <div className="checks-view">
                <div className="checks-summary"><div className="score-ring" style={{ '--score': `${(passedChecks / project.checks.length) * 100}%` } as React.CSSProperties}><span>{passedChecks}/{project.checks.length}</span></div><div><h3>Structural verification</h3><p>These checks inspect the exact generated HTML. Interactive behavior remains available in Preview.</p></div></div>
                <div className="check-list">{project.checks.map((check) => <div className="check-row" key={check.id}><span className={check.passed ? 'pass' : 'fail'}>{check.passed ? <Check size={15} /> : <X size={15} />}</span><div><strong>{check.label}</strong><p>{check.detail}</p></div><span>{check.passed ? 'PASS' : 'FAIL'}</span></div>)}</div>
                <button className="secondary-button" onClick={refreshChecks}><RotateCcw size={16} />Run checks again</button>
              </div>
            )}
          </div>

          <div className="build-footer">
            <div className="refine-box">
              <label htmlFor="refinement">Refine the current build</label>
              <div><input id="refinement" value={refinement} onChange={(event) => setRefinement(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter') applyRefinement() }} disabled={!project || isBuilding} placeholder={project ? 'e.g. make it a habit tracker called Ritual' : 'Compile a build first'} /><button onClick={applyRefinement} disabled={!project || !refinement.trim() || isBuilding}>Apply</button></div>
            </div>
            <div className="export-actions"><button onClick={downloadHtml} disabled={!project}><FileCode2 size={16} />HTML</button><button onClick={() => void downloadZip()} disabled={!project}><FolderOpen size={16} />Project ZIP</button></div>
          </div>
        </section>
      </main>

      <footer className="page-footer"><span>Instruction Foundry / r1.0</span><span>Projects persist in this browser only. Clearing site data removes them.</span></footer>

      <nav className="mobile-nav" aria-label="Builder sections">
        <button className={mobileSection === 'brief' ? 'active' : ''} onClick={() => setMobileSection('brief')}><FileText size={19} /><span>Brief</span></button>
        <button className={mobileSection === 'plan' ? 'active' : ''} onClick={() => setMobileSection('plan')}><Braces size={19} /><span>Contract</span></button>
        <button className={mobileSection === 'studio' ? 'active' : ''} onClick={() => setMobileSection('studio')} disabled={!project && !isBuilding}><Laptop size={19} /><span>Output</span></button>
      </nav>

      <Dialog.Root open={libraryOpen} onOpenChange={setLibraryOpen}>
        <Dialog.Portal>
          <Dialog.Overlay className="dialog-overlay" />
          <Dialog.Content className="library-dialog">
            <div className="dialog-head"><div><Dialog.Title>Saved builds</Dialog.Title><Dialog.Description>Stored only in this browser. Load any revision to keep refining it.</Dialog.Description></div><Dialog.Close className="icon-button" aria-label="Close library"><X size={18} /></Dialog.Close></div>
            <div className="library-list">
              {projects.length === 0 ? <div className="library-empty"><Library size={30} /><h3>No saved builds yet</h3><p>Your first compiled project will appear here automatically.</p></div> : projects.map((item) => (
                <article className="library-item" key={item.id}>
                  <button className="load-project" onClick={() => loadProject(item)}><span className="library-icon"><FileCode2 size={19} /></span><span><strong>{item.title}</strong><small>{BLUEPRINTS[item.kind]?.name || item.kind} · Revision {item.revision} · {new Date(item.updatedAt).toLocaleDateString()}</small></span><ChevronRight size={18} /></button>
                  <button className="delete-project" onClick={() => deleteProject(item.id)} aria-label={`Delete ${item.title}`}><Trash2 size={17} /></button>
                </article>
              ))}
            </div>
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>

      {toast && <div className="toast" role="status"><CheckCircle2 size={17} />{toast}</div>}
    </div>
  )
}
