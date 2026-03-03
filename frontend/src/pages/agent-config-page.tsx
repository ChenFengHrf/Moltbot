import { useEffect, useState } from 'react'
import { useParams, useSearchParams, Link } from 'react-router-dom'
import { useAgentsStore } from '@/stores/agents-store'
import { agentsApi } from '@/lib/agents'
import api from '@/lib/api'
import type { Agent, Provider, CreateAgentRequest } from '@/types'

export default function AgentConfigPage() {
  const { agentId } = useParams<{ agentId: string }>()
  const [searchParams] = useSearchParams()
  const isTemplate = searchParams.get('template') === 'true'

  const { agents, currentAgent, setAgents, setCurrentAgent, isLoading, setLoading, addAgent, updateAgent } = useAgentsStore()
  const [providers, setProviders] = useState<Provider[]>([])
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [isEditing, setIsEditing] = useState(false)

  // Form state
  const [formData, setFormData] = useState<CreateAgentRequest>({
    name: '',
    display_name: '',
    description: '',
    model_id: '',
    permission_mode: 'interactive',
    max_turns: 100,
    tools: [],
    skills: [],
    config: {},
  })

  useEffect(() => {
    const fetchProviders = async () => {
      try {
        const response = await api.get<Provider[]>('/providers')
        setProviders(response.data)
      } catch (err) {
        console.error('Failed to load providers')
      }
    }
    fetchProviders()
  }, [])

  useEffect(() => {
    const fetchAgents = async () => {
      if (agents.length === 0) {
        setLoading(true)
        try {
          const response = await agentsApi.list()
          setAgents(response.items)
        } catch (err) {
          setError('Failed to load agents')
        } finally {
          setLoading(false)
        }
      }
    }
    fetchAgents()
  }, [agents.length, setAgents, setLoading])

  useEffect(() => {
    const fetchAgent = async () => {
      if (agentId && agentId !== 'new') {
        setLoading(true)
        try {
          const agent = await agentsApi.get(agentId)
          setCurrentAgent(agent)
          setFormData({
            name: agent.name,
            display_name: agent.display_name,
            description: agent.description,
            model_id: agent.model.id,
            permission_mode: agent.permission_mode,
            max_turns: agent.max_turns,
            tools: agent.tools || [],
            skills: agent.skills.map(s => s.id),
            config: agent.config || {},
          })
          setIsEditing(true)
        } catch (err) {
          setError('Failed to load agent')
        } finally {
          setLoading(false)
        }
      }
    }
    fetchAgent()
  }, [agentId, setCurrentAgent, setLoading])

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)

    try {
      if (isEditing && currentAgent) {
        const updated = await agentsApi.update(currentAgent.id, {
          display_name: formData.display_name,
          model_id: formData.model_id,
          tools: formData.tools,
        })
        updateAgent(currentAgent.id, updated)
        setSuccess('Agent updated successfully')
      } else {
        const created = await agentsApi.create(formData)
        addAgent(created)
        setSuccess('Agent created successfully')
        setIsEditing(true)
        setCurrentAgent(created)
      }
    } catch (err) {
      setError(isEditing ? 'Failed to update agent' : 'Failed to create agent')
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async () => {
    if (!currentAgent || !confirm('Are you sure you want to delete this agent?')) return

    setLoading(true)
    try {
      await agentsApi.delete(currentAgent.id)
      setCurrentAgent(null)
      setIsEditing(false)
      setFormData({
        name: '',
        display_name: '',
        description: '',
        model_id: '',
        permission_mode: 'interactive',
        max_turns: 100,
        tools: [],
        skills: [],
        config: {},
      })
      setSuccess('Agent deleted successfully')
    } catch (err) {
      setError('Failed to delete agent')
    } finally {
      setLoading(false)
    }
  }

  const allModels = providers.flatMap(p => p.models.map(m => ({ ...m, providerName: p.display_name })))

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <Link to="/dashboard" className="text-gray-500 hover:text-gray-700">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
              </svg>
            </Link>
            <h1 className="text-2xl font-bold text-gray-900">
              {isEditing ? 'Edit Agent' : 'Create Agent'}
            </h1>
          </div>
          <Link to="/dashboard" className="px-3 py-1 text-sm text-gray-600 hover:text-gray-900 border border-gray-300 rounded-md hover:bg-gray-50 transition-colors">
            Back to Dashboard
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Agent List Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow">
              <div className="px-4 py-3 border-b border-gray-200">
                <div className="flex justify-between items-center">
                  <h2 className="text-sm font-semibold text-gray-900 uppercase tracking-wide">Agents</h2>
                  <Link
                    to="/agents/new"
                    className="text-xs text-blue-600 hover:text-blue-800"
                  >
                    + New
                  </Link>
                </div>
              </div>
              <ul className="divide-y divide-gray-200 max-h-96 overflow-y-auto">
                {agents.map((agent) => (
                  <li key={agent.id}>
                    <Link
                      to={`/agents/${agent.id}`}
                      className={`block px-4 py-3 hover:bg-gray-50 ${
                        currentAgent?.id === agent.id ? 'bg-blue-50 border-l-2 border-blue-500' : ''
                      }`}
                    >
                      <p className="text-sm font-medium text-gray-900 truncate">{agent.display_name}</p>
                      <p className="text-xs text-gray-500 truncate">{agent.model.name}</p>
                    </Link>
                  </li>
                ))}
                {agents.length === 0 && (
                  <li className="px-4 py-3 text-sm text-gray-500 text-center">No agents yet</li>
                )}
              </ul>
            </div>
          </div>

          {/* Agent Form */}
          <div className="lg:col-span-3">
            {error && (
              <div className="mb-4 bg-red-50 border border-red-200 text-red-600 px-4 py-3 rounded-md text-sm">
                {error}
              </div>
            )}
            {success && (
              <div className="mb-4 bg-green-50 border border-green-200 text-green-600 px-4 py-3 rounded-md text-sm">
                {success}
              </div>
            )}

            <div className="bg-white rounded-lg shadow p-6">
              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Basic Info */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="name" className="block text-sm font-medium text-gray-700">
                      Agent Name (ID)
                    </label>
                    <input
                      type="text"
                      id="name"
                      name="name"
                      value={formData.name}
                      onChange={handleInputChange}
                      disabled={isEditing}
                      required
                      placeholder="my-agent"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                    />
                    <p className="mt-1 text-xs text-gray-500">Unique identifier for the agent</p>
                  </div>
                  <div>
                    <label htmlFor="display_name" className="block text-sm font-medium text-gray-700">
                      Display Name
                    </label>
                    <input
                      type="text"
                      id="display_name"
                      name="display_name"
                      value={formData.display_name}
                      onChange={handleInputChange}
                      required
                      placeholder="My Agent"
                      className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </div>

                <div>
                  <label htmlFor="description" className="block text-sm font-medium text-gray-700">
                    Description
                  </label>
                  <textarea
                    id="description"
                    name="description"
                    value={formData.description}
                    onChange={handleInputChange}
                    rows={3}
                    placeholder="Describe what this agent does..."
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                {/* Model Selection */}
                <div>
                  <label htmlFor="model_id" className="block text-sm font-medium text-gray-700">
                    Model
                  </label>
                  <select
                    id="model_id"
                    name="model_id"
                    value={formData.model_id}
                    onChange={handleInputChange}
                    required
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="">Select a model</option>
                    {allModels.map((model) => (
                      <option key={model.id} value={model.id}>
                        {model.display_name} ({model.providerName})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Permission Mode */}
                <div>
                  <label htmlFor="permission_mode" className="block text-sm font-medium text-gray-700">
                    Permission Mode
                  </label>
                  <select
                    id="permission_mode"
                    name="permission_mode"
                    value={formData.permission_mode}
                    onChange={handleInputChange}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="interactive">Interactive - Ask for permission</option>
                    <option value="auto">Auto - Execute automatically</option>
                    <option value="plan">Plan - Generate plan first</option>
                  </select>
                </div>

                {/* Max Turns */}
                <div>
                  <label htmlFor="max_turns" className="block text-sm font-medium text-gray-700">
                    Max Turns
                  </label>
                  <input
                    type="number"
                    id="max_turns"
                    name="max_turns"
                    value={formData.max_turns}
                    onChange={handleInputChange}
                    min={1}
                    max={1000}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  <p className="mt-1 text-xs text-gray-500">Maximum number of turns in a session</p>
                </div>

                {/* Actions */}
                <div className="flex justify-between pt-4 border-t border-gray-200">
                  <div>
                    {isEditing && currentAgent && (
                      <button
                        type="button"
                        onClick={handleDelete}
                        className="px-4 py-2 text-sm font-medium text-red-600 hover:text-red-800 border border-red-300 rounded-md hover:bg-red-50 transition-colors"
                      >
                        Delete Agent
                      </button>
                    )}
                  </div>
                  <div className="flex gap-3">
                    <Link
                      to="/dashboard"
                      className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
                    >
                      Cancel
                    </Link>
                    <button
                      type="submit"
                      disabled={isLoading}
                      className="px-4 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 rounded-md disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                      {isLoading ? 'Saving...' : isEditing ? 'Update Agent' : 'Create Agent'}
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}