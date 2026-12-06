import { useEffect, useState } from 'react'
import { z } from 'zod'
import { ArrowDown, ArrowUp, Bot, Check, ChevronDown, CirclePlus, LockKeyhole, Play, Save, ShieldCheck, Trash2, X } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, EmptyState, InlineError, PageHeader, ProjectPicker, StatusBadge, formatTime } from '@/components/Common'
import type { Implementation, PlanStep, StepStatus, WorkPlan } from '@/types'

const resonanceDraft = z.object({
  format: z.literal('automind-resonance-draft/v1'),
  outcome: z.string().trim().min(1).max(12000),
  definition_of_done: z.array(z.string().trim().min(1).max(1000).regex(/^[^\r\n]+$/)).min(1).max(30),
  step: z.object({
    title: z.string().trim().min(1).max(240),
    details: z.string().max(12000),
    verification: z.string().trim().min(1).max(4000),
  }),
})

function blankPlan(): WorkPlan {
  return {
    version: 1,
    outcome: '',
    definition_of_done: [''],
    steps: [{ id: 'step-1', title: '', details: '', verification: '', status: 'pending' }],
    status: 'draft', created_at: '', approved_at: null, approved_by: null,
  }
}

export default function Plan() {
  const { selectedProject } = useComputer()
  if (!selectedProject) return <div className="page"><PageHeader eyebrow="OWNER APPROVAL" title="Plan before execution." description="Select a persistent project to define its work order." /><EmptyState title="No project selected" detail="Create or select a project first." /></div>
  return <PlanEditor key={selectedProject.id} />
}

