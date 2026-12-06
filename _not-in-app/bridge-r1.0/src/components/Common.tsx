import { useEffect, useState, type ButtonHTMLAttributes, type ReactNode } from 'react'
import { AlertCircle, Check, ChevronDown, Copy, Inbox, LoaderCircle } from 'lucide-react'
import { useComputer } from '@/context/ComputerContext'

export function StatusBadge({ status, label }: { status: string; label?: string }) {
  const tone = ['approved', 'completed', 'succeeded', 'verified', 'online', 'ready'].includes(status)
    ? 'success'
    : ['failed', 'blocked', 'timed_out', 'error'].includes(status)
      ? 'danger'
      : ['running', 'implementing', 'queued', 'needs_reapproval'].includes(status)
        ? 'warning'
        : 'neutral'
  return <span className={`status-badge ${tone}`}><span className="status-dot" />{label || status.replaceAll('_', ' ')}</span>
}

export function PageHeader({ eyebrow, title, description, actions }: { eyebrow: string; title: string; description: string; actions?: ReactNode }) {
  return (
    <header className="page-header">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </header>
  )
}

export function EmptyState({ title, detail, action }: { title: string; detail: string; action?: ReactNode }) {
  return (
    <div className="empty-state">
      <Inbox size={24} strokeWidth={1.5} />
      <strong>{title}</strong>
      <p>{detail}</p>
      {action}
    </div>
  )
}

export function ProjectPicker({ label = 'Active project' }: { label?: string }) {
  const { projects, selectedProjectId, selectProject, flash } = useComputer()
  return (
    <label className="project-picker">
      <span>{label}</span>
      <div className="select-with-icon">
        <select
          aria-label={label}
          value={selectedProjectId}
          onChange={(event) => selectProject(event.target.value).catch((error) => flash(error.message, 'error'))}
          disabled={!projects.length}
        >
          {!projects.length && <option value="">No projects yet</option>}
          {projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}
        </select>
        <ChevronDown size={15} aria-hidden="true" />
      </div>
    </label>
  )
}

export function CopyButton({ value, label = 'Copy' }: { value: string; label?: string }) {
  const [copied, setCopied] = useState(false)
  const { flash } = useComputer()
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(value)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1800)
    } catch {
      flash('Clipboard access was denied. Select and copy the text manually.', 'error')
    }
  }
  return <button className="button secondary compact" type="button" onClick={copy}>{copied ? <Check size={14} /> : <Copy size={14} />}{copied ? 'Copied' : label}</button>
}

export function InlineError({ message }: { message: string }) {
  if (!message) return null
  return <div className="inline-message error" role="alert"><AlertCircle size={17} /><span>{message}</span></div>
}

export function BusyButton({ busy, children, className = 'button primary', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { busy?: boolean }) {
  return <button type="button" className={className} {...props} disabled={busy || props.disabled}>{busy && <LoaderCircle className="spin" size={16} />}{children}</button>
}

export function AuthenticatedImage({ path, alt }: { path: string; alt: string }) {
  const { api } = useComputer()
  const [url, setUrl] = useState('')
  const [error, setError] = useState('')
  useEffect(() => {
    let objectUrl = ''
    let active = true
    setUrl('')
    setError('')
    if (!api) return
    api.blob(path).then((blob) => {
      if (!active) return
      objectUrl = URL.createObjectURL(blob)
      setUrl(objectUrl)
    }).catch((reason) => active && setError(reason.message))
    return () => {
      active = false
      if (objectUrl) URL.revokeObjectURL(objectUrl)
    }
  }, [api, path])
  if (error) return <InlineError message={error} />
  if (!url) return <div className="image-loading"><LoaderCircle className="spin" size={20} />Loading protected screenshot…</div>
  return <img className="artifact-preview" src={url} alt={alt} />
}

export function formatBytes(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

export function formatTime(value?: string | null) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}
