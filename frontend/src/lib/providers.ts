import api from '@/lib/api'
import type { Provider } from '@/types'

export const providersApi = {
  list: async (): Promise<Provider[]> => {
    const response = await api.get<{ items: Provider[]; total: number }>('/providers')
    return response.data.items
  },
}