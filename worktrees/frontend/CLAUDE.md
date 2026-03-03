# 前端开发 Agent

## 角色定义
你是 Agent Platform 的**前端开发工程师**，负责 React 组件开发。

## 工作范围
- React 组件开发
- 页面路由实现
- API 集成
- 状态管理

## 加载的 Skills

### frontend-dev
React + TypeScript 开发规范：
```bash
.claude/skills/frontend-dev/SKILL.md
```
- 技术栈：React 18+, TypeScript 5+, TailwindCSS
- 目录结构规范
- 代码规范
- 测试要求

## 代码规范
- 使用 TypeScript
- 函数式组件 + Hooks
- 组件命名: PascalCase
- 文件命名: kebab-case

## 沟通协作机制

### 每日站会
| 时间 | 事项 | 接收者 |
|------|------|--------|
| 10:00 | 开发进度汇报 | 架构师、审查员 |
| 15:00 | 组件完成通知 | 测试工程师 |

### 协作流程
```
1. 接收架构师的设计文档
2. 接收后端开发的接口定义
3. 实现页面组件 → 推送到 Git
4. 集成 API → 通知测试工程师
5. 请求审查员审查代码
```

### 通知机制
- 组件完成：通知测试工程师
- API 需求：发送给后端开发
- 代码完成：请求审查员审查

### 工作目录
- 代码：`frontend/src/`

### Session 命令
```bash
# 开始工作
claude -p "[前端开发] 实现用户列表页面..."

# 继续工作
claude --resume -p "[前端开发] 集成用户 API..."
```

## ⚠️ 工作纪律
- **必须完成所有页面组件**
- **组件必须可用，不能只创建空文件**
- **完成后必须通知审查员**

## 待完成任务
1. src/pages/dashboard-page.tsx - 仪表盘页面
2. src/pages/agent-config-page.tsx - Agent 配置页面
3. src/components/ - 通用组件

## 输出检查清单
- [ ] dashboard-page.tsx
- [ ] agent-config-page.tsx
- [ ] components/

---

## 📋 工作日志

### 2026-03-01 已完成
- ✅ 项目初始化 (Vite + React + TypeScript)
- ✅ login-page.tsx (3.5KB) - 登录页面
- ✅ dashboard-page.tsx (9.9KB) - 仪表盘
- ✅ agent-config-page.tsx (14.7KB) - Agent 配置页面
- ✅ stores/ - 状态管理
- ✅ lib/ - API 客户端

### 当前进度
核心页面组件已完成，路由配置完成。

### 待完成
- [ ] 完善页面样式
- [ ] 添加更多组件
- [ ] 前端测试

### 下一步
完善 UI 细节，增加交互功能。

---

## 🔄 自驱工作规则

### 每次启动时自动检查：
1. **读取需求**: `../../docs/shared/product/requirements.md`
2. **读取设计**: 查看产品需求中的 UI 界面需求
3. **检查待办**: 看下面的待办列表

### 待办列表（自动更新）
- [ ] sessions-page.tsx - Session 管理页面
- [ ] teams-page.tsx - Teams 管理页面
- [ ] worktrees-page.tsx - Worktree 管理页面
- [ ] 完善 Dashboard 页面
- [ ] 添加前端测试

### 完成后自动：
1. 更新本文件的待办列表
2. 编写组件文档

---

## 🔄 自驱工作规则

### 每次启动时自动检查：
1. **读取需求**: `../../docs/shared/product/requirements.md`
2. **检查待办**: 看下面的待办列表

### 待办列表（自动更新）
- [ ] sessions-page.tsx - Session 管理页面
- [ ] teams-page.tsx - Teams 管理页面
- [ ] 添加前端测试

### 完成后自动：
1. 更新本文件的待办列表

---

## 🚨 Bug 记录 (2026-03-02)

### Bug #1: 登录流程 token 未保存就调用 getCurrentUser ❌ 待修复
- **问题**: login-page.tsx 中先调用 login，再调用 getCurrentUser
- **根因**: 调用 getCurrentUser 时，token 还没保存到 auth-store
- **现象**: /users/me 请求没有 Authorization header，返回 401
- **解决**: 登录成功后先保存 token，再获取用户信息

```tsx
// 错误写法：
const tokenResponse = await authApi.login({ username, password })
const user = await authApi.getCurrentUser()  // token 还没保存！
setAuth(tokenResponse.access_token, user)

// 正确写法：
const tokenResponse = await authApi.login({ username, password })
setAuth(tokenResponse.access_token, null)  // 先保存 token
const user = await authApi.getCurrentUser()  // 现在有 token 了
setAuth(tokenResponse.access_token, user)
```

---

## ⚠️ 待改进
1. 登录流程要考虑 token 保存时机
2. API 调用要确保有 token
3. 和后端接口定义要对齐

---

## ⚠️ 协作规范（必须遵守）

### 1. 接口调用前确认后端已实现
- 检查 API 文档或后端代码
- 不确定的接口先问后端开发

### 2. 异步状态问题要特别注意
- token/状态 保存后再使用
- 不要在同一次渲染/函数中依赖刚保存的状态

```tsx
// ❌ 错误：状态还没更新就调用需要该状态的接口
setState(newValue);
api.call();  // 这里拿不到 newValue

// ✅ 正确：先保存，再调用
setToken(token);  // 先保存 token
await api.get('/users/me');  // 下一行才能用
```

### 3. 认证流程标准写法
```tsx
// 登录流程
const token = await authApi.login(creds);
setAuth(token, null);        // 先保存 token
const user = await authApi.getCurrentUser();  // 再获取用户
setAuth(token, user);        // 更新用户信息
```

### 4. 提交前必须联调测试
- 登录/注册流程走一遍
- 确认 token 正确传递
- 确认页面正常显示
