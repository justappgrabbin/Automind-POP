import { useCallback, useEffect, useState } from 'react'
import { Bot, Box, Check, ChevronDown, Download, Github, Pause, Play, Smartphone, Terminal } from 'lucide-react'
import type { Artifact, Mission, Step } from '@/types/operator'
import { operatorApi } from '@/lib/operator-api'
import { Modal, StatusBadge, formatBytes, formatTime } from './operator-ui'

const stepIcons = { command: Terminal, delegate: Bot, package: Box, github: Github, device_action: Smartphone }

function StepRow({ step, index, mission }: { step: Step; index: number; mission: Mission }) {
  const Icon = stepIcons[step.kind]
  const job = mission.jobs?.filter((item) => item.step_id === step.id).at(-1)
  return <div className="plan-step">
    <div className="plan-step-index">{String(index + 1).padStart(2, '0')}</div><Icon size={19} />
    <div className="plan-step-copy"><div><h3>{step.title}</h3><span className={`risk-tag risk-${step.risk}`}>{step.risk}</span></div><p>{step.kind}{step.command?.length ? ` · ${step.command.join(' ')}` : step.task ? ` · ${step.task}` : ''}</p>{job && <span className={`job-state job-${job.status}`}>{job.status} {job.returncode !== null ? `· exit ${job.returncode}` : ''}</span>}</div>
  </div>
}

interface Props {
  initial: Mission
  artifacts: Artifact[]
  busy: boolean
  onClose: () => void
  onAction: (mission: Mission, action: 'approve' | 'start' | 'stop') => void
  onDownload: (id: string, name: string) => void
}

export default function MissionDialog({ initial, artifacts, busy, onClose, onAction, onDownload }: Props) {
  const [mission, setMission] = useState(initial)
  const refresh = useCallback(() => operatorApi.mission(initial.id).then(setMission).catch(() => undefined), [initial.id])
  useEffect(() => {
    refresh()
    const interval = window.setInterval(refresh, 2000)
    return () => window.clearInterval(interval)
  }, [refresh])
  const ownedArtifacts = artifacts.filter((item) => item.mission_id === mission.id)
  return <Modal title="Mission contract" subtitle={`${mission.id} · VERSION ${mission.version}`} onClose={onClose} wide>
    <div className="mission-dialog-status"><StatusBadge status={mission.status} /><span className="mono">SHA {mission.plan_sha256}</span></div>
    <h3 className="mission-objective">{mission.objective}</h3>
    <div className="approval-explainer"><Check size={18} /><p>Approval binds this objective, every ordered step, command, provider route, and repository destination to the hash above. Material revision returns it to draft.</p></div>
    <section className="plan-section"><span className="eyebrow">ORDERED PLAN · {mission.steps.length} STEPS</span>{mission.steps.map((step, index) => <StepRow key={step.id} step={step} index={index} mission={mission} />)}</section>
    <div className="mission-actions">
      {['draft', 'failed', 'completed'].includes(mission.status) && <button className="primary-button" disabled={busy} onClick={() => onAction(mission, 'approve')}><Check size={17} />{mission.status === 'draft' ? 'Approve exact plan' : 'Approve a fresh run'}</button>}
      {['approved', 'paused'].includes(mission.status) && <button className="primary-button" disabled={busy} onClick={() => onAction(mission, 'start')}><Play size={17} />{mission.status === 'paused' ? 'Resume execution' : 'Start autonomous execution'}</button>}
      {mission.status === 'running' && <button className="danger-button" disabled={busy} onClick={() => onAction(mission, 'stop')}><Pause size={17} />Stop after this process</button>}
      {mission.status === 'awaiting_device' && <p className="waiting-device"><Smartphone size={17} />Waiting for the authorized Android action or its expiry.</p>}
    </div>
    {ownedArtifacts.length > 0 && <section className="dialog-artifacts"><span className="eyebrow">MISSION ARTIFACTS</span>{ownedArtifacts.map((artifact) => <button key={artifact.id} onClick={() => onDownload(artifact.id, artifact.name)}><Box size={17} /><span>{artifact.name}<small>{formatBytes(artifact.size)}</small></span><Download size={17} /></button>)}</section>}
    {mission.jobs && mission.jobs.length > 0 && <section className="job-logs"><span className="eyebrow">EXECUTION EVIDENCE</span>{mission.jobs.slice().reverse().map((job) => <details key={job.id} open={job.status === 'failed'}><summary><span><ChevronDown size={16} />{job.step_id}</span><span className={`job-state job-${job.status}`}>{job.status}</span><time>{formatTime(job.started_at)}</time></summary><div className="log-output">{job.stdout && <pre>{job.stdout}</pre>}{job.stderr && <pre className="stderr">{job.stderr}</pre>}{Object.keys(job.evidence).length > 0 && <pre>{JSON.stringify(job.evidence, null, 2)}</pre>}</div></details>)}</section>}
  </Modal>
}
