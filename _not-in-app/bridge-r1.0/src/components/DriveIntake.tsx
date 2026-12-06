import { useEffect, useState } from 'react'
import { Cloud, ExternalLink, FileDown, Link2, LogOut, RefreshCw, Search, ShieldCheck } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, EmptyState, InlineError, StatusBadge, formatBytes, formatTime } from './Common'
import type { DriveFile, SourceRecord } from '@/types'

export default function DriveIntake() {
  const { api, drive, refresh, flash } = useComputer()
  const [files, setFiles] = useState<DriveFile[]>([])
  const [query, setQuery] = useState('')
  const [selected, setSelected] = useState<string[]>([])
  const [name, setName] = useState('Google Drive import')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [listingVerified, setListingVerified] = useState(false)

  const listFiles = async (search = query) => {
    if (!api) return
    setBusy(true)
    setError('')
    try {
      const result = await api.get<DriveFile[]>(`/api/v1/drive/files?query=${encodeURIComponent(search)}`)
      setFiles(result)
      setListingVerified(true)
      setSelected([])
    } catch (reason) {
      setError(errorText(reason))
      setListingVerified(false)
    } finally {
      setBusy(false)
    }
  }

  useEffect(() => {
    if (drive?.authorized) listFiles('').catch(() => undefined)
    // Load Drive only when authorization state changes.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [drive?.authorized])

  const authorize = async () => {
    if (!api) return
    setError('')
    try {
      const result = await api.get<{ url: string }>('/api/v1/drive/auth-url')
      window.location.assign(result.url)
    } catch (reason) {
      setError(errorText(reason))
    }
  }

  const importSelected = async () => {
    if (!api || !selected.length) return
    setBusy(true)
    setError('')
    try {
      const source = await api.post<SourceRecord>('/api/v1/drive/import', { file_ids: selected, name })
      await refresh()
      setSelected([])
      flash(`Imported ${source.inventory.file_count} files into the preserved source vault`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  const disconnect = async () => {
    if (!api) return
    setBusy(true)
    try {
      await api.delete('/api/v1/drive/authorization')
      setFiles([])
      setSelected([])
      setListingVerified(false)
      await refresh()
      flash('Google authorization removed from this computer', 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="panel drive-panel">
      <div className="section-heading"><div><span className="section-index">GOOGLE DRIVE / READ ONLY</span><h2>Drive intake</h2></div><Cloud size={20} /></div>
      <div className="drive-status-line"><StatusBadge status={drive?.authorized ? 'approved' : drive?.configured ? 'needs_reapproval' : 'blocked'} label={drive?.authorized ? 'Authorized' : drive?.configured ? 'Authorization required' : 'Not configured'} /><span>{drive?.access || 'Read-only imports into the source vault'}</span></div>
      {!drive?.configured ? (
        <div className="configuration-note"><ShieldCheck size={20} /><div><strong>No Google credentials are installed on the computer.</strong><p>Set <code>GOOGLE_CLIENT_ID</code> and <code>GOOGLE_CLIENT_SECRET</code> on the Linux host, then restart the API. The OAuth callback must be:</p><code className="wrap-code">{drive?.redirect_uri || '/api/v1/drive/callback'}</code><p>No Drive file is currently integrated or claimed as available.</p></div></div>
      ) : !drive.authorized ? (
        <div className="configuration-note"><Link2 size={20} /><div><strong>Owner authorization is the next step.</strong><p>Google will grant read-only access. Imported content is copied into the source vault; Drive is never used as a working copy.</p><button className="button primary" onClick={authorize}>Authorize Google Drive<ExternalLink size={15} /></button></div></div>
      ) : (
        <>
          <div className="drive-actions"><form className="search-form" onSubmit={(event) => { event.preventDefault(); listFiles().catch(() => undefined) }}><label className="search-field"><Search size={15} /><input aria-label="Search Google Drive" placeholder="Search accessible files…" value={query} onChange={(event) => setQuery(event.target.value)} /></label><BusyButton busy={busy} className="button secondary compact" type="submit">Search</BusyButton></form><button className="button ghost compact" onClick={() => listFiles('')}><RefreshCw size={14} />Refresh</button><button className="button ghost compact danger-text" onClick={disconnect}><LogOut size={14} />Disconnect</button></div>
          {listingVerified && <div className="inline-message success"><ShieldCheck size={16} />A real Drive file listing succeeded in this session.</div>}
          <InlineError message={error} />
          {files.length ? <div className="drive-file-list">{files.map((file) => <label key={file.id} className={selected.includes(file.id) ? 'selected' : ''}><input type="checkbox" checked={selected.includes(file.id)} onChange={() => setSelected((current) => current.includes(file.id) ? current.filter((id) => id !== file.id) : [...current, file.id])} /><div><strong>{file.name}</strong><span>{file.mimeType}</span><small>{file.size ? formatBytes(Number(file.size)) : 'Google-native or unsized'} · {formatTime(file.modifiedTime)}</small></div></label>)}</div> : !busy && <EmptyState title="No Drive files listed" detail="Search with a different name, or confirm that the authorized account contains accessible files." />}
          <div className="drive-import-bar"><label className="field-label">Import name<input value={name} onChange={(event) => setName(event.target.value)} /></label><BusyButton busy={busy} onClick={importSelected} disabled={!selected.length}><FileDown size={16} />Import {selected.length || ''} selected</BusyButton></div>
        </>
      )}
      <InlineError message={!drive?.configured ? error : !drive.authorized ? error : ''} />
    </section>
  )
}
