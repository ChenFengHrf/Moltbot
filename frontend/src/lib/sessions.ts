import api from '@/lib/api'
import type { Session, PaginatedResponse } from '@/types'

export interface CreateSessionRequest {
  agent_id: string
  title?: string
  initial_prompt?: string
}

export interface SessionListParams {
  agent_id?: string
  status?: string
  page?: number
  page_size?: number
}

export const sessionsApi = {
  list: async (params?: SessionListParams): Promise<PaginatedResponse<Session>> => {
    const response = await api.get<PaginatedResponse<Session>>('/sessions', { params })
    return response.data
  },

  get: async (id: string): Promise<Session> => {
    const response = await api.get<Session>(`/sessions/${id}`)
    return response.data
  },

  create: async (data: CreateSessionRequest): Promise<Session> => {
    const response = await api.post<Session>('/sessions', data)
    return response.data
  },

  update: async (id: string, data: { title?: string; status?: string }): Promise<Session> => {
    const response = await api.patch<Session>(`/sessions/${id}`, data)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/sessions/${id}`)
  },

  getMessages: async (id: string): Promise<Session['messages']> => {
    const response = await api.get<Session['messages']>(`/sessions/${id}/messages`)
    return response.data
  },

  sendMessage: async (id: string, content: string): Promise<Session['messages'][0]> => {
    const response = await api.post<Session['messages'][0]>(`/sessions/${id}/messages`, { content })
    return response.data
  },
}