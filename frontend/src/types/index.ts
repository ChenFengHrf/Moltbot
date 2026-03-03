// User types
export interface User {
  id: string
  username: string
  email: string
  full_name: string
  avatar_url?: string
  roles: string[]
}

// Auth types
export interface LoginRequest {
  username: string
  password: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
}

// Provider types
export interface Model {
  id: string
  name: string
  display_name: string
  model_type: string
  max_tokens: number
  supports_vision: boolean
  supports_tools: boolean
}

export interface Provider {
  id: string
  name: string
  display_name: string
  is_active: boolean
  models: Model[]
}

// Agent types
export interface AgentModel {
  id: string
  name: string
  display_name?: string
  provider?: {
    id: string
    name: string
  }
}

export interface AgentSkill {
  id: string
  name: string
  display_name: string
}

export interface AgentMCPServer {
  id: string
  name: string
  transport: string
}

export interface Agent {
  id: string
  name: string
  display_name: string
  description: string
  system_prompt?: string
  model: AgentModel
  permission_mode: 'interactive' | 'auto' | 'plan'
  max_turns: number
  tools: string[]
  skills: AgentSkill[]
  mcp_servers: AgentMCPServer[]
  config: Record<string, unknown>
  owner_id: string
  is_template: boolean
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface CreateAgentRequest {
  name: string
  display_name: string
  description: string
  system_prompt?: string
  model_id: string
  permission_mode?: 'interactive' | 'auto' | 'plan'
  max_turns?: number
  tools?: string[]
  skills?: string[]
  mcp_servers?: Array<{ name: string; config: Record<string, unknown> }>
  config?: Record<string, unknown>
}

export interface UpdateAgentRequest {
  display_name?: string
  system_prompt?: string
  model_id?: string
  tools?: string[]
  is_active?: boolean
}

// Session types
export interface SessionAgent {
  id: string
  name: string
  display_name?: string
}

export interface SessionWorktree {
  id: string
  name: string
  path: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  tool_calls?: unknown[]
  created_at: string
}

export interface Session {
  id: string
  agent: SessionAgent
  team?: { id: string; name: string }
  title?: string
  worktree?: SessionWorktree
  initial_prompt?: string
  status: 'active' | 'paused' | 'completed' | 'error'
  messages: Message[]
  metadata: Record<string, unknown>
  created_at: string
  updated_at: string
}

// Team types
export interface TeamMember {
  id: string
  agent_id: string
  agent?: Agent
  role: string
  model_id?: string
  skills: string[]
  worktree_path?: string
}

export interface Team {
  id: string
  name: string
  display_name: string
  description: string
  members: TeamMember[]
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface CreateTeamRequest {
  name: string
  display_name: string
  description?: string
  members: Array<{
    agent_id: string
    role: string
    model_id?: string
    skills?: string[]
    worktree_path?: string
  }>
}

export interface UpdateTeamRequest {
  display_name?: string
  description?: string
  members?: Array<{
    agent_id: string
    role: string
    model_id?: string
    skills?: string[]
    worktree_path?: string
  }>
  is_active?: boolean
}

// Paginated response
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page?: number
  page_size?: number
}

// API Error
export interface APIError {
  error: {
    code: string
    message: string
    details?: Record<string, unknown>
  }
}