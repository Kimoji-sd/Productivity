import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { fetchList, fetchOne, createItem, updateItem, deleteItem, sendChat, confirmDeletes, fetchSituations, fetchQuickQueries } from '@/lib/api'
import type { DashboardData, ChatMessage } from '@/types'
import { queryKeys } from '@/types'

export function useDashboard() {
  return useQuery({
    queryKey: queryKeys.dashboard,
    queryFn: () => fetchOne<DashboardData>('/dashboard'),
  })
}

export function useGoals(status?: string) {
  return useQuery({
    queryKey: queryKeys.goals(status),
    queryFn: () => fetchList('/goals', { status }),
  })
}

export function useProjects(status?: string) {
  return useQuery({
    queryKey: queryKeys.projects(status),
    queryFn: () => fetchList('/projects', { status }),
  })
}

export function useTasks(list_type?: string) {
  return useQuery({
    queryKey: queryKeys.tasks(list_type),
    queryFn: () => fetchList('/tasks', { list_type }),
  })
}

export function useHabits(status?: string) {
  return useQuery({
    queryKey: queryKeys.habits(status),
    queryFn: () => fetchList('/habits', { status }),
  })
}

export function useCrudMutation<T>(
  path: string,
  invalidateKeys: readonly (readonly unknown[])[],
  method: 'create' | 'update' | 'delete' = 'create'
) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (vars: { id?: number; body?: unknown }) => {
      if (method === 'delete' && vars.id != null) return deleteItem(`${path}/${vars.id}`)
      if (method === 'update' && vars.id != null) return updateItem<T>(`${path}/${vars.id}`, vars.body)
      return createItem<T>(path, vars.body)
    },
    onSuccess: () => invalidateKeys.forEach((k) => qc.invalidateQueries({ queryKey: k as string[] })),
  })
}

export function useQuickQueries() {
  return useQuery({
    queryKey: ['chat', 'quick-queries'] as const,
    queryFn: fetchQuickQueries,
    staleTime: Infinity,
  })
}

export function useSituations() {
  return useQuery({
    queryKey: ['chat', 'situations'] as const,
    queryFn: fetchSituations,
    staleTime: Infinity,
  })
}

export function useChat(onModulesUpdated?: (modules: string[]) => void) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({
      message,
      history,
      situation,
      quickQuery,
    }: {
      message: string
      history: ChatMessage[]
      situation?: string | null
      quickQuery?: string | null
    }) => sendChat(message, history, situation, quickQuery),
    onSuccess: (data) => {
      data.updated_modules.forEach((m) => {
        qc.invalidateQueries({ queryKey: [m] })
      })
      qc.invalidateQueries({ queryKey: queryKeys.dashboard })
      onModulesUpdated?.(data.updated_modules)
    },
  })
}

export function useConfirmDeletes() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (ops: Record<string, unknown>[]) => confirmDeletes(ops),
    onSuccess: () => qc.invalidateQueries(),
  })
}
