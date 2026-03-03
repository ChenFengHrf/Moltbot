# Agent Platform API 接口定义

## 概述

- 基础路径: `/api/v1`
- 认证方式: Bearer Token (JWT)
- 响应格式: JSON
- 支持 WebSocket 实时通信

## 认证

### 登录
```http
POST /auth/login
Content-Type: application/json

{
  "username": "string",
  "password": "string"
}

Response 200:
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### 刷新 Token
```http
POST /auth/refresh
Authorization: Bearer {token}

Response 200:
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

## 用户管理

### 获取当前用户
```http
GET /users/me
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "username": "string",
  "email": "string",
  "full_name": "string",
  "avatar_url": "string",
  "roles": ["string"]
}
```

### 更新用户信息
```http
PATCH /users/me
Authorization: Bearer {token}
Content-Type: application/json

{
  "full_name": "string",
  "avatar_url": "string"
}
```

---

## 模型供应商

### 列出供应商
```http
GET /providers
Authorization: Bearer {token}

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "display_name": "string",
      "is_active": true,
      "models": [
        {
          "id": "uuid",
          "name": "string",
          "display_name": "string",
          "model_type": "chat",
          "max_tokens": 4096,
          "supports_vision": true,
          "supports_tools": true
        }
      ]
    }
  ],
  "total": 10
}
```

### 创建供应商
```http
POST /providers
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "display_name": "string",
  "api_key": "string",
  "base_url": "string",
  "config": {}
}
```

### 更新供应商
```http
PATCH /providers/{provider_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "display_name": "string",
  "api_key": "string",
  "is_active": true
}
```

### 删除供应商
```http
DELETE /providers/{provider_id}
Authorization: Bearer {token}
```

---

## Agent 管理

### 列出 Agents
```http
GET /agents
Authorization: Bearer {token}
Query: ?is_template=false&owner_id=uuid&page=1&page_size=20

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "display_name": "string",
      "description": "string",
      "model": {
        "id": "uuid",
        "name": "string"
      },
      "permission_mode": "interactive",
      "tools": ["Read", "Write"],
      "skills": ["architecture"],
      "is_template": false,
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 50,
  "page": 1,
  "page_size": 20
}
```

### 获取 Agent
```http
GET /agents/{agent_id}
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "name": "string",
  "display_name": "string",
  "description": "string",
  "system_prompt": "string",
  "model": {
    "id": "uuid",
    "name": "string",
    "display_name": "string",
    "provider": {
      "id": "uuid",
      "name": "string"
    }
  },
  "permission_mode": "interactive",
  "max_turns": 50,
  "tools": ["Read", "Write", "Edit", "Bash"],
  "skills": [
    {
      "id": "uuid",
      "name": "string",
      "display_name": "string"
    }
  ],
  "mcp_servers": [
    {
      "id": "uuid",
      "name": "string",
      "transport": "stdio"
    }
  ],
  "config": {},
  "owner_id": "uuid",
  "is_template": false,
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 创建 Agent
```http
POST /agents
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "display_name": "string",
  "description": "string",
  "system_prompt": "string",
  "model_id": "uuid",
  "permission_mode": "interactive",
  "max_turns": 50,
  "tools": ["Read", "Write"],
  "skills": ["architecture"],
  "mcp_servers": [
    {
      "name": "filesystem",
      "config": {}
    }
  ],
  "config": {}
}

Response 201:
{
  "id": "uuid",
  "name": "string",
  ...
}
```

### 更新 Agent
```http
PATCH /agents/{agent_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "display_name": "string",
  "system_prompt": "string",
  "model_id": "uuid",
  "tools": ["Read", "Write"],
  "is_active": true
}
```

### 删除 Agent
```http
DELETE /agents/{agent_id}
Authorization: Bearer {token}
```

### 从模板创建 Agent
```http
POST /agents/{template_id}/instantiate
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "config_overrides": {}
}
```

---

## Session 管理

### 列出 Sessions
```http
GET /sessions
Authorization: Bearer {token}
Query: ?status=active&agent_id=uuid&page=1&page_size=20

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "agent": {
        "id": "uuid",
        "name": "string"
      },
      "title": "string",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 获取 Session
```http
GET /sessions/{session_id}
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "agent": {
    "id": "uuid",
    "name": "string",
    "display_name": "string"
  },
  "team": {
    "id": "uuid",
    "name": "string"
  },
  "title": "string",
  "worktree": {
    "id": "uuid",
    "name": "string",
    "path": "string"
  },
  "initial_prompt": "string",
  "status": "active",
  "messages": [
    {
      "id": "uuid",
      "role": "user",
      "content": "string",
      "created_at": "2024-01-01T00:00:00Z"
    },
    {
      "id": "uuid",
      "role": "assistant",
      "content": "string",
      "tool_calls": [...],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "metadata": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 创建 Session
```http
POST /sessions
Authorization: Bearer {token}
Content-Type: application/json

