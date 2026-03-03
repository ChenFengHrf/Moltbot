# Agent Platform 详细设计文档

## 1. 系统架构

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend (React)                     │
│  Dashboard │ Agent Editor │ Session Manager │ Config    │
└─────────────────────────────────────────────────────────┘
                           │ REST API / WebSocket
                           ▼
┌─────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                      │
│  Agent Service │ Session Service │ Model Service        │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                 Claude Agent SDK                         │
│  Skills │ MCP │ Memory │ Hooks │ Worktree               │
└─────────────────────────────────────────────────────────┘
```

### 1.2 数据模型

```sql
-- 模型供应商
CREATE TABLE model_providers (
    id UUID PRIMARY KEY,
    name VARCHAR(100),
    api_key VARCHAR(255),
    base_url VARCHAR(255),
    config JSONB
);

-- Agent 配置
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    name VARCHAR(100),
    system_prompt TEXT,
    model_id UUID REFERENCES model_providers(id),
    tools JSONB,
    skills JSONB,
    mcp_servers JSONB
);

-- Session
CREATE TABLE sessions (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id),
    worktree_path VARCHAR(255),
    messages JSONB,
    status VARCHAR(50)
);
```

## 2. API 设计

### 2.1 REST API

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/sessions | 创建 Session |
| GET | /api/sessions/{id} | 获取 Session |
| POST | /api/sessions/{id}/message | 发送消息 |
| GET | /api/agents | 列出 Agents |
| POST | /api/agents | 创建 Agent |
| GET | /api/models | 列出模型 |

### 2.2 WebSocket

```
ws://host/ws/sessions/{id}
- 实时推送 Agent 输出
- 支持流式响应
```

## 3. 功能设计

### 3.1 模型配置

```json
{
  "providers": {
    "anthropic": {
      "models": ["claude-sonnet-4", "claude-opus-4"],
      "apiKey": "${ANTHROPIC_API_KEY}"
    },
    "aliyun": {
      "models": ["glm-5"],
      "baseUrl": "https://coding.dashscope.aliyuncs.com"
    }
  }
}
```

### 3.2 Agent 配置

```json
{
  "name": "code-reviewer",
  "system_prompt": "你是资深代码审查员...",
  "model": "claude-sonnet-4",
  "tools": ["Read", "Glob", "Grep"],
  "skills": ["review-skill"],
  "permission_mode": "acceptEdits"
}
```

## 4. 开发计划

| 阶段 | 时间 | 内容 |
|------|------|------|
| Phase 1 | Week 1-2 | 基础框架 |
| Phase 2 | Week 3-4 | Agent 引擎 |
| Phase 3 | Week 5-6 | 高级功能 |
| Phase 4 | Week 7 | 完善 |
