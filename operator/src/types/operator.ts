export type MissionStatus = 'draft' | 'approved' | 'running' | 'paused' | 'awaiting_device' | 'completed' | 'failed'

export interface Step {
  id: string
  title: string
  kind: 'command' | 'delegate' | 'package' | 'github' | 'device_action'
  command: string[]
  cwd?: string
  task?: string
  provider?: string
  capability?: string
  timeout?: number
  risk: 'normal' | 'sensitive' | 'critical'
  config?: Record<string, unknown>
}

export interface Job {
  id: string
  step_id: string
  status: string
  command: string[] | null
  returncode: number | null
  stdout: string
  stderr: string
  evidence: Record<string, unknown>
  started_at: string | null
  finished_at: string | null
}

export interface Mission {
  id: string
  objective: string
  steps: Step[]
  plan_sha256: string
  version: number
  status: MissionStatus
  approved_by: string | null
  approved_at: string | null
  created_at: string
  updated_at: string
  jobs?: Job[]
}

export interface Recommendation {
  id: string
  kind: string
  title: string
  detail: string
  observation_id: string | null
  mission_id: string | null
  status: 'open' | 'accepted' | 'dismissed'
  action: Record<string, string>
  created_at: string
}

export interface Observation {
  id: string
  device_id: string
  kind: string
  package_name: string
  text: string
  metadata: Record<string, unknown>
  has_screenshot: boolean
  created_at: string
}

export interface Provider {
  name: string
  label: string
  model: string
  configured: boolean
  credential: string
  strengths: string[]
}

export interface UpdateRelease {
  id: string
  version: string
  source_url: string
  sha256: string
  status: 'pending_approval' | 'approved' | 'applied'
  files: string[]
  created_at: string
  restart_required?: boolean
}

export interface Artifact {
  id: string
  mission_id: string | null
  name: string
  mime: string
  sha256: string
  size: number
  created_at: string
}

export interface OperatorState {
  version: string
  missions: Mission[]
  recommendations: Recommendation[]
  observations: Observation[]
  providers: Provider[]
  updates: UpdateRelease[]
  artifacts: Artifact[]
  observation_paused: boolean
  excluded_packages: string[]
  automind_adapter: string
  audit: { valid: boolean; entries: number; head?: string }
}
