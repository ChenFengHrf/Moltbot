import api from '@/lib/api'
import type { Team, CreateTeamRequest, UpdateTeamRequest, PaginatedResponse } from '@/types'

export interface TeamListParams {
  is_active?: boolean
  page?: number
  page_size?: number
}

export const teamsApi = {
  list: async (params?: TeamListParams): Promise<PaginatedResponse<Team>> => {
    const response = await api.get<PaginatedResponse<Team>>('/teams', { params })
    return response.data
  },

  get: async (id: string): Promise<Team> => {
    const response = await api.get<Team>(`/teams/${id}`)
    return response.data
  },

  create: async (data: CreateTeamRequest): Promise<Team> => {
    const response = await api.post<Team>('/teams', data)
    return response.data
  },

  update: async (id: string, data: UpdateTeamRequest): Promise<Team> => {
    const response = await api.patch<Team>(`/teams/${id}`, data)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/teams/${id}`)
  },

  activate: async (id: string): Promise<Team> => {
    const response = await api.post<Team>(`/teams/${id}/activate`)
    return response.data
  },

  deactivate: async (id: string): Promise<Team> => {
    const response = await api.post<Team>(`/teams/${id}/deactivate`)
    return response.data
  },
}