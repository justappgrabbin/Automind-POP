import type { Mission, OperatorState, Step } from '@/types/operator'

const TOKEN_KEY = 'automind.owner.token'

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

export const operatorApi = {
  get token() {
    return localStorage.getItem(TOKEN_KEY) || ''
  },
  set token(value: string) {
    if (value) localStorage.setItem(TOKEN_KEY, value)
    else localStorage.removeItem(TOKEN_KEY)
  },
  async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers = new Headers(options.headers)
    headers.set('X-AutoMind-Token', this.token)
    if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json')
    }
    // Relative to this page, so the Operator works at / or mounted at /operator/ inside AutoMind.
    const response = await fetch(new URL(path.replace(/^\//, ''), document.baseURI), { ...options, headers })
    if (!response.ok) {
      let message = `Request failed (${response.status})`
      try {
        const body = await response.json()
        message = body.detail || message
      } catch { /* response was not JSON */ }
      if (response.status === 401) window.dispatchEvent(new Event('automind-unauthorized'))
      throw new ApiError(message, response.status)
    }
    return response.json()
  },
  state() {
    return this.request<OperatorState>('/api/state')
  },
  session() {
    return this.request<{ role: string }>('/api/session')
  },
  mission(id: string) {
    return this.request<Mission>(`/api/missions/${id}`)
  },
  createMission(objective: string, steps: Partial<Step>[] = []) {
    return this.request<Mission>('/api/missions', { method: 'POST', body: JSON.stringify({ objective, steps }) })
  },
  approve(mission: Mission) {
    return this.request<Mission>(`/api/missions/${mission.id}/approve`, { method: 'POST', body: JSON.stringify({ plan_sha256: mission.plan_sha256 }) })
  },
  start(id: string) {
    return this.request<{ started: boolean }>(`/api/missions/${id}/start`, { method: 'POST' })
  },
  stop(id: string) {
    return this.request<{ stopped: boolean }>(`/api/missions/${id}/stop`, { method: 'POST' })
  },
  upload(id: string, file: File, zip = false) {
    const body = new FormData()
    body.append('file', file)
    return this.request<{ uploaded: boolean }>(`/api/missions/${id}/${zip ? 'upload-zip' : 'upload'}`, { method: 'POST', body })
  },
  assemble(id: string) {
    return this.request<Mission>(`/api/missions/${id}/assemble`, { method: 'POST' })
  },
  acceptRecommendation(id: string) {
    return this.request<{ mission?: Mission; upload_required?: boolean }>(`/api/recommendations/${id}/accept`, { method: 'POST' })
  },
  dismissRecommendation(id: string) {
    return this.request<{ dismissed: boolean }>(`/api/recommendations/${id}/dismiss`, { method: 'POST' })
  },
  setObservationPaused(paused: boolean) {
    return this.request<{ paused: boolean }>('/api/observation-mode', { method: 'POST', body: JSON.stringify({ paused }) })
  },
  testProvider(provider: string) {
    return this.request<{ ok: boolean; text: string }>('/api/providers/test', { method: 'POST', body: JSON.stringify({ provider }) })
  },
  stageUpdate(version: string, source_url: string, sha256: string) {
    return this.request('/api/updates/stage', { method: 'POST', body: JSON.stringify({ version, source_url, sha256 }) })
  },
  updateAction(id: string, action: 'approve' | 'apply') {
    return this.request(`/api/updates/${id}/${action}`, { method: 'POST' })
  },
  async downloadArtifact(id: string, name: string) {
    const response = await fetch(`/api/artifacts/${id}/download`, { headers: { 'X-AutoMind-Token': this.token } })
    if (!response.ok) throw new ApiError('Artifact download failed', response.status)
    const url = URL.createObjectURL(await response.blob())
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = name
    anchor.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  },
  async screenshotUrl(id: string) {
    const response = await fetch(`/api/observations/${id}/screenshot`, { headers: { 'X-AutoMind-Token': this.token } })
    if (!response.ok) throw new ApiError('Screenshot unavailable', response.status)
    return URL.createObjectURL(await response.blob())
  },
}
