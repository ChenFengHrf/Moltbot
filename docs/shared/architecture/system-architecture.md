# Agent Platform 系统架构文档

## 1. 系统概述

Agent Platform 是基于 Claude Agent SDK 构建的多 Agent 协作平台，支持多模型供应商切换、Session 持久化、Git Worktree 隔离、自定义 Skills 和 MCP 协议集成。

## 2. 整体架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              用户界面层                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │  Dashboard  │ │Agent Editor │ │Session Mgr  │ │   Config    │          │
│  │   仪表盘    │ │  Agent编辑器 │ │  会话管理   │ │   配置中心   │          │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘          │
│                              React + TypeScript + TailwindCSS               │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                          REST API / WebSocket
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              应用服务层                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                        FastAPI Application                          │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │   │
│  │  │Agent Service│ │Session Svc  │ │ Model Svc   │ │ Worktree Svc│   │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │   │
│  │  │ Skill Svc   │ │  MCP Svc    │ │  Team Svc   │ │  Auth Svc   │   │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Agent 引擎层                                     │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                       Claude Agent SDK                               │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐   │   │
│  │  │   Skills    │ │     MCP     │ │   Memory    │ │   Hooks     │   │   │
│  │  │  技能系统   │ │ 协议适配器  │ │  记忆管理   │ │  钩子机制   │   │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘   │   │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐                    │   │
│  │  │  Worktree   │ │ Permission  │ │   Models    │                    │   │
│  │  │  工作树管理  │ │  权限控制   │ │  模型适配   │                    │   │
│  │  └─────────────┘ └─────────────┘ └─────────────┘                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              数据存储层                                       │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐               │
│  │   PostgreSQL    │ │       Redis     │ │   Git Repos     │               │
│  │  关系数据存储   │ │  缓存 & 会话    │ │   Worktrees     │               │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 3. 核心组件设计

### 3.1 Agent 引擎

```python
# Agent 核心类
class Agent:
    id: UUID
    name: str
    system_prompt: str
    model: ModelProvider
    tools: List[Tool]
    skills: List[Skill]
    mcp_servers: List[MCPServer]
    permission_mode: PermissionMode

    async def run(self, message: str) -> AsyncIterator[Response]:
        """执行 Agent 任务，支持流式响应"""
        pass
```

### 3.2 Session 管理

```python
# Session 生命周期
class Session:
    id: UUID
    agent_id: UUID
    worktree_path: str
    messages: List[Message]
    status: SessionStatus  # active, paused, completed, error

    async def send_message(self, content: str) -> Response:
        """发送消息并获取响应"""
        pass

    async def resume(self) -> None:
        """恢复暂停的 Session"""
        pass

    def to_json(self) -> dict:
        """序列化 Session 用于持久化"""
        pass
```

### 3.3 Worktree 隔离

```
agent-platform/
├── worktrees/
│   ├── architect/      # 架构师 Agent 工作目录
│   │   └── .claude/
│   ├── backend/        # 后端开发 Agent 工作目录
│   │   └── .claude/
│   ├── frontend/       # 前端开发 Agent 工作目录
│   │   └── .claude/
│   ├── tester/         # 测试工程师 Agent 工作目录
│   │   └── .claude/
│   ├── reviewer/       # 审查员 Agent 工作目录
│   │   └── .claude/
│   └── docs/            # 文档工程师 Agent 工作目录
│       └── .claude/
```

### 3.4 Skills 系统

```python
# Skill 定义
class Skill:
    name: str
    description: str
    tools: List[str]      # 允许使用的工具
    workflows: List[str]  # 工作流文件
    references: List[str] # 参考文档
    hooks: Dict[str, str] # 钩子函数

# 内置 Skills
BUILTIN_SKILLS = {
    "architecture": Skill(
        name="architecture",
        tools=["Read", "Write", "Glob"],
        workflows=["design-system.md"]
    ),
    "fastapi": Skill(
        name="fastapi",
        tools=["Read", "Write", "Edit", "Bash"],
        workflows=["create-api.md"]
    ),
    "testing": Skill(
        name="testing",
        tools=["Read", "Bash", "Grep"],
        workflows=["write-tests.md"]
    )
}
```

