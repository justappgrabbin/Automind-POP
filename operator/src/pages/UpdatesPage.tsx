import { useState, type FormEvent } from 'react'
import { Archive, Check, DownloadCloud, FileCheck2, RotateCcw, ShieldCheck } from 'lucide-react'
import type { OperatorState } from '@/types/operator'
import { EmptyState, SectionHeading } from '@/components/operator-ui'

interface Props {
  data: OperatorState
  busy: boolean
  onStage: (version: string, url: string, hash: string) => void
  onAction: (id: string, action: 'approve' | 'apply') => void
}

export default function UpdatesPage({ data, busy, onStage, onAction }: Props) {
  const [version, setVersion] = useState('')
  const [url, setUrl] = useState('')
  const [hash, setHash] = useState('')
  const submit = (event: FormEvent) => {
    event.preventDefault()
    onStage(version.trim(), url.trim(), hash.trim())
  }
  return <div className="page updates-page">
    <div className="page-title"><div><span className="eyebrow">CONTROLLED EVOLUTION</span><h1>Self-updates</h1><p>Stage, inspect, approve, and apply. Running code never swaps itself without you.</p></div><span className="version-badge">r{data.version}</span></div>
    <section className="update-process"><div><DownloadCloud size={19} /><span>Stage</span></div><i /><div><FileCheck2 size={19} /><span>Inspect</span></div><i /><div><ShieldCheck size={19} /><span>Approve</span></div><i /><div><RotateCcw size={19} /><span>Restart</span></div></section>
    <section>
      <SectionHeading eyebrow="NEW RELEASE" title="Stage an update archive" />
      <form className="update-form" onSubmit={submit}>
        <label>Version<input required value={version} onChange={(event) => setVersion(event.target.value)} placeholder="1.2.1" pattern="[0-9A-Za-z._-]+" /></label>
        <label>HTTPS archive URL<input required type="url" value={url} onChange={(event) => setUrl(event.target.value)} placeholder="https://…/automind-update.zip" /></label>
        <label>Expected SHA-256<input required value={hash} onChange={(event) => setHash(event.target.value)} placeholder="64 hexadecimal characters" minLength={64} maxLength={64} pattern="[0-9a-fA-F]{64}" spellCheck={false} className="mono" /></label>
        <button className="primary-button" type="submit" disabled={busy}><DownloadCloud size={17} />Download and verify</button>
      </form>
    </section>
    <section>
      <SectionHeading eyebrow="RELEASE LEDGER" title="Staged updates" />
      {data.updates.length ? <div className="update-list">{data.updates.map((update) => <article className="update-row" key={update.id}>
        <div className="update-row-head"><div><span className="eyebrow">VERSION {update.version}</span><h3>{update.status.replaceAll('_', ' ')}</h3></div><Archive size={22} /></div>
        <p className="mono hash-line">{update.sha256}</p>
        <details><summary>{update.files.length} files in verified archive</summary><div className="file-manifest">{update.files.slice(0, 100).map((file) => <code key={file}>{file}</code>)}</div></details>
        {update.status === 'pending_approval' && <button className="primary-button full-width" onClick={() => onAction(update.id, 'approve')} disabled={busy}><Check size={17} />Approve this exact archive</button>}
        {update.status === 'approved' && <button className="primary-button full-width" onClick={() => onAction(update.id, 'apply')} disabled={busy}><RotateCcw size={17} />Apply to a new release directory</button>}
        {update.status === 'applied' && <p className="restart-note"><RotateCcw size={16} />Applied. Restart the supervised Linux service to enter this release.</p>}
      </article>)}</div> : <EmptyState icon={<Archive size={25} />} title="No updates staged" detail="A release appears here only after its bytes and SHA-256 have been verified." />}
    </section>
  </div>
}
