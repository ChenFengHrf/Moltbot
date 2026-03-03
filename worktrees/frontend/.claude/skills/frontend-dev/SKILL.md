---
name: frontend-dev
description: React + TypeScript 前端开发规范
---

# Frontend Development Skill

## 技术栈
- React 18+
- TypeScript 5+
- TailwindCSS
- Vite

## 目录结构
```
frontend/
├── src/
│   ├── components/   # 可复用组件
│   ├── pages/        # 页面组件
│   ├── hooks/        # 自定义 Hooks
│   ├── services/     # API 服务
│   └── types/        # 类型定义
```

## 代码规范
- 函数式组件 + Hooks
- 组件命名: PascalCase
- 文件命名: kebab-case
- 所有组件必须有 TypeScript 类型

## 测试要求
- 使用 Vitest
- 使用 @testing-library/react
- 覆盖率 > 80%
