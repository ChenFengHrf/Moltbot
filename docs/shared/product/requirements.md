# Agent Platform 产品需求文档 (PRD)

**版本**: v1.2
**更新时间**: 2026-03-01 16:00
**负责人**: 产品经理 Agent
**状态**: 待开发评审

---

## 一、产品概述

### 1.1 产品定位

Agent Platform 是基于 Claude Agent SDK 构建的多 Agent 协作开发平台。核心差异化价值：

| 差异化特性 | 竞品现状 | 我们的优势 |
|------------|----------|------------|
| Agent Teams 协作 | Cursor/Copilot 仅支持单 Agent 或异步子 Agent | 模拟真实开发团队角色分工，结构化协作 |
| Worktree 隔离 | 竞品均无此功能 | Git Worktree 实现代码隔离，避免冲突 |
| 每日站会机制 | 竞品无此功能 | 结构化团队沟通流程，进度透明 |
| 多模型组合 | 竞品支持多模型切换 | 按角色分配最优模型（架构师→Opus，测试→Haiku） |
| Issue 到 PR 自动化 | Copilot 已实现 ⚠️ | 需要追赶对标 |
| 代码库索引 | Cursor 已实现 ⚠️ | 需要追赶对标 |
| Team Spaces | Copilot 已实现 ⚠️ | 需要追赶对标 |

### 1.2 目标用户

- **开发者**: 需要 AI 辅助编程的个人开发者
- **团队**: 需要多 AI Agent 协作的创业团队
- **企业**: 需要私有化部署和定制化的企业

---

## 二、功能需求清单

### 2.1 P0 核心功能（Week 1-2 必须完成）

| ID | 功能模块 | 功能名称 | 描述 |
|----|----------|----------|------|
| P0-001 | Agent 管理 | Agent 创建与配置 | 创建 Agent 并配置系统提示词、模型、工具 |
| P0-002 | Agent 管理 | Agent Teams 定义 | 定义多 Agent 团队角色（架构师/开发/测试等） |
| P0-003 | Session 管理 | Session 创建与持久化 | 创建会话并持久化到数据库 |
| P0-004 | Session 管理 | Session 恢复与继续 | 恢复历史会话继续对话 |
| P0-005 | Worktree 管理 | Worktree 创建与隔离 | 为每个 Agent 创建独立 Git Worktree |
| P0-006 | Worktree 管理 | Worktree 状态查看 | 查看各 Worktree 的文件变更和 Git 状态 |
| P0-007 | 模型管理 | 多模型供应商支持 | 支持 Anthropic/OpenAI/Google 等模型切换 |
| P0-008 | 基础 API | 用户认证 | JWT 认证和基础用户管理 |
| P0-009 | 基础 UI | Dashboard 仪表盘 | 展示 Agent 状态、Session 列表、任务进度 |
| P0-010 | 基础 UI | Agent 编辑器 | Agent 配置界面（提示词、模型、工具选择） |
| P0-011 | Agent 能力 | Issue 到 PR 自动化 | Agent 自动处理 Issue 并创建 PR（对标 Copilot Coding Agents） |
| P0-012 | 代码理解 | 代码库索引 | 自动索引代码库，支持语义搜索（对标 Cursor） |
| P0-013 | 流式响应 | WebSocket 实时推送 | Agent 输出实时推送到前端（从 P1 提升） |
| P0-014 | Agent 能力 | 多文件编辑 | Agent 同时编辑多个相关文件（对标 Cursor Composer） |
| P0-015 | Agent 能力 | 变更预览 | 实时预览 Agent 变更内容 |

### 2.2 P1 重要功能（Week 3-4）

