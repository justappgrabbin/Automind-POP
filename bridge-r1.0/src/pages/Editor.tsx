import { useState } from 'react'
import { Cloud, Code2, FolderInput } from 'lucide-react'
import { PageHeader, ProjectPicker } from '@/components/Common'
import WorkspaceEditor from '@/components/WorkspaceEditor'
import SourceVault from '@/components/SourceVault'
import DriveIntake from '@/components/DriveIntake'
import { useComputer } from '@/context/ComputerContext'

type EditorTab = 'workspace' | 'sources' | 'drive'

export default function Editor() {
  const [tab, setTab] = useState<EditorTab>('workspace')
  const { sources } = useComputer()
  return (
    <div className="page editor-page">
      <PageHeader eyebrow="EDITOR MODE / SOURCE TO WORKING COPY" title="Bring source in. Keep originals intact." description="Inspect and edit real workspace files, preserve incoming source with provenance, or import from an explicitly authorized Drive account." actions={<ProjectPicker />} />
      <div className="segmented-tabs" role="tablist" aria-label="Editor modes">
        <button role="tab" aria-selected={tab === 'workspace'} className={tab === 'workspace' ? 'active' : ''} onClick={() => setTab('workspace')}><Code2 size={16} /><span>Working copy</span><small>Edit + revisions</small></button>
        <button role="tab" aria-selected={tab === 'sources'} className={tab === 'sources' ? 'active' : ''} onClick={() => setTab('sources')}><FolderInput size={16} /><span>Source vault</span><small>{sources.length} preserved</small></button>
        <button role="tab" aria-selected={tab === 'drive'} className={tab === 'drive' ? 'active' : ''} onClick={() => setTab('drive')}><Cloud size={16} /><span>Google Drive</span><small>Read-only intake</small></button>
      </div>
      {tab === 'workspace' && <WorkspaceEditor />}
      {tab === 'sources' && <SourceVault />}
      {tab === 'drive' && <DriveIntake />}
    </div>
  )
}
