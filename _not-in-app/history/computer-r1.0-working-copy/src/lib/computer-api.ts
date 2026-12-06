import type { ApiErrorShape } from '@/types'

export class ApiError extends Error {
  status: number
  detail: string | ApiErrorShape

  constructor(status: number, detail: string | ApiErrorShape) {
    super(typeof detail === 'string' ? detail : detail.message || 'Request failed')
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
  }
}

export interface ConnectionCredentials {
  baseUrl: string
  token: string
}

const STORAGE_KEY = 'automind-computer-connection-v1'

export function normalizeBaseUrl(value: string) {
  return value.trim().replace(/\/+$/, '')
}

export function loadCredentials(): ConnectionCredentials | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const parsed = JSON.parse(raw) as ConnectionCredentials
    if (typeof parsed.token !== 'string' || typeof parsed.baseUrl !== 'string') return null
    return { baseUrl: normalizeBaseUrl(parsed.baseUrl), token: parsed.token }
  } catch {
    return null
  }
}

export function saveCredentials(credentials: ConnectionCredentials) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(credentials))
}

export function clearCredentials() {
  localStorage.removeItem(STORAGE_KEY)
}

export class ComputerApi {
  readonly baseUrl: string
  private readonly token: string

  constructor(credentials: ConnectionCredentials) {
    this.baseUrl = normalizeBaseUrl(credentials.baseUrl)
    this.token = credentials.token
  }

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const headers = new Headers(init.headers)
    headers.set('Authorization', `Bearer ${this.token}`)
    if (init.body && !(init.body instanceof FormData) && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json')
    }
    let response: Response
    try {
      response = await fetch(`${this.baseUrl}${path}`, { ...init, headers })
    } catch (error) {
      throw new ApiError(0, error instanceof Error ? `Cannot reach the computer: ${error.message}` : 'Cannot reach the computer')
    }
    if (!response.ok) {
      let detail: string | ApiErrorShape = `Request failed with HTTP ${response.status}`
      const text = await response.text()
      if (text) {
        try {
          const payload = JSON.parse(text)
          detail = payload.detail ?? payload.message ?? detail
        } catch {
          detail = text.slice(0, 1000)
        }
      }
      throw new ApiError(response.status, detail)
    }
    if (response.status === 204) return undefined as T
    return response.json() as Promise<T>
  }

  get<T>(path: string) {
    return this.request<T>(path)
  }

  post<T>(path: string, body?: unknown) {
    return this.request<T>(path, { method: 'POST', body: body === undefined ? undefined : JSON.stringify(body) })
  }

  put<T>(path: string, body: unknown) {
    return this.request<T>(path, { method: 'PUT', body: JSON.stringify(body) })
  }

  patch<T>(path: string, body: unknown) {
    return this.request<T>(path, { method: 'PATCH', body: JSON.stringify(body) })
  }

  delete<T>(path: string) {
    return this.request<T>(path, { method: 'DELETE' })
  }

  upload<T>(path: string, form: FormData) {
    return this.request<T>(path, { method: 'POST', body: form })
  }

  async blob(path: string) {
    const response = await fetch(`${this.baseUrl}${path}`, {
      headers: { Authorization: `Bearer ${this.token}` },
    })
    if (!response.ok) throw new ApiError(response.status, `Download failed with HTTP ${response.status}`)
    return response.blob()
  }

  async download(path: string, filename: string) {
    const blob = await this.blob(path)
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = filename
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  }
}
