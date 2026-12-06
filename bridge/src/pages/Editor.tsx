import { useState } from 'react'
import { AppWindow, Cloud, Code2, FolderInput, Orbit } from 'lucide-react'
import { PageHeader, ProjectPicker } from '@/components/Common'
import WorkspaceEditor from '@/components/WorkspaceEditor'
import SourceVault from '@/components/SourceVault'
import DriveIntake from '@/components/DriveIntake'
import ApplicationRunner from '@/components/ApplicationRunner'
import StateSpace from '@/components/StateSpace'
import { useComputer } from '@/context/ComputerContext'

type EditorTab = 'workspace' | 'sources' | 'applications' | 'state-space' | 'drive'

export default function Editor() {
  const [tab, setTab] = useState<EditorTab>('workspace')
  const { sources } = useComputer()
  return (
    <div className="page editor-page">
      <PageHeader eyebrow="EDITOR MODE / SOURCE TO RUNNING SYSTEM" title="Bring source in. Keep originals intact." description="Edit working copies, preserve incoming source, run approved applications with interactive previews, address complete semantic coordinates, or import from an explicitly authorized Drive account." actions={<ProjectPicker />} />
      <div className="segmented-tabs" role="tablist" aria-label="Editor modes">
        <button role="tab" aria-selected={tab === 'workspace'} className={tab === 'workspace' ? 'active' : ''} onClick={() => setTab('workspace')}><Code2 size={16} /><span>Working copy</span><small>Edit + revisions</small></button>
        <button role="tab" aria-selected={tab === 'sources'} className={tab === 'sources' ? 'active' : ''} onClick={() => setTab('sources')}><FolderInput size={16} /><span>Source vault</span><small>{sources.length} preserved</small></button>
        <button role="tab" aria-selected={tab === 'applications'} className={tab === 'applications' ? 'active' : ''} onClick={() => setTab('applications')}><AppWindow size={16} /><span>Applications</span><small>Build + live preview</small></button>
        <button role="tab" aria-selected={tab === 'state-space'} className={tab === 'state-space' ? 'active' : ''} onClick={() => setTab('state-space')}><Orbit size={16} /><span>State space</span><small>Address + transition</small></button>
        <button role="tab" aria-selected={tab === 'drive'} className={tab === 'drive' ? 'active' : ''} onClick={() => setTab('drive')}><Cloud size={16} /><span>Google Drive</span><small>Read-only intake</small></button>
      </div>
      {tab === 'workspace' && <WorkspaceEditor />}
      {tab === 'sources' && <SourceVault />}
      {tab === 'applications' && <ApplicationRunner />}
      {tab === 'state-space' && <StateSpace />}
      {tab === 'drive' && <DriveIntake />}
    </div>
  )
}
