import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Archive, ArrowDownToLine, FileUp, FolderInput, ShieldCheck, X } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, EmptyState, InlineError, StatusBadge, formatBytes, formatTime } from './Common'
import type { SourceRecord } from '@/types'

export default function SourceVault() {
  const { api, sources, refresh, flash } = useComputer()
  const [pending, setPending] = useState<File[]>([])
  const [name, setName] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const onDrop = useCallback((accepted: File[]) => {
    setPending((current) => [...current, ...accepted])
    if (accepted.length === 1) setName((current) => current || accepted[0].name.replace(/\.zip$/i, ''))
  }, [])
  const { getRootProps, getInputProps, isDragActive, open } = useDropzone({ onDrop, noClick: true, noKeyboard: true, multiple: true, maxSize: 100 * 1024 * 1024 })

  const upload = async () => {
    if (!api || !pending.length) return
    setBusy(true)
    setError('')
    const form = new FormData()
    form.append('name', name.trim() || 'Uploaded source')
    pending.forEach((file) => form.append('files', file, file.name))
    try {
      const source = await api.upload<SourceRecord>('/api/v1/sources/upload', form)
      setPending([])
      setName('')
      await refresh()
      flash(`Preserved ${source.inventory.file_count} source files in the read-only vault`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="source-vault-layout">
      <section className="panel upload-panel">
        <div className="section-heading"><div><span className="section-index">INTAKE</span><h2>Drop in original source</h2></div><Archive size={18} /></div>
        <div {...getRootProps({ className: `dropzone ${isDragActive ? 'dragging' : ''}` })}>
          <input {...getInputProps()} aria-label="Source files" />
          <FileUp size={26} strokeWidth={1.4} />
          <strong>{isDragActive ? 'Release to stage files' : 'Drop files, folders, or one ZIP'}</strong>
          <p>Nothing is integrated on upload. Files are hashed and preserved first.</p>
          <button type="button" className="button secondary compact" onClick={open}>Choose files</button>
        </div>
        {pending.length > 0 && <div className="pending-files"><div className="list-caption">{pending.length} STAGED {pending.length === 1 ? 'FILE' : 'FILES'}<button className="text-button" onClick={() => setPending([])}>Clear all</button></div>{pending.map((file, index) => <div key={`${file.name}-${file.lastModified}-${index}`}><span>{file.name}</span><small>{formatBytes(file.size)}</small><button className="icon-button" aria-label={`Remove ${file.name}`} onClick={() => setPending((current) => current.filter((_, itemIndex) => itemIndex !== index))}><X size={14} /></button></div>)}</div>}
        <label className="field-label">Source name<input value={name} onChange={(event) => setName(event.target.value)} placeholder="Resonance Network source archive" /></label>
        <InlineError message={error} />
        <BusyButton busy={busy} onClick={upload} disabled={!pending.length}><ArrowDownToLine size={16} />Preserve in source vault</BusyButton>
        <p className="security-note">ZIP traversal, symlink entries, oversized expansion, and excessive file counts are rejected. Uploading alone does not claim that code works.</p>
      </section>

      <section className="source-inventory">
        <div className="list-caption">PRESERVED SOURCES<span>{sources.length}</span></div>
        {sources.length ? sources.map((source) => <SourceCard key={source.id} source={source} />) : <EmptyState title="The source vault is empty" detail="Uploaded and Drive-imported originals will appear here with their file inventory and hashes." />}
      </section>
    </div>
  )
}

function SourceCard({ source }: { source: SourceRecord }) {
  const { api, projects, selectedProjectId, refresh, flash } = useComputer()
  const [projectId, setProjectId] = useState(selectedProjectId || projects[0]?.id || '')
  const [targetPath, setTargetPath] = useState(`incoming/${source.name.replace(/[^a-zA-Z0-9._-]+/g, '-')}`)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [integrationResult, setIntegrationResult] = useState<boolean | null>(null)

  const integrate = async () => {
    if (!api || !projectId) return
    setBusy(true)
    setError('')
    try {
      const result = await api.post<{ integration: { original_sha256_verified: boolean } }>(`/api/v1/sources/${source.id}/integrate`, { project_id: projectId, target_path: targetPath })
      setIntegrationResult(result.integration.original_sha256_verified)
      await refresh()
      flash(result.integration.original_sha256_verified ? 'Original hashes verified; working copy created' : 'Working copy created, but original hash verification failed', result.integration.original_sha256_verified ? 'success' : 'error')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <article className="panel source-card">
      <div className="section-heading"><div><span className="section-index">{source.origin.toUpperCase()}</span><h3>{source.name}</h3></div><StatusBadge status={source.integration_status} label={source.integration_status.replaceAll('_', ' ')} /></div>
      <div className="source-stats"><div><strong>{source.inventory.file_count}</strong><span>files</span></div><div><strong>{formatBytes(source.inventory.byte_count)}</strong><span>original size</span></div><div><strong>{source.inventory.entrypoints.length}</strong><span>entry points</span></div></div>
      <dl className="source-metadata"><div><dt>SOURCE ID</dt><dd>{source.id}</dd></div><div><dt>PRESERVED</dt><dd>{formatTime(source.created_at)}</dd></div><div><dt>EXTENSIONS</dt><dd>{Object.entries(source.inventory.extensions).map(([extension, count]) => `${extension} ×${count}`).join(' · ') || 'None'}</dd></div></dl>
      {source.inventory.entrypoints.length > 0 && <div className="entrypoints"><span>DETECTED ENTRY POINTS</span>{source.inventory.entrypoints.slice(0, 8).map((entry) => <code key={entry}>{entry}</code>)}</div>}
      <div className="integration-control">
        <h4><FolderInput size={15} />Copy into a working project</h4>
        <div className="form-grid two">
          <label className="field-label">Destination project<select value={projectId} onChange={(event) => setProjectId(event.target.value)} disabled={!projects.length}>{projects.map((project) => <option value={project.id} key={project.id}>{project.name}</option>)}</select></label>
          <label className="field-label">Target path<input value={targetPath} onChange={(event) => setTargetPath(event.target.value)} placeholder="incoming/source-name" /></label>
        </div>
        <InlineError message={error} />
        {integrationResult !== null && <div className={`inline-message ${integrationResult ? 'success' : 'error'}`}><ShieldCheck size={16} />{integrationResult ? 'The preserved original still matches its intake hashes.' : 'The original no longer matches its intake hashes. Investigate before using the copy.'}</div>}
        <BusyButton busy={busy} className="button secondary" onClick={integrate} disabled={!projectId || !targetPath.trim()}><FolderInput size={15} />Verify original & copy</BusyButton>
        <small>Existing nonempty targets are rejected rather than overwritten. Copying source does not approve autonomous implementation.</small>
      </div>
    </article>
  )
}
