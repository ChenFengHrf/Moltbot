import api from '@/lib/api'
import type { User, LoginRequest, TokenResponse } from '@/types'

export const authApi = {
  login: async (data: LoginRequest): Promise<TokenResponse> => {
    const response = await api.post<TokenResponse>('/auth/login', data)
    return response.data
  },

  refresh: async (): Promise<TokenResponse> => {
    const response = await api.post<TokenResponse>('/auth/refresh')
    return response.data
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/users/me')
    return response.data
  },
}