| ID | 功能模块 | 功能名称 | 描述 |
|----|----------|----------|------|
| P1-001 | Skills 系统 | Skills 创建与管理 | 创建自定义 Skills（技能定义、工具绑定） |
| P1-002 | Skills 系统 | 内置 Skills 库 | 提供架构设计、FastAPI、React、测试等内置 Skills |
| P1-003 | MCP 集成 | MCP Server 配置 | 配置和管理 MCP Servers |
| P1-004 | MCP 集成 | 文件系统 MCP | 集成文件系统 MCP Server |
| P1-005 | MCP 集成 | GitHub MCP | 集成 GitHub MCP Server |
| P1-006 | Agent 协作 | 任务分发与协调 | 协调 Agent 向团队成员分发任务 |
| P1-007 | Agent 协作 | 成果合并与审查 | 合并多个 Agent 的产出并审查 |
| P1-008 | Agent 能力 | Cloud Agents | 云端异步执行 Agent 任务（对标 Cursor Cloud Agents） |
| P1-009 | 知识管理 | Team Spaces | 团队知识库，共享上下文（对标 Copilot Spaces） |
| P1-010 | 集成能力 | GitHub Issue 集成 | 从 GitHub Issue 创建任务并同步状态 |
| P1-011 | Auto Memory | 对话记忆存储 | 自动保存对话上下文和学习内容 |
| P1-012 | Hooks 系统 | 事件钩子 | 支持工具调用前后、会话开始等事件钩子 |
| P1-013 | Agent 能力 | 自主任务规划 | Agent 自动分解复杂任务为子任务 |
| P1-014 | Agent 能力 | 迭代执行 | Agent 循环执行直到任务完成 |
| P1-015 | CI/CD 集成 | GitHub Actions | 自动运行测试和 CI 流程 |

### 2.3 P2 增强功能（Week 5-6）

| ID | 功能模块 | 功能名称 | 描述 |
|----|----------|----------|------|
| P2-001 | 每日站会 | 站会调度器 | 按时间表自动触发 Agent 汇报 |
| P2-002 | 每日站会 | 站会报告生成 | 生成结构化站会报告 |
| P2-003 | 记忆系统 | 长期记忆存储 | 使用向量数据库存储长期记忆 |
| P2-004 | 记忆系统 | 记忆检索 | 基于语义的相关记忆检索 |
| P2-005 | 权限管理 | Agent 权限分级 | 定义 Agent 的工具访问权限 |
| P2-006 | 权限管理 | 沙箱隔离 | 限制 Agent 的文件系统和网络访问 |
| P2-007 | 监控告警 | Token 消耗统计 | 统计各 Agent 的 Token 消耗 |
| P2-008 | 监控告警 | 执行日志 | 记录 Agent 执行过程和错误 |
| P2-009 | API Key 管理 | 多供应商 Key 管理 | 加密存储和管理各供应商 API Key |
| P2-010 | 模板系统 | Agent 模板库 | 预定义的 Agent 配置模板 |

---

## 三、用户故事

### 3.1 P0 用户故事

#### US-P0-001: 创建 Agent

```
作为 用户
我想要 创建一个新的 Agent
以便于 让 AI 帮我完成特定任务

验收标准:
- [ ] 可以设置 Agent 名称和描述
- [ ] 可以选择模型（Claude/GPT/Gemini）
- [ ] 可以编辑系统提示词
- [ ] 可以选择可用工具
- [ ] 保存后可以在列表中看到新 Agent
```

#### US-P0-002: 定义 Agent Teams

```
作为 团队负责人
我想要 定义一个 Agent 团队
以便于 模拟真实开发团队的协作

验收标准:
- [ ] 可以创建团队并命名
- [ ] 可以添加多个 Agent 角色
- [ ] 可以为每个角色分配模型（如架构师用 Opus）
- [ ] 可以为每个角色配置 Skills
- [ ] 可以设置角色的工作目录（Worktree）
```

#### US-P0-003: Session 持久化

```
作为 开发者
我想要 保存和恢复 Session
以便于 继续之前的对话和工作

验收标准:
- [ ] 发送消息后自动保存 Session
- [ ] 可以在列表中看到所有历史 Session
- [ ] 点击 Session 可以恢复完整对话历史
- [ ] 可以继续发送新消息
- [ ] 可以重命名和删除 Session
```

