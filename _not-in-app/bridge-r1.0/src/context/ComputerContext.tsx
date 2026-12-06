import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { ApiError, clearCredentials, ComputerApi, loadCredentials, saveCredentials, type ConnectionCredentials } from '@/lib/computer-api'
import type { AutoMindStatus, Capabilities, Connections, DriveStatus, Health, Implementation, Job, Project, SourceRecord } from '@/types'

interface Notice {
  message: string
  tone: 'success' | 'error' | 'info'
  id: number
}

interface ComputerContextValue {
  api: ComputerApi | null
  credentials: ConnectionCredentials | null
  connecting: boolean
  connected: boolean
  connectionError: string
  health: Health | null
  projects: Project[]
  selectedProject: Project | null
  selectedProjectId: string
  sources: SourceRecord[]
  jobs: Job[]
  implementations: Implementation[]
  connections: Connections | null
  capabilities: Capabilities | null
  automind: AutoMindStatus | null
  drive: DriveStatus | null
  refreshing: boolean
  notice: Notice | null
  connect: (credentials: ConnectionCredentials) => Promise<void>
  disconnect: () => void
  refresh: () => Promise<void>
  selectProject: (projectId: string) => Promise<void>
  flash: (message: string, tone?: Notice['tone']) => void
}

const ComputerContext = createContext<ComputerContextValue | null>(null)

export function errorText(error: unknown) {
  if (error instanceof ApiError) return error.message
  if (error instanceof Error) return error.message
  return String(error)
}

export function ComputerProvider({ children }: { children: ReactNode }) {
  const initial = useRef(loadCredentials())
  const [credentials, setCredentials] = useState<ConnectionCredentials | null>(initial.current)
  const [connecting, setConnecting] = useState(Boolean(initial.current))
  const [connected, setConnected] = useState(false)
  const [connectionError, setConnectionError] = useState('')
  const [health, setHealth] = useState<Health | null>(null)
  const [projects, setProjects] = useState<Project[]>([])
  const [selectedProject, setSelectedProject] = useState<Project | null>(null)
  const [selectedProjectId, setSelectedProjectId] = useState(() => localStorage.getItem('automind-selected-project') || '')
  const [sources, setSources] = useState<SourceRecord[]>([])
  const [jobs, setJobs] = useState<Job[]>([])
  const [implementations, setImplementations] = useState<Implementation[]>([])
  const [connections, setConnections] = useState<Connections | null>(null)
  const [capabilities, setCapabilities] = useState<Capabilities | null>(null)
  const [automind, setAutomind] = useState<AutoMindStatus | null>(null)
  const [drive, setDrive] = useState<DriveStatus | null>(null)
  const [refreshing, setRefreshing] = useState(false)
  const [notice, setNotice] = useState<Notice | null>(null)
  const noticeTimer = useRef<number | undefined>(undefined)

  const api = useMemo(() => credentials ? new ComputerApi(credentials) : null, [credentials])

  const flash = useCallback((message: string, tone: Notice['tone'] = 'info') => {
    window.clearTimeout(noticeTimer.current)
    setNotice({ message, tone, id: Date.now() })
    noticeTimer.current = window.setTimeout(() => setNotice(null), tone === 'error' ? 9000 : 4500)
  }, [])

  const loadAll = useCallback(async (client: ComputerApi, preferredProject?: string) => {
    const [healthData, projectData, sourceData, jobData, implementationData, connectionData, capabilityData, automindData, driveData] = await Promise.all([
      client.get<Health>('/api/v1/health'),
      client.get<Project[]>('/api/v1/projects'),
      client.get<SourceRecord[]>('/api/v1/sources'),
      client.get<Job[]>('/api/v1/jobs'),
      client.get<Implementation[]>('/api/v1/implementations'),
      client.get<Connections>('/api/v1/connections'),
      client.get<Capabilities>('/api/v1/capabilities'),
      client.get<AutoMindStatus>('/api/v1/automind/status'),
      client.get<DriveStatus>('/api/v1/drive/status'),
    ])
    const desired = preferredProject ?? selectedProjectId
    const chosen = projectData.find((project) => project.id === desired) || projectData[0] || null
    const detail = chosen ? await client.get<Project>(`/api/v1/projects/${chosen.id}`) : null
    setHealth(healthData)
    setProjects(projectData)
    setSources(sourceData)
    setJobs(jobData)
    setImplementations(implementationData)
    setConnections(connectionData)
    setCapabilities(capabilityData)
    setAutomind(automindData)
    setDrive(driveData)
    setSelectedProject(detail)
    setSelectedProjectId(detail?.id || '')
    if (detail) localStorage.setItem('automind-selected-project', detail.id)
    else localStorage.removeItem('automind-selected-project')
  }, [selectedProjectId])

  const establish = useCallback(async (next: ConnectionCredentials, remember: boolean) => {
    setConnecting(true)
    setConnectionError('')
    const client = new ComputerApi(next)
    try {
      await loadAll(client)
      if (remember) saveCredentials(next)
      setCredentials(next)
      setConnected(true)
      flash('Connected to the owner-controlled computer', 'success')
    } catch (error) {
      setConnected(false)
      setConnectionError(errorText(error))
      throw error
    } finally {
      setConnecting(false)
    }
  }, [flash, loadAll])

  useEffect(() => {
    if (!initial.current) {
      setConnecting(false)
      return
    }
    establish(initial.current, false).catch(() => undefined)
    // Automatic reconnection runs once for the saved owner connection.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const connect = useCallback(async (next: ConnectionCredentials) => {
    await establish(next, true)
  }, [establish])

  const disconnect = useCallback(() => {
    clearCredentials()
    setCredentials(null)
    setConnected(false)
    setHealth(null)
    setProjects([])
    setSelectedProject(null)
    setNotice(null)
    setConnectionError('')
  }, [])

  const refresh = useCallback(async () => {
    if (!api) return
    setRefreshing(true)
    try {
      await loadAll(api)
      setConnected(true)
      setConnectionError('')
    } catch (error) {
      setConnectionError(errorText(error))
      flash(errorText(error), 'error')
      throw error
    } finally {
      setRefreshing(false)
    }
  }, [api, flash, loadAll])

  const selectProject = useCallback(async (projectId: string) => {
    if (!api) return
    setSelectedProjectId(projectId)
    localStorage.setItem('automind-selected-project', projectId)
    const detail = await api.get<Project>(`/api/v1/projects/${projectId}`)
    setSelectedProject(detail)
  }, [api])

  return (
    <ComputerContext.Provider value={{
      api, credentials, connecting, connected, connectionError, health, projects,
      selectedProject, selectedProjectId, sources, jobs, implementations, connections,
      capabilities, automind, drive, refreshing, notice, connect, disconnect, refresh,
      selectProject, flash,
    }}>
      {children}
    </ComputerContext.Provider>
  )
}

export function useComputer() {
  const context = useContext(ComputerContext)
  if (!context) throw new Error('useComputer must be used inside ComputerProvider')
  return context
}
