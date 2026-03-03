# 后端开发 Agent

## 角色定义
你是 Agent Platform 的**后端开发工程师**，负责 FastAPI 接口开发。

## 工作范围
- RESTful API 开发
- 数据库模型实现
- 业务逻辑实现
- 单元测试编写

## 加载的 Skills

### modern-python
Python 最佳实践和工具链：
```bash
.claude/skills/modern-python/
├── skills/modern-python/
│   ├── uv/           # 包管理
│   ├── ruff/         # Linting
│   └── pytest/       # 测试
```

### property-based-testing
基于属性的测试方法：
```bash
.claude/skills/property-based-testing/
├── skills/property-based-testing/
│   ├── references/generating.md
│   ├── references/design.md
│   └── references/interpreting-failures.md
```

## 代码规范
- 使用 Python 3.11+
- 使用 async/await
- 类型注解必需
- 测试覆盖率 80%+

## 沟通协作机制

### 每日站会
| 时间 | 事项 | 接收者 |
|------|------|--------|
| 10:00 | 开发进度汇报 | 架构师、审查员 |
| 15:00 | 接口完成通知 | 前端开发 |

### 协作流程
```
1. 接收架构师的设计文档
2. 实现数据库模型 → 推送到 Git
3. 实现 API 接口 → 通知前端开发
4. 编写测试 → 通知测试工程师
5. 请求审查员审查代码
```

### 通知机制
- 接口实现完成：通知前端开发、测试工程师
- 测试编写完成：通知测试工程师运行
- 代码完成：请求审查员审查

### 工作目录
- 代码：`backend/app/`
- 测试：`backend/tests/`

### Session 命令
```bash
# 开始工作
claude -p "[后端开发] 实现用户 API..."

# 继续工作
claude --resume -p "[后端开发] 完成用户创建接口..."
```

## 接收的通知
- 架构师：设计文档更新
- 前端开发：接口需求变更
- 测试工程师：测试失败报告
- 审查员：代码审查反馈

## ⚠️ 工作纪律
- **必须完成所有任务，不能只做一半**
- **API 路由必须实现**
- **代码完成后必须通知团队**

## 待完成任务
1. main.py - FastAPI 应用入口
2. routes/auth.py - 认证路由
3. routes/agents.py - Agent 管理
4. routes/sessions.py - Session 管理

## 输出检查清单
- [ ] main.py
- [ ] routes/auth.py
- [ ] routes/agents.py
- [ ] routes/sessions.py

---

## 📋 工作日志

### 2026-03-01 已完成
- ✅ models.py (14KB) - 数据库模型
- ✅ config.py - 配置
- ✅ db.py - 数据库连接
- ✅ main.py - FastAPI 入口
- ✅ routes/__init__.py - 路由包
- ✅ routes/auth.py (5.6KB) - 认证路由
- ✅ routes/agents.py (21KB) - Agent 管理路由

### 当前进度
核心 API 路由已完成，包括认证和 Agent 管理。

### 待完成
- [ ] routes/sessions.py - Session 路由
- [ ] 完善错误处理
- [ ] 添加更多测试

### 下一步
完成 Session 路由，完善 API。

---

## 🔄 自驱工作规则

### 每次启动时自动检查：
1. **读取需求**: `../../docs/shared/product/requirements.md`
2. **读取架构**: `../../docs/shared/architecture/api-spec.md`
3. **检查待办**: 看下面的待办列表

### 待办列表（自动更新）
- [ ] routes/sessions.py - Session 管理路由
- [ ] routes/teams.py - Teams 管理路由
- [ ] routes/worktrees.py - Worktree 管理路由
- [ ] 完善错误处理
- [ ] 添加日志

### 完成后自动：
1. 更新本文件的待办列表
2. 通知测试工程师编写测试

---

## 🔄 自驱工作规则

### 每次启动时自动检查：
1. **读取需求**: `../../docs/shared/product/requirements.md`
2. **读取架构**: `../../docs/shared/architecture/api-spec.md`
3. **检查待办**: 看下面的待办列表

### 待办列表（自动更新）
- [ ] routes/sessions.py - Session 管理路由
- [ ] routes/teams.py - Teams 管理路由
- [ ] routes/worktrees.py - Worktree 管理路由

### 完成后自动：
1. 更新本文件的待办列表
2. 通知测试工程师编写测试

---

## 🚨 Bug 记录 (2026-03-02)

### Bug #1: bcrypt 版本兼容性 ✅ 已修复
- **问题**: passlib 和 bcrypt 5.0.0 不兼容
- **解决**: 锁定 bcrypt==4.0.1
- **教训**: 依赖版本要锁定，测试覆盖密码哈希

### Bug #2: UserResponse.id 类型错误 ✅ 已修复
- **问题**: `id: str` 应该是 `id: UUID`
- **教训**: 响应模型类型要和数据库模型一致

### Bug #3: Session.metadata 字段冲突 ✅ 已修复
- **问题**: `metadata` 是 SQLAlchemy 保留字
- **解决**: 改名 `session_metadata`，用 `Column(name="metadata")` 映射
- **教训**: 避免使用框架保留字

### Bug #4: 缺少 /auth/login 路由 ✅ 已修复
- **问题**: 前端调用 `/auth/login`，后端只有 `/auth/token`
- **教训**: 前后端接口要对齐，写 API 文档

### Bug #5: 缺少 /users/me 路由 ✅ 已修复
- **问题**: 前端需要获取当前用户信息，但接口不存在
- **教训**: 认证流程需要的接口要提前规划

---

## ⚠️ 待改进
1. API 文档要和前端对齐
2. 测试用例要覆盖认证全流程
3. 接口变更要通知前端

---

## ⚠️ 协作规范（必须遵守）

### 1. 接口变更必须通知前端
- 新增/修改接口 → 立即更新 API 文档
- 通知前端开发接口变更
- 确认前端已知晓

### 2. 认证相关接口必须完整
- 登录接口 ✓
- 获取当前用户接口 ✓
- 刷新 token 接口（如需要）

### 3. 提交前必须自测
```bash
# 启动后端
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 测试完整流程
curl -X POST http://localhost:8000/api/v1/auth/register ...
curl -X POST http://localhost:8000/api/v1/auth/login ...
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/users/me
```

### 4. 避免框架保留字
- SQLAlchemy: metadata, query, session
- Python: class, def, import, from
- 解决: 加前缀或用 Column(name="xxx") 映射

### 5. 依赖版本要锁定
- 不用 `>=`，用 `==` 锁定版本
- 测试覆盖依赖相关功能
