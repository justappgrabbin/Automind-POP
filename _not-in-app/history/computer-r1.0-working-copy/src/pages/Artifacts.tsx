import { useCallback, useEffect, useState } from 'react'
import { Archive, Download, Eye, File, FileImage, PackagePlus, RefreshCw, X } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { AuthenticatedImage, BusyButton, EmptyState, InlineError, PageHeader, ProjectPicker, formatBytes } from '@/components/Common'
import type { Artifact } from '@/types'

export default function Artifacts() {
  const { api, selectedProject, flash } = useComputer()
  const [artifacts, setArtifacts] = useState<Artifact[]>([])
  const [busy, setBusy] = useState(false)
  const [downloading, setDownloading] = useState('')
  const [preview, setPreview] = useState<Artifact | null>(null)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    if (!api || !selectedProject) return
    setError('')
    try {
      setArtifacts(await api.get<Artifact[]>(`/api/v1/projects/${selectedProject.id}/artifacts`))
    } catch (reason) {
      setError(errorText(reason))
    }
  }, [api, selectedProject])

  useEffect(() => {
    setArtifacts([])
    setPreview(null)
    load().catch(() => undefined)
  }, [load])

  const packageProject = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    try {
      const artifact = await api.post<Artifact>(`/api/v1/projects/${selectedProject.id}/artifacts/package`)
      await load()
      flash(`Packaged ${artifact.name} from the real working copy`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  const download = async (artifact: Artifact) => {
    if (!api) return
    setDownloading(artifact.path)
    setError('')
    try {
      await api.download(artifact.download_url, artifact.name)
      flash(`Downloaded ${artifact.name}`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setDownloading('')
    }
  }

  return (
    <div className="page artifacts-page">
      <PageHeader eyebrow="OUTPUT / ARTIFACT STORE" title="Real files, ready to take with you." description="Project ZIPs, browser screenshots, and other execution output are served with owner authorization." actions={<ProjectPicker />} />
      {!selectedProject ? <EmptyState title="No project selected" detail="Artifacts belong to a persistent project workspace." /> : <>
        <section className="panel artifact-actions"><div><Archive size={20} /><div><strong>{selectedProject.name}</strong><p>{artifacts.length} downloadable {artifacts.length === 1 ? 'artifact' : 'artifacts'} in the project store.</p></div></div><div className="inline-actions"><button className="button ghost" onClick={load}><RefreshCw size={15} />Refresh</button><BusyButton busy={busy} onClick={packageProject}><PackagePlus size={16} />Package working copy</BusyButton></div></section>
        <InlineError message={error} />
        {preview && <section className="panel artifact-preview-panel"><div className="section-heading"><div><span className="section-index">PROTECTED PREVIEW</span><h2>{preview.name}</h2></div><button className="icon-button" onClick={() => setPreview(null)} aria-label="Close artifact preview"><X size={18} /></button></div><AuthenticatedImage path={preview.download_url} alt={preview.name} /></section>}
        <section className="artifact-table-wrap">
          {artifacts.length ? <div className="artifact-table"><div className="artifact-table-head"><span>TYPE</span><span>ARTIFACT</span><span>SIZE</span><span>ACTIONS</span></div>{artifacts.map((artifact) => {
            const image = artifact.name.toLowerCase().endsWith(('.png')) || artifact.name.toLowerCase().endsWith('.jpg') || artifact.name.toLowerCase().endsWith('.jpeg')
            return <div className="artifact-row" key={artifact.path}>{image ? <FileImage size={18} /> : <File size={18} />}<div><strong>{artifact.name}</strong><code>{artifact.path}</code></div><span>{formatBytes(artifact.size)}</span><div className="inline-actions">{image && <button className="button ghost compact" onClick={() => setPreview(artifact)}><Eye size={14} />Preview</button>}<BusyButton busy={downloading === artifact.path} className="button secondary compact" onClick={() => download(artifact)}><Download size={14} />Download</BusyButton></div></div>
          })}</div> : <EmptyState title="No artifacts yet" detail="Package the working copy or run a browser check. The resulting ZIP or screenshot will be listed here with its actual size." action={<BusyButton busy={busy} onClick={packageProject}><PackagePlus size={16} />Create project ZIP</BusyButton>} />}
        </section>
        <p className="security-note">Downloads use bearer authorization rather than public unauthenticated links. ZIP packaging excludes dependency caches, build directories, Git state, and symlinks.</p>
      </>}
    </div>
  )
}
