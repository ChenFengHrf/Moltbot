# Agent Platform 项目进度监控

## 汇报周期
每 10 分钟自动汇报进度

## 汇报内容

### 1. 各 Agent 产出检查
```bash
# 产品经理
ls docs/shared/product/

# 后端开发
find backend -name "*.py"

# 前端开发
find frontend -name "*.tsx"

# 测试工程师
find backend/tests -name "*.py"
find frontend/src/__tests__ -name "*.test.*"

# 审查员
ls docs/shared/review/
```

### 2. 偷懒检查
- 产品经理: 最近10分钟是否有新产出？
- 后端开发: routes/ 目录是否创建？
- 前端开发: 页面组件是否完整？
- 测试工程师: 测试文件是否增加？

### 3. 汇报格式
```
📊 项目进度汇报 [时间]

| Agent | 状态 | 最新产出 |
|-------|------|---------|
| 产品经理 | ✅/❌ | 文件名 |
| 后端开发 | ✅/❌ | 文件名 |
| 前端开发 | ✅/❌ | 文件名 |
| 测试工程师 | ✅/❌ | 文件名 |
| 审查员 | ✅/❌ | 文件名 |

下一步: [行动项]
```

## 偷懒 Agent 处理
发现偷懒的 Agent 立即推动工作
