import { Bot, CheckCircle2, CircleDashed, KeyRound, Network, Play } from 'lucide-react'
import type { OperatorState } from '@/types/operator'
import { SectionHeading } from '@/components/operator-ui'

export default function ProvidersPage({ data, busy, onTest }: { data: OperatorState; busy: boolean; onTest: (name: string) => void }) {
  return <div className="page providers-page">
    <div className="page-title"><div><span className="eyebrow">SPECIALIST ROUTING</span><h1>Providers</h1><p>Delegation follows task capability and configured availability. Credentials stay on Linux.</p></div><Network size={26} className="title-icon" /></div>
    <div className="routing-rule"><Bot size={20} /><div><strong>Automatic route order</strong><p>Code → Kimi, OpenAI, Anthropic, local, xAI. Review and research use their own capability order.</p></div></div>
    <section>
      <SectionHeading eyebrow="CONNECTION LEDGER" title="Available specialists" />
      <div className="provider-list">{data.providers.map((provider) => <article className="provider-row" key={provider.name}>
        <div className="provider-status">{provider.configured ? <CheckCircle2 size={20} /> : <CircleDashed size={20} />}</div>
        <div className="provider-main"><div><h3>{provider.label}</h3><span className={`configuration-state ${provider.configured ? 'configured' : ''}`}>{provider.configured ? 'configured' : 'not configured'}</span></div><p className="mono">{provider.model}</p><div className="tag-list">{provider.strengths.map((strength) => <span key={strength}>{strength}</span>)}</div></div>
        <button className="icon-button" disabled={!provider.configured || busy} onClick={() => onTest(provider.name)} aria-label={`Test ${provider.label}`} title={provider.configured ? 'Send a minimal live test request' : 'Configure credentials on Linux first'}><Play size={17} /></button>
      </article>)}</div>
    </section>
    <section className="credential-note"><KeyRound size={21} /><div><strong>No keys enter this interface</strong><p>Set MOONSHOT_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY, or LOCAL_PROVIDER_URL in the Linux service environment. Saving a provider name never claims a connection works; use the test action for a real request.</p></div></section>
    <section className="adapter-note"><span className="eyebrow">EXISTING AUTOMIND CORE</span><h2>Adapter: {data.automind_adapter.replaceAll('_', ' ')}</h2><p>This r1.2 pack is non-destructive. Set AUTOMIND_BASE_URL to your existing Linux authority when merging it with the original r1.1 source.</p></section>
  </div>
}
