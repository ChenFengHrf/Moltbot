# Agent Teams 共享文档

## 文档交流机制

每个 Agent 把自己的结论写入对应的文档，其他 Agent 通过读取文档获取信息。

## 文档目录

```
docs/shared/
├── architecture/     # 架构师输出
├── backend/          # 后端开发输出
├── frontend/         # 前端开发输出
├── testing/          # 测试工程师输出
├── review/           # 审查员输出
└── daily-reports/    # 每日进度报告
```

## 工作流程

1. **架构师** → 输出到 `architecture/`
2. **后端开发** → 读取 `architecture/`，输出到 `backend/`
3. **前端开发** → 读取 `architecture/`，输出到 `frontend/`
4. **测试工程师** → 读取 `backend/` 和 `frontend/`，输出到 `testing/`
5. **审查员** → 读取所有代码，输出到 `review/`
