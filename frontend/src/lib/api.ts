import axios from 'axios'
import type { ChatMessage, ChatResponse, QuickQueryOption, SituationOption } from '@/types'

const api = axios.create({ baseURL: '/api', timeout: 150_000 })

export async function fetchList<T>(path: string, params?: Record<string, string | undefined>): Promise<T[]> {
  const { data } = await api.get<T[]>(path, { params })
  return data
}

export async function fetchOne<T>(path: string): Promise<T> {
  const { data } = await api.get<T>(path)
  return data
}

export async function createItem<T>(path: string, body: unknown): Promise<T> {
  const { data } = await api.post<T>(path, body)
  return data
}

export async function updateItem<T>(path: string, body: unknown): Promise<T> {
  const { data } = await api.put<T>(path, body)
  return data
}

export async function deleteItem(path: string): Promise<void> {
  await api.delete(path)
}

export async function fetchQuickQueries(): Promise<QuickQueryOption[]> {
  const { data } = await api.get<QuickQueryOption[]>('/chat/quick-queries')
  return data
}

export async function fetchSituations(): Promise<SituationOption[]> {
  const { data } = await api.get<SituationOption[]>('/chat/situations')
  return data
}

export async function sendChat(
  message: string,
  history: ChatMessage[],
  situation?: string | null,
  quickQuery?: string | null,
): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat', {
    message,
    history,
    situation: situation || null,
    quick_query: quickQuery || null,
  })
  return data
}

export async function confirmDeletes(operations: Record<string, unknown>[]): Promise<void> {
  await api.post('/chat/confirm-deletes', { operations })
}

export default api
