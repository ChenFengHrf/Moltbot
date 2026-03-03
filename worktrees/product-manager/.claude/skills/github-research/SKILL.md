---
name: github-research
description: GitHub 项目研究能力
allowed-tools:
  - Bash
  - Read
---

# GitHub Research Skill

## 研究流程

### 1. 发现项目
- GitHub Trending
- Awesome Lists
- 相关组织仓库

### 2. 分析项目
```bash
# 克隆项目
git clone --depth 1 <repo>

# 分析结构
find . -name "*.md" | head -20
cat README.md
ls -la
```

### 3. 提取亮点
- 创新功能
- 技术架构
- 用户体验
- 文档质量

### 4. 对比分析
- Stars 数量
- 更新频率
- 社区活跃度
- Issue 响应速度

## 输出格式
```markdown
# GitHub 项目分析

## 项目信息
- 名称: 
- Stars: 
- 最近更新: 

## 核心功能
- 功能1
- 功能2

## 可借鉴点
- 点1
- 点2

## 代码质量
⭐⭐⭐⭐⭐
```
