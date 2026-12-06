import { useCallback, useEffect, useMemo, useState } from 'react'
import CodeMirror from '@uiw/react-codemirror'
import { languages } from '@codemirror/language-data'
import { LanguageDescription } from '@codemirror/language'
import type { Extension } from '@codemirror/state'
import { FileCode2, FilePlus2, History, Save, Search, X } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, EmptyState, InlineError, StatusBadge, formatBytes, formatTime } from './Common'
import type { FileContent, Revision, WorkspaceFile } from '@/types'

export default function WorkspaceEditor() {
  const { api, selectedProject, flash } = useComputer()
  const [files, setFiles] = useState<WorkspaceFile[]>([])
  const [query, setQuery] = useState('')
  const [path, setPath] = useState('')
  const [draft, setDraft] = useState('')
  const [sha256, setSha256] = useState('')
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [newFile, setNewFile] = useState(false)
  const [newPath, setNewPath] = useState('')
  const [historyOpen, setHistoryOpen] = useState(false)
  const [revisions, setRevisions] = useState<Revision[]>([])
  const [diff, setDiff] = useState('')

  const plan = selectedProject?.plan
  const writable = plan?.status === 'approved' || plan?.status === 'implementing'

  const loadFiles = useCallback(async () => {
    if (!api || !selectedProject) return
    try {
      setFiles(await api.get<WorkspaceFile[]>(`/api/v1/projects/${selectedProject.id}/files`))
    } catch (reason) {
      setError(errorText(reason))
    }
  }, [api, selectedProject])

  useEffect(() => {
    setPath('')
    setDraft('')
    setSha256('')
    setHistoryOpen(false)
    setDiff('')
    loadFiles().catch(() => undefined)
  }, [loadFiles])

  const openFile = async (requested: string) => {
    if (!api || !selectedProject) return
    setLoading(true)
    setError('')
    setHistoryOpen(false)
    setDiff('')
    try {
      const file = await api.get<FileContent>(`/api/v1/projects/${selectedProject.id}/file?path=${encodeURIComponent(requested)}`)
      setPath(file.path)
      setDraft(file.content)
      setSha256(file.sha256)
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setLoading(false)
    }
  }

  const save = async () => {
    if (!api || !selectedProject || !path) return
    setSaving(true)
    setError('')
    try {
      const result = await api.put<{ sha256: string }>(`/api/v1/projects/${selectedProject.id}/file`, { path, content: draft, expected_sha256: sha256 })
      setSha256(result.sha256)
      await loadFiles()
      flash(`Saved ${path}; previous content retained in revision history`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setSaving(false)
    }
  }

  const create = async () => {
    if (!api || !selectedProject || !newPath.trim()) return
    setSaving(true)
    setError('')
    try {
      await api.put(`/api/v1/projects/${selectedProject.id}/file`, { path: newPath.trim(), content: '', expected_sha256: null })
      const created = newPath.trim()
      setNewFile(false)
      setNewPath('')
      await loadFiles()
      await openFile(created)
      flash(`Created ${created} in the working copy`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setSaving(false)
    }
  }

  const openHistory = async () => {
    if (!api || !selectedProject || !path) return
    setError('')
    try {
      const result = await api.get<Revision[]>(`/api/v1/projects/${selectedProject.id}/history?path=${encodeURIComponent(path)}`)
      setRevisions(result)
      setHistoryOpen(true)
      setDiff('')
    } catch (reason) {
      setError(errorText(reason))
    }
  }

  const showDiff = async (historyId: string) => {
    if (!api || !selectedProject || !path) return
    try {
      const result = await api.get<{ diff: string }>(`/api/v1/projects/${selectedProject.id}/diff?path=${encodeURIComponent(path)}&history_id=${encodeURIComponent(historyId)}`)
      setDiff(result.diff || 'No textual difference from this revision.')
    } catch (reason) {
      setError(errorText(reason))
    }
  }

  const filtered = files.filter((file) => file.path.toLowerCase().includes(query.toLowerCase()))
  const description = useMemo(() => path ? LanguageDescription.matchFilename(languages, path) : null, [path])
  const [language, setLanguage] = useState<Extension[]>([])
  useEffect(() => {
    let active = true
    setLanguage([])
    if (description) {
      description.load().then((loaded) => {
        if (active) setLanguage([loaded])
      }).catch((reason) => setError(`Language support could not load: ${errorText(reason)}`))
    }
    return () => { active = false }
  }, [description])

  if (!selectedProject) return <EmptyState title="Select or create a project" detail="The text editor operates on a project’s real working copy." />

  return (
    <section className="workspace-editor">
      <div className="editor-file-column">
        <div className="editor-toolbar">
          <label className="search-field"><Search size={15} /><input aria-label="Search workspace files" placeholder="Find a file…" value={query} onChange={(event) => setQuery(event.target.value)} /></label>
          <button className="icon-button" onClick={() => setNewFile((value) => !value)} disabled={!writable} title={writable ? 'Create a new file' : 'Approve the current plan before writing'} aria-label="Create a new file">{newFile ? <X size={17} /> : <FilePlus2 size={17} />}</button>
        </div>
        <div className="file-list-caption"><span>{filtered.length} FILES</span><span>WORKING COPY</span></div>
        <div className="file-list">
          {filtered.map((file) => <button key={file.path} className={path === file.path ? 'active' : ''} onClick={() => openFile(file.path)}><FileCode2 size={15} /><div><strong>{file.name}</strong><span>{file.path.includes('/') ? file.path.slice(0, file.path.lastIndexOf('/')) : '/'}</span></div><small>{formatBytes(file.size)}</small></button>)}
          {!filtered.length && <p className="muted-copy padded">No files match this filter.</p>}
        </div>
      </div>
      <div className="editor-code-column">
        <div className="editor-document-bar">
          <div><span className="section-index">{path ? 'EDITING' : 'WORKSPACE'}</span><strong>{path || 'Select a file to inspect'}</strong>{sha256 && <small>SHA-256 {sha256.slice(0, 12)}…</small>}</div>
          {path && <div className="inline-actions"><button className="button ghost compact" onClick={openHistory}><History size={14} />History</button><BusyButton busy={saving} className="button primary compact" onClick={save} disabled={!writable}><Save size={14} />Save</BusyButton></div>}
        </div>
        {!writable && <div className="permission-banner"><StatusBadge status={plan?.status || 'unplanned'} /><span>File writes are locked until the owner approves the current work plan.</span></div>}
        {newFile && <div className="new-file-bar"><input aria-label="New file path" placeholder="src/new-module.ts" value={newPath} onChange={(event) => setNewPath(event.target.value)} /><BusyButton busy={saving} className="button secondary compact" onClick={create} disabled={!newPath.trim()}>Create empty file</BusyButton></div>}
        <InlineError message={error} />
        {loading ? <div className="editor-placeholder">Reading file from the Linux workspace…</div> : path ? (
          <CodeMirror
            value={draft}
            onChange={setDraft}
            extensions={language}
            theme="dark"
            height="100%"
            className="code-editor"
            basicSetup={{ lineNumbers: true, foldGutter: true, highlightActiveLine: true, autocompletion: true }}
            readOnly={!writable}
            aria-label={`Editing ${path}`}
          />
        ) : <div className="editor-placeholder"><FileCode2 size={28} /><strong>No document open</strong><span>Choose a file from the working-copy inventory. Binary files remain downloadable as artifacts and are not opened as text.</span></div>}
        {historyOpen && <div className="revision-panel"><div className="section-heading"><div><span className="section-index">HISTORY</span><h3>Previous saved content</h3></div><button className="icon-button" onClick={() => setHistoryOpen(false)} aria-label="Close revision history"><X size={16} /></button></div>{revisions.length ? <div className="revision-list">{revisions.map((revision) => <button key={revision.id} onClick={() => showDiff(revision.id)}><History size={14} /><span>{formatTime(revision.created_at)}</span><small>{revision.id}</small></button>)}</div> : <p className="muted-copy">No earlier revisions exist yet. A revision is captured before the next save replaces content.</p>}{diff && <pre className="diff-view">{diff}</pre>}</div>}
      </div>
    </section>
  )
}
