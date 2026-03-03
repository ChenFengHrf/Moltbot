import { create } from 'zustand'
import type { Agent } from '@/types'

interface AgentsState {
  agents: Agent[]
  currentAgent: Agent | null
  isLoading: boolean
  setAgents: (agents: Agent[]) => void
  setCurrentAgent: (agent: Agent | null) => void
  setLoading: (loading: boolean) => void
  addAgent: (agent: Agent) => void
  updateAgent: (id: string, updates: Partial<Agent>) => void
  removeAgent: (id: string) => void
}

export const useAgentsStore = create<AgentsState>((set) => ({
  agents: [],
  currentAgent: null,
  isLoading: false,
  setAgents: (agents) => set({ agents }),
  setCurrentAgent: (agent) => set({ currentAgent: agent }),
  setLoading: (isLoading) => set({ isLoading }),
  addAgent: (agent) =>
    set((state) => ({ agents: [...state.agents, agent] })),
  updateAgent: (id, updates) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === id ? { ...a, ...updates } : a
      ),
      currentAgent:
        state.currentAgent?.id === id
          ? { ...state.currentAgent, ...updates }
          : state.currentAgent,
    })),
  removeAgent: (id) =>
    set((state) => ({
      agents: state.agents.filter((a) => a.id !== id),
      currentAgent:
        state.currentAgent?.id === id ? null : state.currentAgent,
    })),
}))