#### US-P0-004: Worktree 隔离

```
作为 团队负责人
我想要 每个 Agent 有独立的工作目录
以便于 避免代码冲突和相互干扰

验收标准:
- [ ] 创建 Agent 时自动创建 Worktree
- [ ] 每个 Worktree 是独立的 Git 工作树
- [ ] 可以查看每个 Worktree 的文件变更
- [ ] Worktree 之间文件互不影响
- [ ] 可以删除 Worktree 并清理资源
```

#### US-P0-005: 多模型切换

```
作为 用户
我想要 为不同 Agent 选择不同模型
以便于 平衡成本和能力

验收标准:
- [ ] 支持 Anthropic Claude（Opus/Sonnet/Haiku）
- [ ] 支持 OpenAI（GPT-4/GPT-4o）
- [ ] 支持 Google（Gemini）
- [ ] 可以配置各供应商的 API Key
- [ ] 切换模型后立即生效
```

#### US-P0-006: Issue 到 PR 自动化

```
作为 开发者
我想要 Agent 自动处理 GitHub Issue
以便于 减少重复性工作

验收标准:
- [ ] 接收 GitHub Webhook 事件
- [ ] 自动分析 Issue 内容和需求
- [ ] 自动规划实现方案
- [ ] 在 Worktree 中实现代码
- [ ] 自动运行测试验证
- [ ] 创建 Pull Request 并关联 Issue
- [ ] 支持 Issue 模板解析
```

#### US-P0-007: 代码库索引

```
作为 开发者
我想要 Agent 理解整个代码库
以便于 提供更准确的代码建议

验收标准:
- [ ] 自动扫描和解析代码库
- [ ] 生成代码 Embedding 并存储
- [ ] 支持语义搜索相关代码
- [ ] 支持 AST 符号索引
- [ ] 代码变更后自动更新索引
- [ ] 支持多种语言（Python/TypeScript/Go 等）
```

#### US-P0-008: 多文件编辑

```
作为 开发者
我想要 Agent 同时编辑多个相关文件
以便于 保持代码一致性

验收标准:
- [ ] Agent 自动识别相关文件
- [ ] 同时编辑多个文件保持一致性
- [ ] 支持跨文件重构
- [ ] 显示所有变更的 Diff
- [ ] 支持部分接受变更
```

### 3.2 P1 用户故事

#### US-P1-001: 创建自定义 Skill

```
作为 高级用户
我想要 创建自定义 Skill
以便于 让 Agent 掌握特定领域知识

验收标准:
- [ ] 可以定义 Skill 名称和描述
- [ ] 可以指定 Skill 可用的工具
- [ ] 可以上传参考文档
- [ ] 可以定义工作流步骤
- [ ] 可以将 Skill 分配给 Agent
```

#### US-P1-002: MCP Server 集成

```
作为 用户
我想要 连接外部 MCP Server
以便于 让 Agent 访问外部数据源和工具

验收标准:
- [ ] 支持 stdio 传输协议
- [ ] 支持 HTTP 传输协议
- [ ] 可以配置 MCP Server 命令和参数
- [ ] 可以查看 MCP Server 提供的工具列表
- [ ] 可以启用/禁用特定工具
```

#### US-P1-003: Agent 任务协作

```
作为 团队负责人
我想要 让多个 Agent 协作完成任务
以便于 模拟真实团队的开发流程

验收标准:
- [ ] 可以向协调 Agent 发送任务
- [ ] 协调 Agent 自动分解任务
- [ ] 任务自动分发给对应的 Agent
- [ ] 可以查看各 Agent 的执行进度
- [ ] 可以查看最终合并的结果
```

#### US-P1-004: WebSocket 流式响应

