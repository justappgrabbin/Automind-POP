import { ArrowRight, Plus, ScrollText } from 'lucide-react'
import { useState } from 'react'
import type { Mission } from '@/types/operator'
import { EmptyState, StatusBadge } from '@/components/operator-ui'

export default function MissionsPage({ missions, onMission, onNew }: { missions: Mission[]; onMission: (mission: Mission) => void; onNew: () => void }) {
  const [filter, setFilter] = useState('all')
  const filtered = missions.filter((mission) => filter === 'all' || (filter === 'attention' ? ['draft', 'failed'].includes(mission.status) : filter === 'active' ? ['approved', 'running', 'awaiting_device', 'paused'].includes(mission.status) : mission.status === 'completed'))
  return <div className="page missions-page">
    <div className="page-title"><div><span className="eyebrow">EXECUTION CONTRACTS</span><h1>Missions</h1><p>Every objective keeps its exact approved plan and evidence.</p></div><button className="icon-button accent" onClick={onNew} aria-label="Create mission"><Plus size={21} /></button></div>
    <div className="segmented-control" role="tablist" aria-label="Mission filters">{['all', 'attention', 'active', 'completed'].map((item) => <button key={item} role="tab" aria-selected={filter === item} className={filter === item ? 'active' : ''} onClick={() => setFilter(item)}>{item}</button>)}</div>
    {filtered.length ? <div className="mission-list">{filtered.map((mission) => <button className="mission-row" key={mission.id} onClick={() => onMission(mission)}>
      <div className="mission-row-top"><StatusBadge status={mission.status} /><span className="mono">v{mission.version}</span></div>
      <h3>{mission.objective}</h3>
      <div className="mission-row-foot"><span>{mission.steps.length} steps · {mission.plan_sha256.slice(0, 10)}</span><ArrowRight size={17} /></div>
    </button>)}</div> : <EmptyState icon={<ScrollText size={25} />} title="No missions in this view" detail="Create an execution contract or change the filter to see earlier work." action={<button className="secondary-button" onClick={onNew}><Plus size={17} />New mission</button>} />}
  </div>
}
