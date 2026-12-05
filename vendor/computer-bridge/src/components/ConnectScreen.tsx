import { useState, type FormEvent } from 'react'
import { ArrowRight, Eye, EyeOff, KeyRound, LoaderCircle, Server } from 'lucide-react'
import { useComputer } from '@/context/ComputerContext'
import { BrandMark } from './Brand'
import { InlineError } from './Common'

export default function ConnectScreen() {
  const { connect, connecting, connectionError } = useComputer()
  const [baseUrl, setBaseUrl] = useState(() => import.meta.env.VITE_COMPUTER_URL || '')
  const [token, setToken] = useState('')
  const [showToken, setShowToken] = useState(false)
  const [localError, setLocalError] = useState('')

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setLocalError('')
    if (!token.trim()) {
      setLocalError('Enter the owner token from the computer’s secrets directory.')
      return
    }
    try {
      await connect({ baseUrl, token: token.trim() })
    } catch {
      // The provider retains the exact connection or API error for display.
    }
  }

  return (
    <main className="connect-screen">
      <section className="connect-intro">
        <div className="brand-lockup large"><BrandMark size={46} /><span>AUTOMIND<br />PERSONAL COMPUTER</span></div>
        <div className="connect-index">OWNER CONSOLE / 00</div>
        <h1>One computer.<br /><em>Every agent.</em></h1>
        <p>A persistent Linux workspace where your AI systems can plan, edit, execute, verify, and hand back real files.</p>
        <div className="connect-principles">
          <span>01 / Owner-approved work</span>
          <span>02 / Real execution evidence</span>
          <span>03 / Originals preserved</span>
        </div>
      </section>
      <section className="connect-panel">
        <div className="connect-panel-heading">
          <Server size={21} />
          <div><h2>Connect to your computer</h2><p>Use the owner credential, not the agent token.</p></div>
        </div>
        {connecting && !token ? (
          <div className="connection-loading"><LoaderCircle className="spin" size={24} /><span>Restoring the saved connection…</span></div>
        ) : (
          <form onSubmit={submit} className="stack-form">
            <label className="field-label">Computer API URL
              <input value={baseUrl} onChange={(event) => setBaseUrl(event.target.value)} placeholder="Same origin, or https://computer.example.com" autoComplete="url" />
              <small>Leave blank when this dashboard and the API share an origin.</small>
            </label>
            <label className="field-label">Owner token
              <div className="input-with-action">
                <KeyRound size={16} />
                <input type={showToken ? 'text' : 'password'} value={token} onChange={(event) => setToken(event.target.value)} placeholder="COMPUTER_TOKEN" autoComplete="current-password" autoFocus />
                <button type="button" className="icon-button" onClick={() => setShowToken((value) => !value)} aria-label={showToken ? 'Hide owner token' : 'Show owner token'}>{showToken ? <EyeOff size={17} /> : <Eye size={17} />}</button>
              </div>
              <small>Found at COMPUTER_DATA_DIR/secrets/.admin-token unless explicitly configured.</small>
            </label>
            <InlineError message={localError || connectionError} />
            <button className="button primary wide" type="submit" disabled={connecting}>{connecting ? <LoaderCircle className="spin" size={17} /> : <ArrowRight size={17} />}{connecting ? 'Checking connection…' : 'Open mission control'}</button>
          </form>
        )}
        <p className="security-note">The owner token is stored in this browser’s local storage for reconnection. Disconnect on shared devices. All credentials stay between this dashboard and your computer.</p>
      </section>
    </main>
  )
}