```
作为 用户
我想要 实时看到 Agent 的输出
以便于 了解执行进度和及时干预

验收标准:
- [ ] 建立 WebSocket 连接
- [ ] Agent 输出实时推送到前端
- [ ] 支持中断正在执行的任务
- [ ] 断线自动重连
- [ ] 显示 Token 使用量
```

#### US-P1-005: Cloud Agents

```
作为 开发者
我想要 Agent 在云端异步执行任务
以便于 不阻塞本地工作

验收标准:
- [ ] 可以启动云端 Agent 任务
- [ ] 任务在后台异步执行
- [ ] 完成后推送通知
- [ ] 可以查看执行日志
- [ ] 支持多任务并行
```

#### US-P1-006: Team Spaces

```
作为 团队负责人
我想要 建立团队知识库
以便于 Agent 共享团队上下文

验收标准:
- [ ] 可以创建 Team Space
- [ ] 可以上传文档和知识
- [ ] Agent 可以引用 Space 内容
- [ ] 支持多人协作编辑
- [ ] 知识自动关联相关代码
```

#### US-P1-007: 自主任务规划

```
作为 开发者
我想要 Agent 自动分解复杂任务
以便于 减少手动规划工作

验收标准:
- [ ] Agent 分析任务复杂度
- [ ] 自动分解为子任务
- [ ] 确定子任务执行顺序
- [ ] 识别任务依赖关系
- [ ] 生成执行计划供用户确认
```

### 3.3 P2 用户故事

#### US-P2-001: 每日站会

```
作为 团队负责人
我想要 自动化每日站会
以便于 了解团队工作进度

验收标准:
- [ ] 可以设置站会时间表
- [ ] 到时间自动触发各 Agent 汇报
- [ ] 生成结构化站会报告
- [ ] 报告包含：昨日完成、今日计划、阻塞问题
- [ ] 可以查看历史站会记录
```

#### US-P2-002: 记忆检索

```
作为 用户
我想要 Agent 记住之前的对话和决策
以便于 提供更连贯的协助

验收标准:
- [ ] 自动存储对话中的关键信息
- [ ] 可以按关键词搜索历史记忆
- [ ] 新对话可以引用相关历史记忆
- [ ] 可以手动删除特定记忆
- [ ] 记忆存储使用向量数据库
```

---

## 四、API 接口需求

### 4.1 Agent 管理 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/agents | 创建 Agent |
| GET | /api/agents | 获取 Agent 列表 |
| GET | /api/agents/{id} | 获取 Agent 详情 |
| PUT | /api/agents/{id} | 更新 Agent 配置 |
| DELETE | /api/agents/{id} | 删除 Agent |

### 4.2 Session 管理 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/sessions | 创建 Session |
| GET | /api/sessions | 获取 Session 列表 |
| GET | /api/sessions/{id} | 获取 Session 详情 |
| POST | /api/sessions/{id}/messages | 发送消息 |
| GET | /api/sessions/{id}/messages | 获取消息历史 |
| WebSocket | /ws/sessions/{id} | 实时消息流 |

### 4.3 Worktree 管理 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/worktrees | 创建 Worktree |
| GET | /api/worktrees | 获取 Worktree 列表 |
| GET | /api/worktrees/{id}/status | 获取 Git 状态 |
| POST | /api/worktrees/{id}/commit | 提交变更 |
| DELETE | /api/worktrees/{id} | 删除 Worktree |

### 4.4 模型管理 API

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/models/providers | 获取支持的供应商列表 |
| GET | /api/models/providers/{provider}/models | 获取供应商模型列表 |
| POST | /api/models/api-keys | 保存 API Key |
| GET | /api/models/api-keys | 获取 API Key 列表（脱敏） |

### 4.5 Issue 自动化 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/webhooks/github | GitHub Webhook 接收 |
| GET | /api/issues | 获取关联的 Issue 列表 |
| GET | /api/issues/{id}/status | 获取 Issue 处理状态 |
| POST | /api/issues/{id}/assign | 手动分配 Issue 给 Agent |
| GET | /api/issues/{id}/prs | 获取 Issue 创建的 PR |