function PlanEditor() {
  const { api, selectedProject, health, implementations, refresh, flash } = useComputer()
  const [plan, setPlan] = useState<WorkPlan>(() => selectedProject?.plan ? structuredClone(selectedProject.plan) : blankPlan())
  const [doneText, setDoneText] = useState(() => (selectedProject?.plan?.definition_of_done || ['']).join('\n'))
  const [importedDraft, setImportedDraft] = useState(false)
  const [importing, setImporting] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [confirmApproval, setConfirmApproval] = useState(false)
  const [activeImplementation, setActiveImplementation] = useState<string | null>(null)
  const projectRuns = implementations.filter((item) => item.project_id === selectedProject?.id)
  const implementing = plan.status === 'implementing'

  useEffect(() => {
    if (!projectRuns.some((run) => ['queued', 'running'].includes(run.status))) return
    const timer = window.setInterval(() => refresh().catch(() => undefined), 3500)
    return () => window.clearInterval(timer)
  }, [projectRuns, refresh])

  const updateStep = (id: string, patch: Partial<PlanStep>) => {
    setPlan((current) => ({ ...current, steps: current.steps.map((step) => step.id === id ? { ...step, ...patch } : step) }))
  }

  const moveStep = (index: number, direction: -1 | 1) => {
    setPlan((current) => {
      const steps = [...current.steps]
      const destination = index + direction
      if (destination < 0 || destination >= steps.length) return current
      ;[steps[index], steps[destination]] = [steps[destination], steps[index]]
      return { ...current, steps }
    })
  }

  const save = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    const payload = { ...plan, definition_of_done: doneText.split('\n').map((item) => item.trim()).filter(Boolean) }
    try {
      const saved = await api.put<WorkPlan>(`/api/v1/projects/${selectedProject.id}/plan`, payload)
      setPlan(saved)
      setImportedDraft(false)
      setDoneText(saved.definition_of_done.join('\n'))
      await refresh()
      setConfirmApproval(false)
      flash(`Saved plan v${saved.version}; prior approval is no longer valid`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  const approve = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    try {
      const approved = await api.post<WorkPlan>(`/api/v1/projects/${selectedProject.id}/plan/approve?expected_version=${plan.version}`)
      setPlan(approved)
      await refresh()
      setConfirmApproval(false)
      flash(`Plan v${approved.version} approved by the owner`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  const startImplementation = async () => {
    if (!api || !selectedProject) return
    setBusy(true)
    setError('')
    try {
      const run = await api.post<Implementation>('/api/v1/implementations', { project_id: selectedProject.id, expected_plan_version: plan.version })
      setActiveImplementation(run.id)
      await refresh()
      flash(`Autonomous implementation ${run.id} started with the configured model`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setBusy(false)
    }
  }

  const recordStep = async (stepId: string, status: StepStatus, note: string) => {
    if (!api || !selectedProject) return
    setError('')
    try {
      const updated = await api.post<WorkPlan>(`/api/v1/projects/${selectedProject.id}/plan/steps/${stepId}`, { status, note })
      setPlan(updated)
      await refresh()
      flash(`${stepId} recorded as ${status}`, 'success')
    } catch (reason) {
      setError(errorText(reason))
    }
  }

  const canImport = !selectedProject?.plan && !importedDraft &&
    !plan.outcome.trim() && !doneText.trim() && plan.steps.length === 1 &&
    !plan.steps[0].title.trim() && !plan.steps[0].details.trim() && !plan.steps[0].verification.trim()

  const importResonanceDraft = async (file: File) => {
    setImporting(true)
    setError('')
    try {
      if (file.size > 256 * 1024) throw new Error('The Resonance draft exceeds 256 KB.')
      const draft = resonanceDraft.safeParse(JSON.parse(await file.text()))
      if (!draft.success) throw new Error('Choose a valid Resonance plan draft JSON file.')
      const { outcome, definition_of_done, step } = draft.data
      setPlan({ ...blankPlan(), outcome, definition_of_done, steps: [{ ...step, id: 'step-1', status: 'pending' }] })
      setDoneText(definition_of_done.join('\n'))
      setConfirmApproval(false)
      setImportedDraft(true)
      flash('Resonance draft loaded. Review and save it before approving.', 'success')
    } catch (reason) {
      setError(errorText(reason))
    } finally {
      setImporting(false)
    }
  }

  const valid = plan.outcome.trim() && doneText.split('\n').some((line) => line.trim()) && plan.steps.length > 0 && plan.steps.every((step) => step.title.trim() && step.verification.trim())
  const approvable = plan.status === 'draft' || plan.status === 'needs_reapproval'

  return (
    <div className="page plan-page">
      <PageHeader eyebrow="BOUNDED AUTONOMY / OWNER APPROVAL" title="Review the work before it runs." description="Saving any edit creates a new draft version. Approval applies only to the exact outcome and steps shown here." actions={<ProjectPicker />} />
      <div className="plan-status-bar"><div><span>PLAN VERSION</span><strong>v{plan.version}</strong></div><StatusBadge status={plan.status} /><div><span>APPROVED BY</span><strong>{plan.approved_by || 'Not approved'}</strong></div><div><span>APPROVED AT</span><strong>{formatTime(plan.approved_at)}</strong></div></div>
      {plan.status === 'needs_reapproval' && <div className="inline-message warning"><LockKeyhole size={17} />The coding engine requested a scope change. Review and save a new version before approving again.</div>}
      {implementing && <div className="inline-message warning"><Bot size={17} />Implementation is running against this approved version. Plan editing is locked until it finishes.</div>}
      <InlineError message={error} />

      <fieldset disabled={implementing || importing} className="plan-fieldset">
        <section className="panel plan-outcome">
          <div className="section-heading"><div><span className="section-index">01</span><h2>End game</h2></div><ShieldCheck size={18} /></div>
          {canImport && <label className="field-label">Import a Resonance plan draft<input type="file" accept=".json,application/json" onChange={(event) => {
            const file = event.currentTarget.files?.[0]
            event.currentTarget.value = ''
            if (file) void importResonanceDraft(file)
          }} /></label>}
          <label className="field-label">Intended outcome<textarea rows={4} value={plan.outcome} onChange={(event) => setPlan({ ...plan, outcome: event.target.value })} placeholder="Describe the concrete, testable result—not a vague direction." /></label>
          <label className="field-label">Definition of done <span className="label-hint">one condition per line</span><textarea rows={4} value={doneText} onChange={(event) => setDoneText(event.target.value)} placeholder={'Production build succeeds\nBrowser check has no page errors\nZIP artifact downloads'} /></label>
        </section>

        <section className="plan-steps-section">
          <div className="section-heading"><div><span className="section-index">02</span><h2>Ordered implementation steps</h2></div><button className="button secondary compact" onClick={() => setPlan((current) => ({ ...current, steps: [...current.steps, { id: `step-${Date.now()}`, title: '', details: '', verification: '', status: 'pending' }] }))}><CirclePlus size={15} />Add step</button></div>
          <div className="plan-step-list">
            {plan.steps.map((step, index) => <article className="panel plan-step" key={step.id}>
              <div className="step-order"><span>{String(index + 1).padStart(2, '0')}</span><StatusBadge status={step.status} /></div>
              <div className="step-fields">
                <label className="field-label">Step title<input value={step.title} onChange={(event) => updateStep(step.id, { title: event.target.value })} placeholder="Create the application shell" /></label>
                <label className="field-label">Implementation details<textarea rows={2} value={step.details} onChange={(event) => updateStep(step.id, { details: event.target.value })} placeholder="Files to preserve, components to add, constraints to respect…" /></label>
                <label className="field-label">Verification expectation<textarea rows={2} value={step.verification} onChange={(event) => updateStep(step.id, { verification: event.target.value })} placeholder="The exact command, browser observation, or artifact that proves this step." /></label>
                {['approved', 'implementing'].includes(plan.status) && <div className="step-evidence-control"><select aria-label={`Status for ${step.title || step.id}`} value={step.status} onChange={(event) => updateStep(step.id, { status: event.target.value as StepStatus })}>{['pending', 'running', 'verified', 'failed', 'blocked'].map((status) => <option key={status}>{status}</option>)}</select><input aria-label={`Evidence note for ${step.title || step.id}`} value={step.note || ''} onChange={(event) => updateStep(step.id, { note: event.target.value })} placeholder="Evidence job ID or observed result" /><button className="button ghost compact" onClick={() => recordStep(step.id, step.status, step.note || '')}><Check size={14} />Record state</button></div>}
              </div>
              <div className="step-reorder"><button className="icon-button" disabled={index === 0} onClick={() => moveStep(index, -1)} aria-label="Move step up"><ArrowUp size={15} /></button><button className="icon-button" disabled={index === plan.steps.length - 1} onClick={() => moveStep(index, 1)} aria-label="Move step down"><ArrowDown size={15} /></button><button className="icon-button danger-text" disabled={plan.steps.length === 1} onClick={() => setPlan((current) => ({ ...current, steps: current.steps.filter((item) => item.id !== step.id) }))} aria-label="Remove step"><Trash2 size={15} /></button></div>
            </article>)}
          </div>
        </section>
      </fieldset>

      <section className="panel approval-panel">
        <div><span className="section-index">03 / OWNER GATE</span><h2>{approvable ? 'Save, review, then approve.' : plan.status === 'approved' ? 'This version is approved.' : 'Current plan state'}</h2><p>{approvable ? 'Approval permits autonomous implementation inside this outcome. It does not permit silent scope changes or risky external commands.' : plan.status === 'approved' ? 'The system may now implement adaptively, but completion still requires successful execution evidence and every step verified.' : 'The current state is shown above. Save edits as a new draft if changes are required.'}</p></div>
        <div className="approval-actions"><BusyButton busy={busy} className="button secondary" onClick={save} disabled={!valid || implementing}><Save size={16} />Save as new draft</BusyButton>{approvable && <BusyButton busy={busy} onClick={() => setConfirmApproval(true)} disabled={!valid || importedDraft}><ShieldCheck size={16} />Review approval</BusyButton>}{plan.status === 'approved' && <BusyButton busy={busy} onClick={startImplementation} disabled={!health?.model_configured}><Play size={16} />Start autonomous implementation</BusyButton>}</div>
        {plan.status === 'approved' && !health?.model_configured && <p className="security-note">MODEL_BASE_URL is not configured, so autonomous implementation cannot start. Manual Editor Mode and execution remain available; no model run is claimed.</p>}
        {confirmApproval && <div className="approval-confirmation"><div><LockKeyhole size={20} /><div><strong>Approve plan v{plan.version} exactly as saved?</strong><p>{plan.outcome}</p><small>{plan.steps.length} ordered steps · {plan.definition_of_done.length} completion conditions · Owner approval only</small></div></div><div className="inline-actions"><button className="button ghost" onClick={() => setConfirmApproval(false)}><X size={15} />Cancel</button><BusyButton busy={busy} onClick={approve}><ShieldCheck size={15} />Approve version {plan.version}</BusyButton></div></div>}
      </section>

      <section className="implementation-section">
        <div className="section-heading"><div><span className="section-index">04</span><h2>Implementation runs</h2></div><span className="list-caption">{projectRuns.length} RECORDS</span></div>
        {projectRuns.length ? projectRuns.map((run) => <details className="panel implementation-record" key={run.id} open={activeImplementation === run.id}><summary><Bot size={16} /><div><strong>{run.model} / plan v{run.plan_version}</strong><small>{run.id} · {formatTime(run.created_at)}</small></div><StatusBadge status={run.status} /><ChevronDown size={15} /></summary><div className="implementation-body">{run.summary && <p>{run.summary}</p>}{run.error && <InlineError message={run.error} />}{run.evidence_job_ids && <p>Evidence jobs: <code>{run.evidence_job_ids.join(', ')}</code></p>}<div className="action-ledger">{run.actions.length ? run.actions.map((action, index) => <div key={index}><span>{String(index + 1).padStart(2, '0')}</span><code>{String(action.tool)}</code><small>{String(action.result_id || action.status || action.reason || '')}</small></div>) : <p className="muted-copy">No tool actions recorded yet.</p>}</div></div></details>) : <EmptyState title="No autonomous implementation runs" detail="A configured local model and a newly owner-approved plan are required before this engine can run." />}
      </section>
    </div>
  )
}
