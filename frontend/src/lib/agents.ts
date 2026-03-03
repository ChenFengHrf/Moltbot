import api from '@/lib/api'
import type { Agent, CreateAgentRequest, UpdateAgentRequest, PaginatedResponse } from '@/types'

export const agentsApi = {
  list: async (params?: { is_template?: boolean; page?: number; page_size?: number }): Promise<PaginatedResponse<Agent>> => {
    const response = await api.get<PaginatedResponse<Agent>>('/agents', { params })
    return response.data
  },

  get: async (id: string): Promise<Agent> => {
    const response = await api.get<Agent>(`/agents/${id}`)
    return response.data
  },

  create: async (data: CreateAgentRequest): Promise<Agent> => {
    const response = await api.post<Agent>('/agents', data)
    return response.data
  },

  update: async (id: string, data: UpdateAgentRequest): Promise<Agent> => {
    const response = await api.patch<Agent>(`/agents/${id}`, data)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/agents/${id}`)
  },
}