{
  "agent_id": "uuid",
  "initial_prompt": "string",
  "worktree_name": "string",
  "config": {}
}

Response 201:
{
  "id": "uuid",
  "agent": {...},
  "status": "active",
  ...
}
```

### 发送消息
```http
POST /sessions/{session_id}/messages
Authorization: Bearer {token}
Content-Type: application/json

{
  "content": "string",
  "stream": true
}

Response 200 (非流式):
{
  "id": "uuid",
  "role": "assistant",
  "content": "string",
  "tool_calls": [],
  "created_at": "2024-01-01T00:00:00Z"
}

Response 200 (流式):
Content-Type: text/event-stream

event: message_start
data: {"id": "uuid", "role": "assistant"}

event: content_delta
data: {"delta": "Hello"}

event: tool_call
data: {"name": "Read", "arguments": {...}}

event: message_end
data: {"id": "uuid"}
```

### 暂停 Session
```http
POST /sessions/{session_id}/pause
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "status": "paused"
}
```

### 恢复 Session
```http
POST /sessions/{session_id}/resume
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "status": "active"
}
```

### 终止 Session
```http
POST /sessions/{session_id}/terminate
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "status": "completed"
}
```

### 删除 Session
```http
DELETE /sessions/{session_id}
Authorization: Bearer {token}
```

### 创建快照
```http
POST /sessions/{session_id}/snapshots
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "description": "string"
}

Response 201:
{
  "id": "uuid",
  "name": "string",
  "description": "string",
  "created_at": "2024-01-01T00:00:00Z"
}
```

### 恢复快照
```http
POST /sessions/{session_id}/snapshots/{snapshot_id}/restore
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "status": "active",
  "restored_from": "uuid"
}
```

---

## WebSocket API

### 连接
```
ws://host/ws/sessions/{session_id}?token={jwt_token}
```

### 消息格式

#### 客户端 -> 服务端

**发送消息**
```json
{
  "type": "message",
  "content": "string"
}
```

**暂停**
```json
{
  "type": "pause"
}
```

**恢复**
```json
{
  "type": "resume"
}
```

**心跳**
```json
{
  "type": "ping"
}
```

#### 服务端 -> 客户端

**流式响应开始**
```json
{
  "type": "response_start",
  "message_id": "uuid"
}
```

**流式内容**
```json
{
  "type": "content_delta",
  "message_id": "uuid",
  "delta": "string"
}
```

**工具调用**
```json
{
  "type": "tool_call",
  "message_id": "uuid",
  "tool_name": "string",
  "arguments": {}
}
```

**工具结果**
```json
{
  "type": "tool_result",
  "message_id": "uuid",
  "tool_name": "string",
  "result": {}
}
```

**响应结束**
```json
{
  "type": "response_end",
  "message_id": "uuid",
  "status": "success"
}
```

**错误**
```json
{
  "type": "error",
  "code": "string",
  "message": "string"
}
```

**心跳响应**
```json
{
  "type": "pong"
}
```

---

## Team 管理

### 列出 Teams
```http
GET /teams
Authorization: Bearer {token}

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "description": "string",
      "members": [
        {
          "agent_id": "uuid",
          "agent_name": "string",
          "role": "leader"
        }
      ],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 10
}
```

### 创建 Team
```http
POST /teams
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "description": "string",
  "members": [
    {
      "agent_id": "uuid",
      "role": "leader"
    },
    {
      "agent_id": "uuid",
      "role": "member"
    }
  ],
  "config": {}
}
```

### 更新 Team
```http
PATCH /teams/{team_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "members": [...]
}
```

### 删除 Team
```http
DELETE /teams/{team_id}
Authorization: Bearer {token}
```

---

## Worktree 管理

### 列出 Worktrees
```http
GET /worktrees
Authorization: Bearer {token}

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "path": "string",
      "base_branch": "string",
      "current_branch": "string",
      "status": "active",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 20
}
```

### 创建 Worktree
```http
POST /worktrees
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "base_branch": "string"
}

Response 201:
{
  "id": "uuid",
  "name": "string",
  "path": "string",
  "status": "active"
}
```

### 获取 Worktree 状态
```http
GET /worktrees/{worktree_id}/status
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "name": "string",
  "branch": "string",
  "status": "active",
  "modified_files": [
    {
      "path": "string",
      "status": "modified",
      "diff_summary": "string"
    }
  ],
  "untracked_files": ["string"]
}
```

### 合并 Worktree
```http
POST /worktrees/{worktree_id}/merge
Authorization: Bearer {token}
Content-Type: application/json

