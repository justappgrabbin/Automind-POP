import { useCallback, useEffect, useRef, useState } from 'react'
import { operatorApi } from '@/lib/operator-api'
import type { OperatorState } from '@/types/operator'

export function useOperator() {
  const [authenticated, setAuthenticated] = useState(false)
  const [checking, setChecking] = useState(Boolean(operatorApi.token))
  const [data, setData] = useState<OperatorState | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const mounted = useRef(true)

  const refresh = useCallback(async (quiet = true) => {
    if (!operatorApi.token) return
    try {
      const next = await operatorApi.state()
      if (mounted.current) {
        setData(next)
        setAuthenticated(true)
        setError('')
      }
    } catch (cause) {
      if (!quiet && mounted.current) setError(cause instanceof Error ? cause.message : 'Connection failed')
    }
  }, [])

  const login = useCallback(async (token: string) => {
    setBusy(true)
    setError('')
    operatorApi.token = token.trim()
    try {
      await operatorApi.session()
      setAuthenticated(true)
      await refresh(false)
    } catch (cause) {
      operatorApi.token = ''
      setAuthenticated(false)
      setError(cause instanceof Error ? cause.message : 'Could not connect')
    } finally {
      setChecking(false)
      setBusy(false)
    }
  }, [refresh])

  const logout = useCallback(() => {
    operatorApi.token = ''
    setAuthenticated(false)
    setData(null)
  }, [])

  const run = useCallback(async <T,>(action: () => Promise<T>, message?: string): Promise<T | undefined> => {
    setBusy(true)
    setError('')
    try {
      const result = await action()
      if (message) setNotice(message)
      await refresh()
      return result
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Action failed')
      return undefined
    } finally {
      setBusy(false)
    }
  }, [refresh])

  useEffect(() => {
    mounted.current = true
    if (operatorApi.token) login(operatorApi.token)
    else setChecking(false)
    const unauthorized = () => logout()
    window.addEventListener('automind-unauthorized', unauthorized)
    return () => {
      mounted.current = false
      window.removeEventListener('automind-unauthorized', unauthorized)
    }
  }, [login, logout])

  useEffect(() => {
    if (!authenticated) return
    const interval = window.setInterval(() => refresh(), 3000)
    return () => window.clearInterval(interval)
  }, [authenticated, refresh])

  useEffect(() => {
    if (!notice) return
    const timeout = window.setTimeout(() => setNotice(''), 3500)
    return () => window.clearTimeout(timeout)
  }, [notice])

  return { authenticated, checking, data, error, setError, busy, notice, setNotice, login, logout, refresh, run }
}
