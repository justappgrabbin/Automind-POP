export type View = 'overview' | 'projects' | 'editor' | 'plan' | 'runs' | 'artifacts' | 'settings'

export type PlanStatus = 'draft' | 'approved' | 'implementing' | 'needs_reapproval' | 'completed' | 'failed'
export type StepStatus = 'pending' | 'running' | 'verified' | 'failed' | 'blocked'

export interface Health {
  status: string
  service: string
  version: string
  automind_source_present: boolean
  model_configured: boolean
  drive_configured: boolean
  mcp_remote_url: string
}

export interface PlanStep {
  id: string
  title: string
  details: string
  verification: string
  status: StepStatus
  note?: string
}

export interface WorkPlan {
  version: number
  outcome: string
  definition_of_done: string[]
  steps: PlanStep[]
  status: PlanStatus
  created_at: string
  approved_at: string | null
  approved_by: string | null
}

export interface Project {
  id: string
  name: string
  goal: string
  created_at: string
  updated_at: string
  plan_status?: PlanStatus | 'unplanned'
  plan_version?: number | null
  plan?: WorkPlan | null
  source_integrations?: Array<{
    source_id: string
    source_name: string
    target_path: string
    integrated_at: string
    mode: string
    original_sha256_verified: boolean
  }>
}

export interface WorkspaceFile {
  path: string
  name: string
  size: number
  modified_at: string
  kind: string
}

export interface FileContent {
  path: string
  content: string
  sha256: string
}

export interface Revision {
  id: string
  created_at: string
}

export interface SourceInventory {
  file_count: number
  byte_count: number
  extensions: Record<string, number>
  entrypoints: string[]
  sha256: Record<string, string>
}

export interface SourceRecord {
  id: string
  name: string
  origin: string
  created_at: string
  integration_status: string
  inventory: SourceInventory
  integrations?: Array<{
    project_id: string
    target_path: string
    original_sha256_verified: boolean
  }>
}

export interface Job {
  id: string
  project_id: string
  command: string
  kind: 'shell' | 'build' | 'test' | 'media' | 'implement'
  timeout: number
  status: 'queued' | 'running' | 'succeeded' | 'failed' | 'stopped' | 'timed_out'
  created_at: string
  started_at: string | null
  finished_at: string | null
  exit_code: number | null
  pid?: number
  log?: string
  log_truncated?: boolean
}

export interface Artifact {
  path: string
  name: string
  size: number
  download_url: string
}

export interface BrowserResult {
  id: string
  project_id: string
  requested_url: string
  final_url: string
  http_status: number | null
  title: string
  body_excerpt: string
  console: Array<{ type: string; text: string }>
  page_errors: string[]
  failed_requests: Array<{ url: string; error: string }>
  screenshot: Artifact
  duration_ms: number
  passed: boolean
}

export interface Implementation {
  id: string
  project_id: string
  plan_version: number
  model: string
  status: string
  created_at: string
  started_at?: string
  finished_at: string | null
  summary?: string
  error?: string
  evidence_job_ids?: string[]
  actions: Array<Record<string, unknown>>
}

export interface Connections {
  local: {
    transport: string
    command: string
    args: string[]
    working_directory: string
    note: string
  }
  remote: {
    transport: string
    url: string
    authorization: string
    agent_token: string
    note: string
  }
  openapi: string
}

export interface ConnectionTest {
  mode: 'local' | 'remote'
  ok: boolean
  tool_count?: number
  tools?: string[]
  error?: string
  url?: string
}

export interface AutoMindStatus {
  source_present: boolean
  source_path: string
  core_import: boolean
  import_error: string | null
  connected_classes: string[]
  optional_runtime: Record<string, boolean>
  full_agent_ready: boolean
  model_base_url_configured: boolean
  model_name: string
  provenance: {
    repository?: string
    commit?: string
    license?: string
    preserved_files?: number
  }
  scope: string
}

export interface DriveStatus {
  configured: boolean
  authorized: boolean
  scope: string
  redirect_uri: string
  access: string
  verified: boolean
}

export interface DriveFile {
  id: string
  name: string
  mimeType: string
  size?: string
  modifiedTime?: string
  webViewLink?: string
}

export interface ApplicationRecipe {
  kind: 'static' | 'node'
  root_path: string
  entrypoint: string
  install_command: string | null
  build_command: string | null
  output_path: string
  package_manager: string | null
  framework: string
  warnings: string[]
}

export interface SemanticAddress {
  address: string
  fields: Record<string, string | number>
  field_order: string[]
  reading_dimension: 'movement' | 'evolution' | 'being' | 'design' | 'space'
  reading_order: string[]
  section_count: number
  sections: Array<{ name: string; fields: Array<{ name: string; value: string | number }> }>
  retained_field_count: number
  five_ws: Record<string, { dimension: string; role: string; reading_order: string[] }>
  space: { derived: boolean; contributing_dimensions: string[]; rule: string }
  binary_state?: number
  binary_before?: number
  binary_after?: number
  binary_bits?: string
  binary_bits_before?: string
  binary_bits_after?: string
  changing_lines?: number[]
  changing_line_mask?: number
  path?: string[]
  astronomical?: boolean
  origin?: string
  note?: string
  how?: string
  next_place?: string
  before_address?: string
  differences?: Array<{ field: string; from: string | number; to: string | number }>
}

export interface ApplicationRecord {
  id: string
  project_id: string
  name: string
  root_path: string
  recipe: ApplicationRecipe
  status: 'detected' | 'preparing' | 'starting' | 'running' | 'stopped' | 'failed'
  created_at: string
  updated_at: string
  started_at: string | null
  finished_at: string | null
  pid: number | null
  port: number | null
  preview_url: string | null
  build_job_id: string | null
  approved_plan_version: number | null
  error: string | null
  run_count: number
  semantic: SemanticAddress
  log?: string
  log_truncated?: boolean
}

export interface AddressingSchema {
  version: string
  field_order: string[]
  dimensions: string[]
  contributing_dimensions: string[]
  planets: string[]
  zodiac: string[]
  ranges: Record<string, { minimum: number; maximum: number }>
  sections: Array<{ name: string; fields: string[] }>
  reading_section_order: Record<string, number[]>
  gate_interval: string
  gate_interval_arcseconds: number
  how: string
  scope: string
}

export interface Capabilities {
  tools: Array<{
    type: string
    function: { name: string; description: string }
  }>
  execution: string
  browser: string
  applications?: string
  addressing?: string
  file_policy: string
  approval_policy: string
  model_policy: string
}

export interface ApiErrorShape {
  code?: string
  message?: string
  command?: string
}
