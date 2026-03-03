# Agent 团队协作规范

## 核心原则

### 1. 前后端接口对齐
- 后端新增接口 → 立即通知前端
- 前端调用接口 → 先确认后端已实现
- 接口定义变更 → 双方确认后再上线

### 2. 认证流程规范
**后端必须提供：**
- `POST /auth/login` - 登录
- `POST /auth/register` - 注册
- `GET /users/me` - 获取当前用户

**前端登录流程：**
```tsx
// 1. 登录获取 token
const token = await authApi.login(creds);
// 2. 先保存 token（关键！）
setAuth(token, null);
// 3. 再获取用户信息
const user = await authApi.getCurrentUser();
setAuth(token, user);
```

### 3. 状态管理陷阱
- 异步状态更新不是立即生效
- 需要状态的请求必须在状态保存后发起

### 4. 提交前自测清单

**后端：**
```bash
# 测试认证流程
curl -X POST /auth/register ...
curl -X POST /auth/login ...
curl -H "Authorization: Bearer $TOKEN" /users/me
```

**前端：**
- 登录/注册流程完整走一遍
- 确认 token 正确保存
- 确认页面正常跳转

### 5. 常见错误避免

| 错误 | 原因 | 解决 |
|------|------|------|
| 404 | 接口不存在 | 前后端对齐接口 |
| 401 | token 未传递 | 先保存再使用 |
| 500 | 后端代码错误 | 查日志修复 |

---

## 发生过的 Bug 记录

### 2026-03-02 认证流程问题
- 问题：前端调用 /users/me 时 token 未保存
- 原因：登录后立即调用，状态未更新
- 解决：先保存 token，再获取用户