### 3.5 MCP 协议集成

```python
# MCP Server 配置
class MCPServer:
    name: str
    transport: Literal["stdio", "http", "websocket"]
    command: Optional[str]  # for stdio
    url: Optional[str]      # for http/websocket
    env: Dict[str, str]

# 支持的 MCP Servers
DEFAULT_MCP_SERVERS = [
    MCPServer(
        name="filesystem",
        transport="stdio",
        command="mcp-server-filesystem"
    ),
    MCPServer(
        name="github",
        transport="stdio",
        command="mcp-server-github"
    )
]
```

## 4. 数据流架构

### 4.1 消息处理流程

```
用户输入 → WebSocket → Session Service → Agent Engine → Claude API
                ↑                                              │
                └──────────── 流式响应 ←───────────────────────┘
```

### 4.2 Agent 协作流程

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   用户请求    │────→│   协调 Agent  │────→│  架构师 Agent │
└──────────────┘     └──────────────┘     └──────────────┘
                            │                     │
                            ▼                     ▼
                     ┌──────────────┐     ┌──────────────┐
                     │  分发任务     │     │  设计文档     │
                     └──────────────┘     └──────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
       ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
       │ 后端 Agent   │ │ 前端 Agent   │ │ 测试 Agent   │
       └──────────────┘ └──────────────┘ └──────────────┘
              │             │             │
              ▼             ▼             ▼
       ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
       │  API 代码    │ │  UI 组件     │ │  测试用例    │
       └──────────────┘ └──────────────┘ └──────────────┘
              │             │             │
              └─────────────┼─────────────┘
                            ▼
                     ┌──────────────┐
                     │  审查员 Agent │
                     └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  合并代码    │
                     └──────────────┘
```

## 5. 技术选型

| 层级 | 技术 | 版本 | 说明 |
|------|------|------|------|
| 前端框架 | React | 18.x | UI 组件库 |
| 类型系统 | TypeScript | 5.x | 类型安全 |
| CSS 框架 | TailwindCSS | 3.x | 样式系统 |
| 后端框架 | FastAPI | 0.100+ | 异步 API |
| 数据库 | PostgreSQL | 15+ | 主数据库 |
| 缓存 | Redis | 7+ | 会话/缓存 |
| Agent SDK | Claude Agent SDK | latest | Agent 引擎 |
| 版本控制 | Git + Worktree | 2.38+ | 代码隔离 |

## 6. 部署架构

```
┌─────────────────────────────────────────────────────────────┐
│                        Load Balancer                        │
│                       (nginx / traefik)                     │
└─────────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
     ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
     │  Frontend   │ │  Frontend   │ │  Frontend   │
     │  Container  │ │  Container  │ │  Container  │
     └─────────────┘ └─────────────┘ └─────────────┘
            │               │               │
            └───────────────┼───────────────┘
                            ▼
                     ┌─────────────┐
                     │  API Gateway │
                     └─────────────┘
                            │
            ┌───────────────┼───────────────┐
            ▼               ▼               ▼
     ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
     │  Backend    │ │  Backend    │ │  Backend    │
     │  Container  │ │  Container  │ │  Container  │
     └─────────────┘ └─────────────┘ └─────────────┘
            │               │               │
            └───────────────┼───────────────┘
                            ▼
              ┌─────────────────────────────┐
              │     PostgreSQL Cluster      │
              │         + Redis             │
              └─────────────────────────────┘
```

## 7. 安全设计

### 7.1 认证授权

- JWT Token 认证
- Role-Based Access Control (RBAC)
- API Key 管理（加密存储）

### 7.2 数据安全

- 敏感配置加密存储
- API Key 脱敏显示
- Session 数据定期清理

### 7.3 沙箱隔离

- Worktree 文件系统隔离
- Agent 权限分级
- 网络访问控制

## 8. 监控与日志

### 8.1 监控指标

- Agent 执行时间
- API 响应延迟
- Token 消耗统计
- 错误率追踪

### 8.2 日志系统

- 结构化日志 (JSON)
- 日志级别分级
- 日志聚合与分析