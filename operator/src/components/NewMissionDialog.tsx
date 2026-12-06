import { useState, type FormEvent } from 'react'
import { AppWindow, ArrowRight, Bot, FileArchive, Github, Terminal, Upload } from 'lucide-react'
import { Modal } from './operator-ui'

export interface NewMissionPayload {
  objective: string
  mode: 'delegate' | 'command' | 'assemble'
  command: string
  file: File | null
  repository: string
  branch: string
}

export default function NewMissionDialog({ busy, onClose, onSubmit }: { busy: boolean; onClose: () => void; onSubmit: (payload: NewMissionPayload) => void }) {
  const [objective, setObjective] = useState('')
  const [mode, setMode] = useState<NewMissionPayload['mode']>('delegate')
  const [command, setCommand] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [repository, setRepository] = useState('')
  const [branch, setBranch] = useState('main')
  const [formError, setFormError] = useState('')
  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (mode === 'command' && !command.trim()) { setFormError('Enter the exact command to review and approve.'); return }
    if (mode === 'assemble' && !file) { setFormError('Choose the application ZIP to preserve and inspect.'); return }
    setFormError('')
    onSubmit({ objective: objective.trim(), mode, command: command.trim(), file, repository: repository.trim(), branch: branch.trim() || 'main' })
  }
  return <Modal title="Define a mission" subtitle="NEW EXECUTION CONTRACT" onClose={onClose}>
    <form className="new-mission-form" onSubmit={submit}>
      <label>What should be accomplished?<textarea required minLength={3} maxLength={12000} value={objective} onChange={(event) => setObjective(event.target.value)} placeholder="Build, test, and package my application without changing unrelated functionality." rows={4} /></label>
      <fieldset><legend>Execution path</legend><div className="mode-picker">
        <button type="button" className={mode === 'delegate' ? 'selected' : ''} onClick={() => setMode('delegate')}><Bot size={20} /><strong>Delegate</strong><span>Route the objective to a specialist</span></button>
        <button type="button" className={mode === 'command' ? 'selected' : ''} onClick={() => setMode('command')}><Terminal size={20} /><strong>Execute</strong><span>Run an exact file or command</span></button>
        <button type="button" className={mode === 'assemble' ? 'selected' : ''} onClick={() => setMode('assemble')}><AppWindow size={20} /><strong>Assemble</strong><span>Detect and build an uploaded app</span></button>
      </div></fieldset>
      {mode === 'delegate' && <div className="form-context"><Bot size={19} /><p>The provider must produce concrete content or findings. It cannot claim that it executed files or tests itself.</p></div>}
      {mode === 'command' && <>
        <label>Exact command<input value={command} onChange={(event) => setCommand(event.target.value)} placeholder="python3 build.py" className="mono" spellCheck={false} /></label>
        <label className="file-input"><Upload size={18} /><span>{file ? file.name : 'Optional: add a file to this workspace'}</span><input type="file" onChange={(event) => setFile(event.target.files?.[0] || null)} /></label>
        <p className="field-hint">Arguments are separated by spaces. Use explicit filenames; the working directory is this mission’s isolated workspace.</p>
      </>}
      {mode === 'assemble' && <>
        <label className="file-input"><FileArchive size={18} /><span>{file ? file.name : 'Choose application ZIP'}</span><input type="file" accept=".zip,application/zip" onChange={(event) => setFile(event.target.files?.[0] || null)} /></label>
        <div className="form-context"><AppWindow size={19} /><p>The original ZIP is preserved. AutoMind detects Node, Python, or static entry points, then creates a fresh build recipe for your approval.</p></div>
      </>}
      <section className="github-option"><div className="optional-heading"><Github size={18} /><span>Optional GitHub handoff</span></div><label>Repository <input value={repository} onChange={(event) => setRepository(event.target.value)} placeholder="owner/repository" /></label><label>Branch <input value={branch} onChange={(event) => setBranch(event.target.value)} placeholder="main" /></label><p className="field-hint">A GitHub step is added only when a repository is entered. The push happens after your plan approval; GITHUB_TOKEN stays on Linux.</p></section>
      {formError && <p className="form-error" role="alert">{formError}</p>}
      <div className="form-footer"><p>Nothing executes yet. You will review and approve the generated plan first.</p><button className="primary-button" type="submit" disabled={busy}>Create draft<ArrowRight size={17} /></button></div>
    </form>
  </Modal>
}
