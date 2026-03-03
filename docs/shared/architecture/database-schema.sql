-- Agent Platform 数据库设计
-- PostgreSQL 15+

-- ============================================
-- 1. 用户与认证
-- ============================================

-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    avatar_url VARCHAR(500),
    is_active BOOLEAN DEFAULT true,
    is_superuser BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 角色表
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    permissions JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 用户角色关联
CREATE TABLE user_roles (
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

-- ============================================
-- 2. 模型供应商配置
-- ============================================

-- 模型供应商
CREATE TABLE model_providers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    api_key_encrypted TEXT,
    base_url VARCHAR(255),
    config JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 可用模型
CREATE TABLE models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id UUID REFERENCES model_providers(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    display_name VARCHAR(100),
    model_type VARCHAR(50) DEFAULT 'chat', -- chat, embedding, completion
    max_tokens INTEGER DEFAULT 4096,
    supports_vision BOOLEAN DEFAULT false,
    supports_tools BOOLEAN DEFAULT true,
    pricing_input DECIMAL(10, 6), -- 每百万 token 价格
    pricing_output DECIMAL(10, 6),
    config JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE (provider_id, name)
);

-- ============================================
-- 3. Agent 配置
-- ============================================

-- Agent 定义
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    display_name VARCHAR(100),
    description TEXT,
    system_prompt TEXT,
    model_id UUID REFERENCES models(id),
    permission_mode VARCHAR(50) DEFAULT 'interactive', -- interactive, acceptEdits, acceptAll
    max_turns INTEGER DEFAULT 50,
    tools JSONB DEFAULT '[]', -- 允许的工具列表
    skills JSONB DEFAULT '[]', -- Skills 名称列表
    mcp_servers JSONB DEFAULT '[]', -- MCP Server 配置
    config JSONB DEFAULT '{}', -- 其他配置
    owner_id UUID REFERENCES users(id),
    is_template BOOLEAN DEFAULT false, -- 是否为模板
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent Team 定义
CREATE TABLE agent_teams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    config JSONB DEFAULT '{}',
    owner_id UUID REFERENCES users(id),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Team 成员
CREATE TABLE team_members (
    team_id UUID REFERENCES agent_teams(id) ON DELETE CASCADE,
    agent_id UUID REFERENCES agents(id) ON DELETE CASCADE,
    role VARCHAR(50) DEFAULT 'member', -- leader, member
    priority INTEGER DEFAULT 0,
    config JSONB DEFAULT '{}',
    PRIMARY KEY (team_id, agent_id)
);

-- ============================================
-- 4. Session 管理
-- ============================================

-- Session 表
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID REFERENCES agents(id),
    team_id UUID REFERENCES agent_teams(id),
    title VARCHAR(255),
    worktree_path VARCHAR(500),
    initial_prompt TEXT,
    status VARCHAR(50) DEFAULT 'active', -- active, paused, completed, error
    messages JSONB DEFAULT '[]', -- 消息历史
    metadata JSONB DEFAULT '{}', -- 元数据
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Session 快照（用于检查点和恢复）
CREATE TABLE session_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    name VARCHAR(100),
    description TEXT,
    messages JSONB NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- 5. Worktree 管理
-- ============================================

-- Worktree 记录
CREATE TABLE worktrees (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    path VARCHAR(500) NOT NULL,
    base_branch VARCHAR(255),
    current_branch VARCHAR(255),
    status VARCHAR(50) DEFAULT 'active', -- active, merged, deleted
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Worktree 与 Session 关联
CREATE TABLE worktree_sessions (
    worktree_id UUID REFERENCES worktrees(id) ON DELETE CASCADE,
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    PRIMARY KEY (worktree_id, session_id)
);

-- ============================================
-- 6. Skills 管理
-- ============================================

-- Skill 定义
CREATE TABLE skills (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    description TEXT,
    category VARCHAR(50), -- development, testing, review, docs
    tools JSONB DEFAULT '[]',
    workflows JSONB DEFAULT '[]',
    references JSONB DEFAULT '[]',
    hooks JSONB DEFAULT '{}',
    config JSONB DEFAULT '{}',
    is_builtin BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent 与 Skill 关联
CREATE TABLE agent_skills (
    agent_id UUID REFERENCES agents(id) ON DELETE CASCADE,
    skill_id UUID REFERENCES skills(id) ON DELETE CASCADE,
    priority INTEGER DEFAULT 0,
    config JSONB DEFAULT '{}',
    PRIMARY KEY (agent_id, skill_id)
);

-- ============================================
-- 7. MCP Server 管理
-- ============================================

-- MCP Server 定义
CREATE TABLE mcp_servers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    description TEXT,
    transport VARCHAR(50) NOT NULL, -- stdio, http, websocket
    command VARCHAR(255), -- for stdio
    url VARCHAR(500), -- for http/websocket
    env JSONB DEFAULT '{}', -- 环境变量
    config JSONB DEFAULT '{}',
    is_builtin BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    owner_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent 与 MCP Server 关联
CREATE TABLE agent_mcp_servers (
    agent_id UUID REFERENCES agents(id) ON DELETE CASCADE,
    mcp_server_id UUID REFERENCES mcp_servers(id) ON DELETE CASCADE,
    config JSONB DEFAULT '{}',
    PRIMARY KEY (agent_id, mcp_server_id)
);

-- ============================================
-- 8. 执行日志
-- ============================================

-- Agent 执行记录
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    agent_id UUID REFERENCES agents(id),
    model_id UUID REFERENCES models(id),
    action VARCHAR(100), -- tool_call, message, error
    input TEXT,
    output TEXT,
    tokens_input INTEGER,
    tokens_output INTEGER,
    duration_ms INTEGER,
    status VARCHAR(50), -- success, error, timeout
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Token 使用统计
CREATE TABLE token_usage (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id UUID REFERENCES sessions(id) ON DELETE SET NULL,
    model_id UUID REFERENCES models(id),
    tokens_input INTEGER DEFAULT 0,
    tokens_output INTEGER DEFAULT 0,
    cost_input DECIMAL(10, 6) DEFAULT 0,
    cost_output DECIMAL(10, 6) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- 9. 文件变更追踪
-- ============================================

-- 文件变更记录
CREATE TABLE file_changes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    file_path VARCHAR(1000) NOT NULL,
    change_type VARCHAR(20) NOT NULL, -- create, modify, delete
    old_content TEXT,
    new_content TEXT,
    diff TEXT,
    agent_id UUID REFERENCES agents(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================
-- 10. 索引
-- ============================================

-- 用户相关索引
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);

-- Session 相关索引
CREATE INDEX idx_sessions_agent_id ON sessions(agent_id);
CREATE INDEX idx_sessions_team_id ON sessions(team_id);
CREATE INDEX idx_sessions_owner_id ON sessions(owner_id);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_sessions_created_at ON sessions(created_at DESC);

-- Agent 相关索引
CREATE INDEX idx_agents_owner_id ON agents(owner_id);
CREATE INDEX idx_agents_model_id ON agents(model_id);

-- 执行日志索引
CREATE INDEX idx_execution_logs_session_id ON execution_logs(session_id);
CREATE INDEX idx_execution_logs_created_at ON execution_logs(created_at DESC);

-- Token 使用索引
CREATE INDEX idx_token_usage_user_id ON token_usage(user_id);
CREATE INDEX idx_token_usage_created_at ON token_usage(created_at DESC);

-- 文件变更索引
CREATE INDEX idx_file_changes_session_id ON file_changes(session_id);
CREATE INDEX idx_file_changes_created_at ON file_changes(created_at DESC);

-- ============================================
-- 11. 触发器
-- ============================================

-- 自动更新 updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_model_providers_updated_at BEFORE UPDATE ON model_providers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sessions_updated_at BEFORE UPDATE ON sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_worktrees_updated_at BEFORE UPDATE ON worktrees
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_skills_updated_at BEFORE UPDATE ON skills
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_mcp_servers_updated_at BEFORE UPDATE ON mcp_servers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- 12. 初始数据
-- ============================================

-- 默认角色
INSERT INTO roles (name, description, permissions) VALUES
    ('admin', 'Administrator', '["*"]'),
    ('developer', 'Developer', '["agents:*", "sessions:*", "skills:read", "worktrees:*"]'),
    ('viewer', 'Viewer', '["agents:read", "sessions:read"]');

-- 默认模型供应商
INSERT INTO model_providers (name, display_name, base_url, config) VALUES
    ('anthropic', 'Anthropic', 'https://api.anthropic.com', '{"models": ["claude-opus-4-6", "claude-sonnet-4-6", "claude-haiku-4-5"]}'),
    ('aliyun', 'Aliyun (GLM)', 'https://coding.dashscope.aliyuncs.com', '{"models": ["glm-5"]}');

-- 默认模型
INSERT INTO models (provider_id, name, display_name, model_type, max_tokens, supports_vision, supports_tools) VALUES
    ((SELECT id FROM model_providers WHERE name = 'anthropic'), 'claude-opus-4-6', 'Claude Opus 4.6', 'chat', 200000, true, true),
    ((SELECT id FROM model_providers WHERE name = 'anthropic'), 'claude-sonnet-4-6', 'Claude Sonnet 4.6', 'chat', 200000, true, true),
    ((SELECT id FROM model_providers WHERE name = 'anthropic'), 'claude-haiku-4-5', 'Claude Haiku 4.5', 'chat', 200000, true, true),
    ((SELECT id FROM model_providers WHERE name = 'aliyun'), 'glm-5', 'GLM-5', 'chat', 128000, false, true);

-- 默认 Agent 模板
INSERT INTO agents (name, display_name, description, system_prompt, model_id, permission_mode, tools, skills, is_template) VALUES
    ('architect', '架构师', '系统架构设计 Agent', '你是资深架构师，负责系统架构设计和文档编写。', (SELECT id FROM models WHERE name = 'claude-opus-4-6'), 'interactive', '["Read", "Write", "Glob", "Grep"]', '["architecture", "docs"]', true),
    ('backend-dev', '后端开发', '后端 API 开发 Agent', '你是资深后端工程师，负责 API 开发和测试。', (SELECT id FROM models WHERE name = 'claude-sonnet-4-6'), 'acceptEdits', '["Read", "Write", "Edit", "Bash", "Grep"]', '["fastapi", "testing"]', true),
    ('frontend-dev', '前端开发', '前端组件开发 Agent', '你是资深前端工程师，负责组件开发和样式设计。', (SELECT id FROM models WHERE name = 'claude-sonnet-4-6'), 'acceptEdits', '["Read", "Write", "Edit", "Glob"]', '["react", "tailwind"]', true),
    ('tester', '测试工程师', '测试用例编写 Agent', '你是测试工程师，负责编写和维护测试用例。', (SELECT id FROM models WHERE name = 'claude-haiku-4-5'), 'acceptEdits', '["Read", "Write", "Edit", "Bash"]', '["testing"]', true),
    ('reviewer', '审查员', '代码审查 Agent', '你是资深代码审查员，负责代码质量检查。', (SELECT id FROM models WHERE name = 'claude-sonnet-4-6'), 'interactive', '["Read", "Glob", "Grep"]', '["review"]', true),
    ('docs-engineer', '文档工程师', '文档编写 Agent', '你是文档工程师，负责项目文档编写和维护。', (SELECT id FROM models WHERE name = 'claude-haiku-4-5'), 'acceptEdits', '["Read", "Write", "Edit"]', '["docs"]', true);

-- 默认 Skills
INSERT INTO skills (name, display_name, description, category, tools, is_builtin) VALUES
    ('architecture', '架构设计', '系统架构设计能力', 'development', '["Read", "Write", "Glob", "Grep"]', true),
    ('fastapi', 'FastAPI 开发', 'FastAPI 框架开发能力', 'development', '["Read", "Write", "Edit", "Bash", "Grep"]', true),
    ('react', 'React 开发', 'React 框架开发能力', 'development', '["Read", "Write", "Edit", "Glob", "Bash"]', true),
    ('testing', '测试编写', '测试用例编写能力', 'testing', '["Read", "Write", "Edit", "Bash", "Grep"]', true),
    ('review', '代码审查', '代码审查能力', 'review', '["Read", "Glob", "Grep", "Bash"]', true),
    ('docs', '文档编写', '文档编写能力', 'docs', '["Read", "Write", "Edit"]', true);

-- 默认 MCP Servers
INSERT INTO mcp_servers (name, display_name, description, transport, command, is_builtin) VALUES
    ('filesystem', '文件系统', '本地文件系统访问', 'stdio', 'mcp-server-filesystem', true),
    ('github', 'GitHub', 'GitHub API 集成', 'stdio', 'mcp-server-github', true),
    ('postgres', 'PostgreSQL', 'PostgreSQL 数据库访问', 'stdio', 'mcp-server-postgres', true);