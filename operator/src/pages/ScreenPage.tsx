import { useEffect, useState } from 'react'
import { AppWindow, Eye, EyeOff, Image as ImageIcon, ShieldCheck, Smartphone } from 'lucide-react'
import type { OperatorState } from '@/types/operator'
import { operatorApi } from '@/lib/operator-api'
import { EmptyState, SectionHeading, formatTime } from '@/components/operator-ui'

export default function ScreenPage({ data, busy, onPause }: { data: OperatorState; busy: boolean; onPause: (paused: boolean) => void }) {
  const latest = data.observations[0]
  const [screenshot, setScreenshot] = useState('')
  useEffect(() => {
    let url = ''
    setScreenshot('')
    if (latest?.has_screenshot) {
      operatorApi.screenshotUrl(latest.id).then((next) => { url = next; setScreenshot(next) }).catch(() => setScreenshot(''))
    }
    return () => { if (url) URL.revokeObjectURL(url) }
  }, [latest?.id, latest?.has_screenshot])
  return <div className="page screen-page">
    <div className="page-title"><div><span className="eyebrow">PERMISSION-BASED AWARENESS</span><h1>Screen context</h1><p>Native events, text, hierarchy, and optional captures stay inside your exclusions.</p></div><button className={`icon-button ${data.observation_paused ? 'warning' : 'accent'}`} onClick={() => onPause(!data.observation_paused)} disabled={busy} aria-label={data.observation_paused ? 'Resume observation' : 'Pause observation'}>{data.observation_paused ? <EyeOff size={21} /> : <Eye size={21} />}</button></div>
    <div className={`observation-mode ${data.observation_paused ? 'paused' : ''}`}><span className="status-dot" /><div><strong>{data.observation_paused ? 'Observation is paused' : 'Observation intake is available'}</strong><p>{data.observation_paused ? 'New phone events are refused until you resume.' : 'The Android companion still controls local capture permissions.'}</p></div><button className="text-button" onClick={() => onPause(!data.observation_paused)} disabled={busy}>{data.observation_paused ? 'Resume' : 'Pause'}</button></div>

    {latest ? <section className="screen-viewer">
      <div className="screen-viewer-head"><div><span className="eyebrow">LATEST · {latest.kind.toUpperCase()}</span><h2>{latest.package_name || 'Android companion'}</h2></div><time>{formatTime(latest.created_at)}</time></div>
      <div className="screen-frame">{screenshot ? <img src={screenshot} alt="Latest authorized phone screen capture" /> : <div className="screen-placeholder"><ImageIcon size={28} /><strong>Text and hierarchy event</strong><span>No screenshot was attached to this observation.</span></div>}</div>
      <div className="ocr-block"><span className="eyebrow">OBSERVED TEXT</span><p>{latest.text || 'No text was included in this event.'}</p></div>
    </section> : <EmptyState icon={<Smartphone size={26} />} title="No phone context yet" detail="Install and pair the native companion, then grant only the Android permissions you want it to use." />}

    <section>
      <SectionHeading eyebrow="PRIVACY BOUNDARY" title="Excluded applications" />
      <div className="privacy-panel"><ShieldCheck size={21} /><div>{data.excluded_packages.length ? <div className="tag-list">{data.excluded_packages.map((item) => <span key={item}>{item}</span>)}</div> : <><strong>No server-wide exclusions configured</strong><p>Add package names to AUTOMIND_EXCLUDED_PACKAGES on Linux. Local Android exclusions also apply before upload.</p></>}</div></div>
    </section>

    <section>
      <SectionHeading eyebrow="EVENT STREAM" title="Context continuity" />
      {data.observations.length ? <div className="event-list">{data.observations.slice(0, 12).map((item) => <div className="event-row" key={item.id}><AppWindow size={17} /><div><strong>{item.package_name || item.kind}</strong><p>{item.text || 'Observation without text'}</p></div><time>{formatTime(item.created_at)}</time></div>)}</div> : <p className="muted">Observed application switches and screen changes will form a timeline here.</p>}
    </section>
  </div>
}