### 4.6 代码库索引 API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/index/rebuild | 重建代码库索引 |
| GET | /api/index/status | 获取索引状态 |
| GET | /api/index/search | 语义搜索代码 |
| GET | /api/index/symbols | 符号搜索 |
| POST | /api/index/watch | 监听文件变更 |

### 4.7 Cloud Agents API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/cloud-tasks | 创建云端任务 |
| GET | /api/cloud-tasks | 获取云端任务列表 |
| GET | /api/cloud-tasks/{id} | 获取任务详情 |
| POST | /api/cloud-tasks/{id}/cancel | 取消任务 |
| GET | /api/cloud-tasks/{id}/logs | 获取任务日志 |

### 4.8 Team Spaces API

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/spaces | 创建 Team Space |
| GET | /api/spaces | 获取 Space 列表 |
| GET | /api/spaces/{id} | 获取 Space 详情 |
| POST | /api/spaces/{id}/documents | 上传文档 |
| GET | /api/spaces/{id}/documents | 获取文档列表 |
| DELETE | /api/spaces/{id}/documents/{docId} | 删除文档 |

---

## 五、数据库设计要点

### 5.1 核心实体

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│    User     │────→│    Agent    │────→│   Session   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Skill     │     │   Message   │
                    └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ MCP Server  │
                    └─────────────┘
```

### 5.2 主要表结构

```sql
-- Agent 表
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    system_prompt TEXT,
    model_provider VARCHAR(50),
    model_name VARCHAR(100),
    permission_mode VARCHAR(50),
    config JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Session 表
CREATE TABLE sessions (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id),
    worktree_path VARCHAR(500),
    status VARCHAR(50),
    metadata JSONB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Message 表
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES sessions(id),
    role VARCHAR(20),
    content TEXT,
    tokens_used INTEGER,
    created_at TIMESTAMP
);

-- Worktree 表
CREATE TABLE worktrees (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES agents(id),
    path VARCHAR(500) UNIQUE,
    branch VARCHAR(255),
    status VARCHAR(50),
    created_at TIMESTAMP
);
```

---

## 六、UI 界面需求

### 6.1 主要页面

| 页面 | 路由 | 功能描述 |
|------|------|----------|
| Dashboard | / | Agent 状态、任务进度、Token 消耗概览 |
| Agent 列表 | /agents | 所有 Agent 列表，支持搜索和筛选 |
| Agent 编辑 | /agents/:id | Agent 配置编辑界面 |
| Teams 管理 | /teams | Agent 团队定义和管理 |
| Session 列表 | /sessions | 历史会话列表 |
| Session 对话 | /sessions/:id | 实时对话界面 |
| Worktree 管理 | /worktrees | Worktree 状态查看和管理 |
| Settings | /settings | API Key、模型配置等 |

### 6.2 Dashboard 组件

```
┌─────────────────────────────────────────────────────────────┐
│  Agent Platform Dashboard                    [用户] [设置]  │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐            │
│ │ Agent 数量   │ │ 活跃 Session│ │ Token 消耗  │            │
│ │     6       │ │     3       │ │  125,000    │            │
│ └─────────────┘ └─────────────┘ └─────────────┘            │
├─────────────────────────────────────────────────────────────┤
│ 活跃 Agent Teams                                            │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 架构师 [Opus] │ 后端 [Sonnet] │ 前端 [Sonnet] │ 测试 [Haiku] ││
│ │ ● 设计中       │ ● 编码中      │ ○ 等待        │ ○ 等待      ││
│ └─────────────────────────────────────────────────────────┘│
├─────────────────────────────────────────────────────────────┤
│ 最近 Session                                                │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ 设计用户认证系统 - 架构师 - 10:30                         ││
│ │ 实现用户 API - 后端开发 - 09:15                           ││
│ └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

## 七、验收标准

### 7.1 Phase 1 验收标准（Week 1-2）

