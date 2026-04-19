# Git 工作流规范

本文档定义团队 Git 使用规范，所有成员必须遵守。

## 分支策略

采用简化的 Git Flow:

- `main`:主分支，保持永远可用状态，只接受来自 `dev` 的合并
- `dev`:集成分支，所有 feature 分支合并到此
- `feature/<模块>-<简短描述>`:功能分支，例如 `feature/M1-login`、`feature/M2-post-list`
- `fix/<简短描述>`:修复分支，例如 `fix/login-redirect`
- `docs/<简短描述>`:纯文档分支，例如 `docs/requirements-use-case`

**禁止直接向 `main` 或 `dev` 推送代码**，必须通过 Pull Request。

## 开发流程

1. 从最新 `dev` 切出功能分支:
```bash
   git checkout dev
   git pull origin dev
   git checkout -b feature/M1-login
```
2. 在分支上开发
3. 推送到远端:
```bash
   git push -u origin feature/M1-login
```
4. 在 GitHub 上发起 Pull Request，目标分支 `dev`
5. 至少 1 名其他成员 approve 后方可合并
6. 合并后删除 feature 分支

## Commit Message 规范

采用 Conventional Commits 格式:

```
<type>(<scope>): <subject>

<body>(可选)
```

**type 枚举**:
- `feat`:新功能
- `fix`:修复 bug
- `docs`:文档变更
- `style`:代码格式(不影响功能)
- `refactor`:重构
- `test`:测试相关
- `chore`:构建、依赖、配置等杂项

**scope**:模块名，例如 `M1`、`M2`、`infra`、`docs`

**示例**:
- `feat(M1): 添加用户登录接口`
- `fix(M2): 修复帖子列表分页错误`
- `docs(specs): 更新 Git 工作流规范`
- `chore(infra): 升级 Spring Boot 版本`

**禁止的 commit message**:
- `update`、`修改`、`fix bug`、`aaa` 这类无意义描述
- 中英文混杂且描述不清

## Pull Request 规范

PR 标题格式与 commit message 一致。

PR 描述必须包含:
- **做了什么**:1-3 句话说明本次改动
- **为什么这么做**:如涉及设计选择需说明
- **如何测试**:reviewer 如何验证
- **关联 Issue**:如有请填 `Closes #xx`

Reviewer 的职责:
- 读懂代码，不懂就问，不懂不准 approve
- 检查是否符合代码规范
- 检查是否有遗漏的测试
- **重点**:如果代码由 AI 生成，提问作者是否能解释逻辑

## 合并策略

- 使用 **Squash and merge**:feature 分支的多个小 commit 压成一个干净 commit 合入 `dev`
- `dev` → `main` 使用 **Merge commit**:保留集成历史

## 冲突处理

- 本地先 rebase:`git fetch origin && git rebase origin/dev`
- 冲突解决后继续:`git rebase --continue`
- 强推到自己的 feature 分支:`git push -f origin feature/xxx`(只对自己的分支)
- **禁止**在公共分支(`main`/`dev`)强推

## 受保护分支设置

仓库管理员需在 GitHub Settings → Branches 配置:
- `main`:禁止直接推送、要求 PR、要求 1 个 approve、禁止强推
- `dev`:禁止直接推送、要求 PR、要求 1 个 approve

## 标签(Tag)

每次 Review 前打 tag，便于回溯:
- `review-1`:第一次 Review 版本
- `review-2`:第二次 Review 版本
- `review-3`:第三次 Review 版本