{
  "target_branch": "string",
  "commit_message": "string"
}

Response 200:
{
  "id": "uuid",
  "status": "merged",
  "merge_commit": "string"
}
```

### 删除 Worktree
```http
DELETE /worktrees/{worktree_id}
Authorization: Bearer {token}
```

---

## Skills 管理

### 列出 Skills
```http
GET /skills
Authorization: Bearer {token}
Query: ?category=development&is_builtin=true

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "display_name": "string",
      "description": "string",
      "category": "development",
      "tools": ["Read", "Write"],
      "is_builtin": true,
      "is_active": true
    }
  ],
  "total": 20
}
```

### 获取 Skill
```http
GET /skills/{skill_id}
Authorization: Bearer {token}

Response 200:
{
  "id": "uuid",
  "name": "string",
  "display_name": "string",
  "description": "string",
  "category": "development",
  "tools": ["Read", "Write", "Edit"],
  "workflows": ["design-system.md"],
  "references": ["architecture-patterns.md"],
  "hooks": {
    "pre_execute": "string",
    "post_execute": "string"
  },
  "config": {},
  "is_builtin": false,
  "owner_id": "uuid"
}
```

### 创建 Skill
```http
POST /skills
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "display_name": "string",
  "description": "string",
  "category": "development",
  "tools": ["Read", "Write"],
  "workflows": [],
  "references": [],
  "hooks": {},
  "config": {}
}
```

### 更新 Skill
```http
PATCH /skills/{skill_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "display_name": "string",
  "tools": ["Read", "Write"],
  "is_active": true
}
```

### 删除 Skill
```http
DELETE /skills/{skill_id}
Authorization: Bearer {token}
```

---

## MCP Server 管理

### 列出 MCP Servers
```http
GET /mcp-servers
Authorization: Bearer {token}

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "name": "string",
      "display_name": "string",
      "description": "string",
      "transport": "stdio",
      "is_builtin": true,
      "is_active": true
    }
  ],
  "total": 10
}
```

### 创建 MCP Server
```http
POST /mcp-servers
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "string",
  "display_name": "string",
  "description": "string",
  "transport": "stdio",
  "command": "mcp-server-custom",
  "env": {
    "API_KEY": "string"
  },
  "config": {}
}
```

### 测试 MCP Server 连接
```http
POST /mcp-servers/{server_id}/test
Authorization: Bearer {token}

Response 200:
{
  "success": true,
  "tools": [
    {
      "name": "string",
      "description": "string"
    }
  ]
}
```

---

## 执行日志

### 获取 Session 日志
```http
GET /sessions/{session_id}/logs
Authorization: Bearer {token}
Query: ?page=1&page_size=50

Response 200:
{
  "items": [
    {
      "id": "uuid",
      "action": "tool_call",
      "input": "string",
      "output": "string",
      "tokens_input": 100,
      "tokens_output": 200,
      "duration_ms": 1500,
      "status": "success",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100
}
```

### 获取 Token 使用统计
```http
GET /token-usage
Authorization: Bearer {token}
Query: ?start_date=2024-01-01&end_date=2024-01-31

Response 200:
{
  "total_input_tokens": 1000000,
  "total_output_tokens": 500000,
  "total_cost": 15.50,
  "by_model": [
    {
      "model_name": "claude-sonnet-4-6",
      "input_tokens": 800000,
      "output_tokens": 400000,
      "cost": 12.00
    }
  ],
  "by_date": [
    {
      "date": "2024-01-01",
      "input_tokens": 50000,
      "output_tokens": 25000,
      "cost": 0.75
    }
  ]
}
```

---

## 错误响应

所有 API 在发生错误时返回统一格式：

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": {}
  }
}
```

### 常见错误码

| HTTP 状态码 | 错误码 | 说明 |
|------------|--------|------|
| 400 | INVALID_REQUEST | 请求参数无效 |
| 401 | UNAUTHORIZED | 未认证 |
| 403 | FORBIDDEN | 权限不足 |
| 404 | NOT_FOUND | 资源不存在 |
| 409 | CONFLICT | 资源冲突 |
| 422 | UNPROCESSABLE_ENTITY | 无法处理的实体 |
| 429 | RATE_LIMIT_EXCEEDED | 请求过于频繁 |
| 500 | INTERNAL_ERROR | 服务器内部错误 |