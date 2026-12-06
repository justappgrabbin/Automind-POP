import { useEffect, useState } from 'react'
import { Bot, Cable, CheckCircle2, Download, Eye, EyeOff, HardDrive, LogOut, Network, PlugZap, RefreshCw, Server, ShieldCheck, Smartphone, Unplug } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, CopyButton, InlineError, PageHeader, StatusBadge } from '@/components/Common'
import type { ConnectionTest, View } from '@/types'

interface InstallPromptEvent extends Event {
  prompt: () => Promise<void>
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>
}

export default function Settings({ onNavigate }: { onNavigate: (view: View) => void }) {
  const { api, credentials, health, connections, capabilities, automind, drive, connecting, disconnect, refresh, flash } = useComputer()
  const [tests, setTests] = useState<Partial<Record<'local' | 'remote', ConnectionTest>>>({})
  const [testing, setTesting] = useState<'local' | 'remote' | null>(null)
  const [showAgentToken, setShowAgentToken] = useState(false)
  const [installPrompt, setInstallPrompt] = useState<InstallPromptEvent | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const listener = (event: Event) => {
      event.preventDefault()
      setInstallPrompt(event as InstallPromptEvent)
    }
    window.addEventListener('beforeinstallprompt', listener)
    return () => window.removeEventListener('beforeinstallprompt', listener)
  }, [])

  const test = async (mode: 'local' | 'remote') => {
    if (!api) return
    setTesting(mode)
    setError('')
    try {
      const result = await api.post<ConnectionTest>(`/api/v1/connections/test?mode=${mode}`)
      setTests((current) => ({ ...current, [mode]: result }))
      flash(result.ok ? `${mode === 'local' ? 'Local stdio' : 'Remote Streamable HTTP'} MCP discovered ${result.tool_count} real tools` : `${mode} MCP test failed`, result.ok ? 'success' : 'error')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setTesting(null)
    }
  }

  const install = async () => {
    if (!installPrompt) return
    await installPrompt.prompt()
    const choice = await installPrompt.userChoice
    setInstallPrompt(null)
    flash(`Install prompt ${choice.outcome}`, choice.outcome === 'accepted' ? 'success' : 'info')
  }

  const localSnippet = connections ? JSON.stringify({
    mcpServers: {
      'automind-personal-computer': {
        command: connections.local.command,
        args: connections.local.args,
        cwd: connections.local.working_directory,
      },
    },
  }, null, 2) : ''
  const remoteSnippet = connections ? JSON.stringify({
    mcpServers: {
      'automind-personal-computer': {
        type: 'http',
        url: connections.remote.url,
        headers: { Authorization: `Bearer ${connections.remote.agent_token}` },
      },
    },
  }, null, 2) : ''

  return (
    <div className="page settings-page">
      <PageHeader eyebrow="SETTINGS / CONNECTIONS" title="One computer, two MCP paths." description="Local stdio serves a connector beside the Linux host. Remote Streamable HTTP gives external agents the same bounded tools with a separate credential." actions={<button className="button ghost" onClick={() => refresh().catch(() => undefined)}><RefreshCw size={15} />Refresh status</button>} />
      <InlineError message={error} />

      <section className="settings-grid connection-grid">
        <article className="panel connection-card">
          <div className="section-heading"><div><span className="section-index">LOCAL / STDIO</span><h2>Beside the computer</h2></div><Cable size={19} /></div>
          <p>For an MCP client running on the same Linux host. The server reads its owner-controlled local configuration and exposes no plan-approval tool to agents.</p>
          <div className="connection-facts"><div><span>TRANSPORT</span><strong>{connections?.local.transport || 'stdio'}</strong></div><div><span>WORKING DIRECTORY</span><strong>{connections?.local.working_directory || '—'}</strong></div></div>
          <pre className="config-snippet">{localSnippet || 'Connection configuration unavailable.'}</pre>
          <div className="inline-actions"><CopyButton value={localSnippet} label="Copy local config" /><BusyButton busy={testing === 'local'} className="button primary" onClick={() => test('local')} disabled={!connections}><PlugZap size={15} />Test local MCP</BusyButton></div>
          <ConnectionResult result={tests.local} />
        </article>

        <article className="panel connection-card">
          <div className="section-heading"><div><span className="section-index">AWAY / STREAMABLE HTTP</span><h2>From another agent</h2></div><Network size={19} /></div>
          <p>For Kimi, ChatGPT, Claude, Grok, or another MCP-capable client. Use HTTPS outside localhost. The agent token cannot call the owner approval API.</p>
          <div className="connection-facts"><div><span>ENDPOINT</span><strong>{connections?.remote.url || '—'}</strong></div><div><span>AUTHORIZATION</span><strong>Separate agent bearer token</strong></div></div>
          <label className="field-label">Agent token<div className="input-with-action"><input readOnly type={showAgentToken ? 'text' : 'password'} value={connections?.remote.agent_token || ''} aria-label="Agent token" /><button className="icon-button" onClick={() => setShowAgentToken((value) => !value)} aria-label={showAgentToken ? 'Hide agent token' : 'Show agent token'}>{showAgentToken ? <EyeOff size={16} /> : <Eye size={16} />}</button></div></label>
          <pre className="config-snippet">{remoteSnippet || 'Connection configuration unavailable.'}</pre>
          <div className="inline-actions"><CopyButton value={remoteSnippet} label="Copy remote config" /><BusyButton busy={testing === 'remote'} className="button primary" onClick={() => test('remote')} disabled={!connections}><PlugZap size={15} />Test remote MCP</BusyButton></div>
          <ConnectionResult result={tests.remote} />
        </article>
      </section>

      <section className="panel tool-inventory-panel">
        <div className="section-heading"><div><span className="section-index">SHARED CAPABILITY SURFACE</span><h2>Real tools, not prompt descriptions</h2></div><span className="list-caption">{capabilities?.tools.length || 0} CORE TOOL DEFINITIONS</span></div>
        <div className="tool-definition-grid">{capabilities?.tools.map((tool) => <div key={tool.function.name}><code>{tool.function.name}</code><p>{tool.function.description}</p></div>)}</div>
        <div className="policy-ledger"><div><ShieldCheck size={15} /><span>{capabilities?.approval_policy}</span></div><div><HardDrive size={15} /><span>{capabilities?.file_policy}</span></div><div><Bot size={15} /><span>{capabilities?.model_policy}</span></div></div>
      </section>

      <div className="settings-grid">
        <section className="panel runtime-panel">
          <div className="section-heading"><div><span className="section-index">RUNTIME</span><h2>Service readiness</h2></div><Server size={18} /></div>
          <div className="readiness-list">
            <div><span>Computer API</span><StatusBadge status={health?.status || 'offline'} /></div>
            <div><span>AutoMind preserved source</span><StatusBadge status={health?.automind_source_present ? 'online' : 'failed'} label={health?.automind_source_present ? 'Present' : 'Missing'} /></div>
            <div><span>AutoMind core imports</span><StatusBadge status={automind?.core_import ? 'online' : 'failed'} label={automind?.core_import ? 'Connected' : 'Failed'} /></div>
            <div><span>Autonomous model endpoint</span><StatusBadge status={health?.model_configured ? 'online' : 'blocked'} label={health?.model_configured ? automind?.model_name || 'Configured' : 'Not configured'} /></div>
            <div><span>Google Drive OAuth</span><StatusBadge status={drive?.authorized ? 'online' : 'blocked'} label={drive?.authorized ? 'Authorized' : drive?.configured ? 'Authorization needed' : 'Not configured'} /></div>
          </div>
          <div className="runtime-provenance"><span>UPSTREAM PROVENANCE</span><code>{automind?.provenance.repository || 'https://github.com/zjunlp/AutoMind'}</code><small>Commit {automind?.provenance.commit || '—'} · {automind?.provenance.license || 'MIT'} · {automind?.provenance.preserved_files ?? '—'} preserved files</small></div>
          <p className="security-note">Full agent ready: {automind?.full_agent_ready ? 'yes' : 'no'}. A present source tree and successful imports do not prove a live model implementation run.</p>
        </section>

        <section className="panel owner-panel">
          <div className="section-heading"><div><span className="section-index">OWNER SESSION</span><h2>Dashboard connection</h2></div><ShieldCheck size={18} /></div>
          <dl className="settings-list"><div><dt>API</dt><dd>{credentials?.baseUrl || 'Same origin'}</dd></div><div><dt>CREDENTIAL</dt><dd>Owner token / stored in this browser</dd></div><div><dt>OPENAPI</dt><dd className="copy-line"><span>{connections?.openapi || '—'}</span>{connections && <CopyButton value={connections.openapi} label="" />}</dd></div></dl>
          <button className="button secondary" onClick={disconnect} disabled={connecting}><LogOut size={15} />Disconnect & remove saved token</button>
          <div className="pwa-control"><Smartphone size={20} /><div><strong>Phone installation</strong><p>The manifest, icons, offline shell, and service worker are part of the app. Live API actions still require the computer to be reachable.</p>{installPrompt ? <button className="button primary compact" onClick={install}><Download size={14} />Install on this device</button> : <small>Use the browser’s “Add to Home Screen” or “Install app” command when offered.</small>}</div></div>
        </section>
      </div>

      <section className="panel integration-boundary">
        <div className="section-heading"><div><span className="section-index">ADDITIVE INTEGRATION</span><h2>Your existing systems remain explicit boundaries.</h2></div><Unplug size={18} /></div>
        <div className="boundary-grid"><div><Network size={18} /><strong>Resonance Network</strong><p>Not integrated. Import its actual source through Editor Mode, then define an approved integration plan.</p></div><div><Server size={18} /><strong>Science lab</strong><p>Not integrated. No unavailable Drive archive has been represented as readable or executable.</p></div><div><CheckCircle2 size={18} /><strong>Codex hosting repository</strong><p>Not configured. The exact repository URL is unknown, and no GitHub write has been performed.</p></div></div>
        <button className="button secondary" onClick={() => onNavigate('editor')}>Open source intake</button>
      </section>
    </div>
  )
}

function ConnectionResult({ result }: { result?: ConnectionTest }) {
  if (!result) return <p className="test-placeholder">Not tested in this browser session. A test initializes the actual MCP transport and requests its tool inventory.</p>
  return <div className={`connection-result ${result.ok ? 'success' : 'error'}`}><div><StatusBadge status={result.ok ? 'succeeded' : 'failed'} label={result.ok ? 'Discovery passed' : 'Discovery failed'} />{result.tool_count !== undefined && <strong>{result.tool_count} tools discovered</strong>}</div>{result.error && <InlineError message={result.error} />}{result.tools && <div className="tool-chips">{result.tools.map((tool) => <code key={tool}>{tool}</code>)}</div>}</div>
}