| 验收项 | 标准 |
|--------|------|
| Agent 创建 | 可以成功创建 Agent 并保存到数据库 |
| Session 持久化 | 刷新页面后 Session 仍然存在 |
| Worktree 隔离 | 各 Worktree 文件互不影响 |
| 模型切换 | 可以成功切换模型并获得响应 |
| 基础 UI | Dashboard 正确显示数据 |

### 7.2 Phase 2 验收标准（Week 3-4）

| 验收项 | 标准 |
|--------|------|
| Skills 系统 | 可以创建并应用自定义 Skill |
| MCP 集成 | 可以通过 MCP 访问文件系统和 GitHub |
| Agent 协作 | 可以协调多个 Agent 完成任务 |
| 流式响应 | WebSocket 正常推送实时响应 |

### 7.3 Phase 3 验收标准（Week 5-6）

| 验收项 | 标准 |
|--------|------|
| 每日站会 | 按时触发并生成报告 |
| 记忆系统 | 可以检索相关历史记忆 |
| 权限管理 | 权限限制正确生效 |

---

## 八、风险与依赖

### 8.1 技术风险

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| Claude Agent SDK 变更 | 高 | 封装抽象层，隔离 SDK 变化 |
| 模型 API 限流 | 中 | 实现请求队列和重试机制 |
| Worktree 冲突 | 中 | 实现自动冲突检测和告警 |

### 8.2 外部依赖

| 依赖 | 版本 | 用途 |
|------|------|------|
| Claude Agent SDK | latest | Agent 引擎 |
| PostgreSQL | 15+ | 数据存储 |
| Redis | 7+ | 会话缓存 |
| Git | 2.38+ | Worktree 管理 |

---

## 九、里程碑

| 里程碑 | 日期 | 交付物 |
|--------|------|--------|
| M1: 基础框架 | Week 2 | Agent/Session/Worktree 基础功能 |
| M2: 核心能力 | Week 4 | Issue 自动化/代码库索引/多文件编辑 |
| M3: Agent 引擎 | Week 6 | Skills/MCP/协作功能/Cloud Agents |
| M4: 高级功能 | Week 8 | 站会/记忆/权限/Team Spaces |
| M5: 生产就绪 | Week 10 | 测试/文档/部署/优化 |

---

## 十、竞品对标追踪

### 10.1 Cursor 最新功能

| 功能 | 版本 | 我们的对策 | 优先级 |
|------|------|------------|--------|
| Composer 1.5 | 2026 | P0-014 多文件编辑 | P0 |
| Cloud Agents | 2026 | P1-008 Cloud Agents | P1 |
| 代码库索引 | 2025 | P0-012 代码库索引 | P0 |
| 多模型支持 | 2025 | P0-007 多模型供应商 | P0 |
| 变更预览 | 2025 | P0-015 变更预览 | P0 |

### 10.2 Copilot 最新功能

| 功能 | 版本 | 我们的对策 | 优先级 |
|------|------|------------|--------|
| Coding Agents | 2026 | P0-011 Issue 到 PR | P0 |
| Copilot Spaces | 2026 | P1-009 Team Spaces | P1 |
| Agent Mode | 2026 | P1-013 自主规划 | P1 |
| GitHub 集成 | 2025 | P1-010 GitHub Issue | P1 |

### 10.3 差异化优势

| 优势 | 竞品现状 | 我们的状态 |
|------|----------|------------|
| Agent Teams 协作 | 无 | ✅ 核心差异化 |
| Worktree 隔离 | 无 | ✅ 核心差异化 |
| 每日站会 | 无 | ✅ 独特功能 |
| 结构化沟通 | 无 | ✅ 团队协作 |

---

**文档状态**: ✅ 完成，待开发团队评审

**下一步行动**:
1. 架构师评审技术可行性
2. 后端/前端开发估算工作量
3. 确认 Phase 1 详细排期
4. 启动 P0-011 和 P0-012 技术预研