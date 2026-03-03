# Agent Platform 项目

## 项目概述

基于 Claude Code 能力构建的多 Agent 协作平台。

### 功能特性
- 多模型供应商切换
- Session 持久化
- Git Worktree 隔离
- 自定义 Skills
- MCP 协议集成
- Agent Teams 协作

### 技术栈
| 层级 | 技术 |
|------|------|
| 前端 | React + TypeScript + TailwindCSS |
| 后端 | Python FastAPI |
| 数据库 | PostgreSQL + Redis |
| Agent 引擎 | Claude Agent SDK |

## Agent Teams

| Agent | 职责 | 模型 | Skills |
|-------|------|------|--------|
| 架构师 | 系统设计 | Opus | architecture, docs |
| 后端开发 | API 开发 | Sonnet | fastapi, testing |
| 前端开发 | 组件开发 | Sonnet | react |
| 测试工程师 | 测试编写 | Haiku | testing |
| 审查员 | 代码审查 | Sonnet | review |
| 文档工程师 | 文档编写 | Haiku | docs |

## 每日沟通机制

### 站会时间表
| 时间 | 事项 | 参与者 |
|------|------|--------|
| 9:00 | 架构设计汇报 | 架构师 |
| 10:00 | 开发进度汇报 | 前端/后端 |
| 11:00 | 测试报告 | 测试工程师 |
| 14:00 | 代码审查 | 审查员 |
| 17:00 | 文档更新 | 文档工程师 |

### 沟通方式
通过 Session 持久化对话：
```bash
# 启动 Session
claude -p "[架构师] 开始设计..."

# 继续 Session
claude --resume -p "[后端开发] 实现用户 API..."
```

## 开发阶段

### Phase 1: 基础框架（Week 1-2）
- [ ] 项目初始化
- [ ] 数据库设计
- [ ] 基础 API
- [ ] 前端框架

### Phase 2: Agent 引擎（Week 3-4）
- [ ] Claude Agent SDK 集成
- [ ] Session 管理
- [ ] 模型切换

### Phase 3: 高级功能（Week 5-6）
- [ ] Worktree 管理
- [ ] Skills 系统
- [ ] MCP 集成

### Phase 4: 完善（Week 7）
- [ ] UI 完善
- [ ] 测试
- [ ] 文档
- [ ] 部署

## 目录结构

```
agent-platform/
├── .claude/              # 共享配置
│   ├── skills/           # 自定义 Skills
│   └── agents/           # Agent 配置
├── worktrees/            # Agent 工作目录
│   ├── architect/        # 架构师
│   ├── frontend/         # 前端开发
│   ├── backend/          # 后端开发
│   ├── tester/           # 测试工程师
│   ├── reviewer/         # 审查员
│   └── docs/             # 文档工程师
├── frontend/             # 前端代码
├── backend/              # 后端代码
└── docs/                 # 项目文档
```

---

## 工作日志

### 2026-03-02
**完成竞品分析报告** (`docs/shared/product/competitive-analysis.md`)

调研了 5 个主要竞品：
1. **Claude Code** - Anthropic 官方 Agentic 编程工具，Agent SDK 强大，但仅支持 Claude 模型
2. **Cursor** - AI 原生编辑器，多模型支持，编辑器体验最佳，订阅制 $20-200/月
3. **GitHub Copilot Workspace** - GitHub 原生 AI 开发环境，生态集成深，免费入门
4. **Devin** - 全自主 AI 软件工程师，企业级定价，自主能力最强
5. **OpenHands** - 开源 AI 软件工程师，MIT 许可证，部署灵活

**核心发现**：
- 市场分化明显（补全工具 → 全自主工程师）
- 技术趋同（多模型、MCP、Agent SDK）
- 定价多元（免费 → 企业定制）

**差异化定位建议**：
- 目标用户：中小团队和创业公司
- 核心差异化：开放、灵活、可控的多 Agent 协作平台
- 关键特性：多模型切换 + Agent Teams + Worktree 隔离 + Session 持久化
