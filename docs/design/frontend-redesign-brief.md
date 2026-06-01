# Campus BBS 前端重构 — 工程化设计 Brief

> 状态：草稿，待人工审核  
> 日期：2026-05-30  
> 基于：`frontend-redesign-workflow.md` 脑暴结果与人工选择  
> 约束：不修改后端 API 契约，不新增未确认业务功能

---

## 1. 设计原则

### 1.1 内容优先，界面退让

布局和装饰服务于帖子、评论、板块等核心内容的快速获取，不做展示型 hero 或纯装饰背景。

**为什么适合校园论坛**：学生的核心需求是找帖、看帖、发帖，每一步都需要减少视觉噪音，让内容本身成为页面主角。

### 1.2 克制一致，token 驱动

全站视觉通过 design tokens 管理——色彩、间距、圆角、字体统一收敛到一套变量。组件风格克制，不追求差异化装饰。

**为什么适合校园论坛**：论坛页面多、状态多，只有 token 驱动的一致性才能让新页面开发和维护成本可控。

### 1.3 高频路径最短化

首页、板块、帖子详情、发帖——这四个高频路径的点击深度不超过 2 层。搜索、通知保持全局可达。

**为什么适合校园论坛**：学生使用碎片化时间浏览，路径越短、操作越少，留存和发帖意愿越高。

### 1.4 响应式原生，移动端不打折

每个页面从一开始就考虑移动端布局，而非桌面设计完后再适配。移动端采用顶部折叠菜单，不引入底部导航。

**为什么适合校园论坛**：大量学生在手机上使用论坛，移动端体验直接决定日活。

### 1.5 管理与阅读双模态

普通用户面向阅读和浏览优化；管理后台在同一 token 体系下，允许更高信息密度和批量操作效率。

**为什么适合校园论坛**：版主和管理员需要快速审帖、管理用户，其效率需求与普通浏览截然不同，但视觉语言应保持统一。

---

## 2. 信息架构

### 2.1 全局导航结构

```
┌─────────────────────────────────────────────────────────┐
│  [Logo/Campus BBS]   [搜索栏]          [通知] [用户菜单]  │
│  ──────────────────────────────────────────────────────  │
│  导航链接: 首页 · 版面列表 · 新帖 · 搜索 · 积分榜        │
│  (移动端: 折叠至 ☰ 菜单)                                │
└─────────────────────────────────────────────────────────┘
```

**调整要点（对比现有 DefaultLayout）**：
- 搜索栏从 topbar 中间区独立行 → 收窄为导航栏内嵌的紧凑搜索（桌面端），移动端折叠进菜单
- 导航链接保持现有 5 项（版面列表、新帖、搜索、通知、积分榜），不新增
- 通知入口保留 NotificationDropdown 组件，位置不变
- 管理员额外显示「管理后台」入口链接

### 2.2 普通用户核心路径

```
首页 ──┬── 热帖列表 ──→ 帖子详情 ──→ 评论/点赞/收藏
       ├── 板块入口 ──→ 板块帖子列表 ──→ 帖子详情
       ├── 发帖入口 ──→ PostCreateView
       └── 搜索 ──→ 搜索结果 ──→ 帖子详情

全局可达: 通知、个人中心、积分榜
```

### 2.3 管理员路径

```
DefaultLayout 导航 → 管理后台入口
AdminLayout ──┬── 数据总览 (Dashboard)
              ├── 用户管理
              ├── 帖子管理
              ├── 评论管理
              ├── 板块管理
              ├── 举报管理
              └── 审计日志
              ← 返回前台
```

AdminLayout 保持现有侧边栏 + 顶栏结构，token 对齐到新体系。

### 2.4 移动端导航策略

- **顶部折叠菜单（☰）**：折叠导航链接 + 搜索 + 管理入口
- 不使用底部 Tab 导航
- 用户菜单保持 chip + dropdown 模式，移动端隐藏文字只显示头像
- 通知 badge 始终可见
- 搜索在 ≤960px 时隐藏搜索栏，进入折叠菜单或导航到 `/search` 页面

---

## 3. 页面级方案

### 3.1 首页 (HomeView)

**布局**：
```
┌────────────────────────────────────┐
│  简洁欢迎横幅（1-2行文字 + 发帖按钮）│  ← 弱化 hero，缩小高度
├─────────────────┬──────────────────┤
│  板块列表（2列卡片）│  热帖推荐（sticky）│
│  最多6个板块     │  周/月/总 tab切换  │
│  + 查看全部链接  │  带排名序号列表   │
└─────────────────┴──────────────────┘
```

**当前改进方向**：
- hero 区域从 `clamp(1.6rem, 2vw+1rem, 2.2rem)` 标题 + 副标题 + 双按钮 → 缩减为一行欢迎语 + 一个发帖按钮，减少首屏占比
- 板块列表和热帖推荐保持双栏布局（现有 `home-layout` 结构可沿用）
- 热帖切换 tab 保持现有交互

**关键交互**：板块卡片点击进入板块、热帖标题点击进入详情、发帖按钮跳转 PostCreateView

**空状态**：板块列表空 → "暂无板块"占位；热帖空 → "暂无热帖"占位（现有逻辑保留）

**加载状态**：保留现有 `boardsLoading` / `hotLoading` 的 "加载中..." 文字

**错误状态**：需新增——网络错误时显示 inline-error + 重试按钮

### 3.2 板块列表 (BoardsView) / 板块详情 (BoardView)

**BoardsView 布局**：
```
┌─────────────────────────────────┐
│  页面标题：所有板块              │
│  板块卡片网格（3列桌面 / 1列移动）│
│  BoardCard × N                 │
└─────────────────────────────────┘
```

**BoardView 布局**：
```
┌─────────────────────────────────┐
│  板块信息头：名称 + 描述 + 版主  │
│  排序/筛选栏：最新 / 最热 / 精华 │
│  帖子列表（PostCard 堆叠）      │
│  分页 / 加载更多                │
└─────────────────────────────────┘
```

**关键交互**：排序切换不刷新页面（路由 query 参数）、帖子卡片点击进入详情

**空状态**：该板块无帖子 → "暂无帖子，来发第一帖？"

**加载/错误**：加载中文字 + 错误时 inline-error + 重试

### 3.3 帖子卡片 (PostCard)

**现有结构已合理**，调整方向：
- 统一使用 design-tokens 色值替代 `style.css` 中的旧 `--accent`（当前 `#2563eb`）→ 使用新 `--color-accent`（`#2E7D60`）
- `post-board-tag` 的背景色从蓝色系 → sage 系
- `pin-badge` / `feat-badge` 对齐到 `--color-accent` / `--color-warm`
- 保持现有 grid 布局、meta 信息（作者、时间、浏览、评论）

### 3.4 帖子详情与评论 (PostDetailView)

**布局**：
```
┌──────────────────────────────────┐
│  面包屑：首页 > 板块名 > 帖子标题 │
├──────────────────────────────────┤
│  帖子正文区（max-width: 720px）  │
│  ├ 标题                         │
│  ├ 作者 · 时间 · 浏览数          │
│  ├ Markdown 渲染正文            │
│  ├ 附件列表                     │
│  └ 操作栏：点赞 · 收藏 · 举报    │
├──────────────────────────────────┤
│  评论区                         │
│  ├ CommentInput（顶部发评论）    │
│  ├ CommentList（层级嵌套）       │
│  └ 加载更多评论                  │
└──────────────────────────────────┘
```

**关键交互**：
- 正文使用 `--font-reading`（Charter / Georgia 衬线体）提升阅读体验
- 正文行高使用 `--leading-relaxed: 1.75`
- 评论层级通过左侧缩进 + 连接线表达父子关系
- ActionBar 固定在正文底部，不浮动

**空状态**：暂无评论 → "还没有人评论，来说两句？"

**错误状态**：帖子不存在 → 404 提示 + 返回按钮；加载失败 → inline-error + 重试

### 3.5 发帖 / 编辑 (PostCreateView)

**布局**：
```
┌──────────────────────────────────────┐
│  页面标题：发布新帖 / 编辑帖子       │
├──────────────────┬───────────────────┤
│  主编辑区        │  发布选项侧栏     │
│  ├ 标题输入      │  ├ 选择板块       │
│  ├ 正文编辑器    │  ├ 匿名开关       │
│  └ 附件上传      │  ├ 草稿保存       │
│                  │  └ 发布按钮       │
└──────────────────┴───────────────────┘
移动端: 侧栏折叠到编辑区下方
```

**关键交互**：
- 编辑器区域使用 `--font-reading` 预览、`--font-sans` 编辑
- 附件上传显示进度条和缩略图预览
- 发布前校验（标题必填、板块必选）

**空状态**：不适用

**加载状态**：发布中 → 按钮 loading + 禁用

**错误状态**：提交失败 → inline-error 展示具体原因

### 3.6 搜索 (SearchView)

**布局**：
```
┌─────────────────────────────────┐
│  搜索输入框（大号，页面级）       │
│  搜索结果列表（PostCard 复用）   │
│  无结果 → "未找到相关内容"       │
└─────────────────────────────────┘
```

**关键交互**：回车或按钮触发搜索，URL query 参数 `?q=` 驱动，支持浏览器后退

**空状态**：初始无关键词 → "输入关键词搜索帖子"；有关键词无结果 → "未找到相关内容"

### 3.7 通知 (NotificationView)

**布局**：
```
┌─────────────────────────────────┐
│  页面标题：通知                  │
│  全部已读按钮                   │
│  通知列表（NotificationItem × N）│
│  分页                          │
└─────────────────────────────────┘
```

**关键交互**：点击通知跳转到对应帖子/评论；未读通知左侧有 accent 色标记

**空状态**：暂无通知 → "暂无新通知"

### 3.8 个人页 (ProfileView / UserView / UserProfileView)

**布局**：
```
┌─────────────────────────────────┐
│  用户信息头：头像 · 昵称 · 学号  │
│  个人统计：帖子数 · 评论数 · 积分│
│  Tab: 我的帖子 / 我的收藏       │
│  帖子列表（PostCard 复用）       │
└─────────────────────────────────┘
```

> **人工审核问题**：当前存在 3 个相关页面（`ProfileView`, `UserView`, `UserProfileView`），需确认是否合并为 2 个（自己的 profile + 他人的 profile）。

**空状态**：暂无帖子 → "还没有发过帖子"

### 3.9 管理后台 (AdminLayout + 各管理页)

**布局保持现有结构**：左侧边栏 + 顶栏 + 内容区

**调整方向**：
- Token 对齐：所有 `--accent` / `--border` / `--surface-card` 引用迁移到 design-tokens.css 中的 `--color-accent` / `--color-border` / `--color-surface`
- 数据表格 `.data-table` 保持高密度，行间距可适当收紧
- 管理操作按钮（删除、禁言、置顶等）统一使用 `.action-link` + `.action-link.danger` 模式
- 移动端侧边栏滑入保持现有实现

**空状态**：各管理列表空 → "暂无数据"

**加载/错误**：与前台统一

---

## 4. 组件策略

### 4.1 需要统一的基础组件

| 组件 | 说明 | 状态 |
|------|------|------|
| `BaseButton` | 统一 primary / secondary / ghost / danger 按钮 | 新建，替代 style.css 中的类 |
| `BaseInput` | 统一 input / textarea / select 样式 | 新建，封装 focus/error 状态 |
| `BaseTag` | 统一 badge / tag（板块标签、置顶/精华标记） | 新建 |
| `BaseDialog` | 统一 dialog / modal 容器 | 新建，合并现有 dialog-card 和 modal-card |
| `EmptyState` | 统一空状态占位 | 新建 |
| `InlineError` | 统一错误提示 + 重试 | 新建 |
| `LoadingSpinner` | 统一加载状态 | 新建，合并现有两套 loading 样式 |

### 4.2 需要保留的现有组件

| 组件 | 原因 |
|------|------|
| `PostCard` | 结构合理，只需 token 迁移 |
| `BoardCard` | 结构合理，只需 token 迁移 |
| `CommentInput` / `CommentItem` / `CommentList` | 评论三件套功能完整 |
| `NotificationDropdown` / `NotificationItem` | 通知功能完整 |
| `ActionBar` | 帖子操作栏功能完整 |
| `ReportDialog` | 举报功能完整 |
| `ChangePasswordDialog` | 功能完整，迁移到 BaseDialog 容器 |
| `LoadingOverlay` | 保留，内部样式对齐新 token |
| `ToastHost` | 保留，内部样式对齐新 token |

### 4.3 建议拆分或合并

| 操作 | 说明 |
|------|------|
| 合并 `dialog-card` + `modal-card` → `BaseDialog` | 现有 style.css 中有两套 dialog 样式，统一为一个组件 |
| 合并两套 loading 样式 → `LoadingSpinner` | style.css 中 `.loading-spinner` 定义了两次（48px 和 22px），统一为 size prop |
| 评估合并 `ProfileView` + `UserProfileView` | 当前存在路径重叠，待人工确认 |
| 拆分 `style.css` | 当前 1295 行全局 CSS 过长，建议按模块拆分（见 5.实施分批） |

### 4.4 组件命名建议

```
components/
├── base/              ← 新增：基础 UI 组件
│   ├── BaseButton.vue
│   ├── BaseInput.vue
│   ├── BaseTag.vue
│   ├── BaseDialog.vue
│   ├── EmptyState.vue
│   ├── InlineError.vue
│   └── LoadingSpinner.vue
├── board/
│   └── BoardCard.vue   ← 保留
├── comment/
│   ├── CommentInput.vue  ← 保留
│   ├── CommentItem.vue   ← 保留
│   └── CommentList.vue   ← 保留
├── common/
│   ├── ChangePasswordDialog.vue  ← 保留，内部用 BaseDialog
│   ├── LoadingOverlay.vue        ← 保留
│   └── ToastHost.vue             ← 保留
├── notification/
│   ├── NotificationDropdown.vue  ← 保留
│   └── NotificationItem.vue      ← 保留
├── post/
│   ├── ActionBar.vue    ← 保留
│   └── PostCard.vue     ← 保留
└── report/
    └── ReportDialog.vue ← 保留，内部用 BaseDialog
```

---

## 5. Design Tokens

### 5.1 Token 迁移总览

**核心问题**：当前存在两套变量系统——

| 来源 | 文件 | 示例变量 | 状态 |
|------|------|----------|------|
| 旧 | `style.css` `:root` | `--accent`, `--text-secondary`, `--bg-primary`, `--surface-card`, `--border`, `--shadow-lg` | 被 22 个文件引用 |
| 新 | `design-tokens.css` `:root` | `--color-accent`, `--color-text-secondary`, `--color-bg`, `--color-surface`, `--color-border`, `--shadow-md` | 部分文件已使用 |

**迁移策略**：以 `design-tokens.css` 为唯一 token 来源。`style.css` 中的旧变量通过 fallback 别名过渡后逐步删除。

### 5.2 色彩层级

| Token | Light 值 | 用途 | 迁移说明 |
|-------|----------|------|----------|
| `--color-bg` | `#FAF9F6` | 页面背景（暖白） | 替代旧 `--bg-primary` |
| `--color-surface` | `#FFFFFF` | 卡片/面板背景 | 替代旧 `--surface`, `--surface-card`, `--bg-secondary` |
| `--color-surface-raised` | `#FFFFFF` | 弹层/浮层背景 | 新增，替代旧 `--surface-light` |
| `--color-text-primary` | `#1A1A1A` | 主文字 | 替代旧 `--text-primary`, `--text-dark` |
| `--color-text-secondary` | `#52525B` | 辅助文字 | 替代旧 `--text-secondary` |
| `--color-text-muted` | `#9A9A9A` | 弱化文字 | 沿用 |
| `--color-accent` | `#2E7D60` | 主交互色（muted sage） | 替代旧 `--accent`（`#2563eb` 蓝色）|
| `--color-accent-light` | `#EFF7F3` | 交互色浅底 | 新增 |
| `--color-accent-hover` | `#1E6B4F` | 交互色 hover | 替代旧 `--accent-strong` |
| `--color-border` | `#E5E2DD` | 默认边框 | 替代旧 `--border` |
| `--color-border-light` | `#EDEAE6` | 弱边框 | 新增 |
| `--color-divider` | `#D5D1CC` | 分割线 | 新增 |
| `--color-danger` | `#C53030` | 危险/错误 | 替代旧 `--danger` |
| `--color-danger-light` | `#FEF2F2` | 危险浅底 | 新增 |
| `--color-warm` | `#C27803` | 警告/精华 | 替代旧 `--warning`, `--accent-warm` |
| `--color-warm-light` | `#FFFBEB` | 警告浅底 | 新增 |

> **注意**：旧 `--success`（`#16a34a`）在新 token 中没有对应。需确认是否用 `--color-accent` 替代或新增 `--color-success`。

### 5.3 字体层级

| Token | 值 | 用途 |
|-------|-----|------|
| `--font-sans` | Geist, system-ui, PingFang SC... | UI 文字、导航、按钮、表单 |
| `--font-reading` | Charter, Georgia, Noto Serif SC... | 帖子正文、长文阅读 |
| `--font-mono` | Geist Mono, JetBrains Mono... | 代码块 |
| `--text-xs` ~ `--text-3xl` | 0.75rem ~ 2.25rem | 7 级字号 |
| `--leading-tight/normal/relaxed` | 1.2 / 1.6 / 1.75 | 行高 |

**迁移说明**：旧 `style.css` 的 `font-family` 全局声明需替换为 `var(--font-sans)`。帖子正文渲染区域应用 `--font-reading`。

### 5.4 间距

已有 `--space-1` 到 `--space-16`（4px 基准网格），沿用。

**迁移说明**：现有组件中的硬编码 `padding: 18px`、`gap: 22px` 等值应逐步收敛到最近的 token（如 `--space-5: 20px`、`--space-6: 24px`）。不要求一次性全部替换，可在每个 PR 中逐步收敛接触到的文件。

### 5.5 圆角

| Token | 值 | 用途 |
|-------|-----|------|
| `--radius-xs` | 2px | 小标签 |
| `--radius-sm` | 4px | 按钮内元素 |
| `--radius-md` | 6px | 卡片、输入框 |
| `--radius-lg` | 8px | 面板、对话框 |
| `--radius-full` | 9999px | 圆形头像、badge |

**迁移说明**：现有组件中 `border-radius: 10px`、`12px`、`14px`、`18px`、`22px` 值不一致。统一收敛到 `--radius-md`（6px）或 `--radius-lg`（8px）。这是视觉影响最大的改动之一，需逐步进行。

### 5.6 阴影

| Token | 值 | 用途 |
|-------|-----|------|
| `--shadow-sm` | `0 1px 2px rgba(26,26,26,0.03)` | 卡片默认 |
| `--shadow-md` | `0 2px 8px rgba(26,26,26,0.05)` | 卡片 hover、弹层 |

**迁移说明**：旧 `style.css` 中有 `--shadow-lg`（`0 12px 32px`）和多处硬编码 `box-shadow`。统一收敛到 `--shadow-sm` / `--shadow-md` 两级。去掉 hover 时的 `transform: translateY(-2px)` 上浮效果（违反"克制"原则），改为仅 `box-shadow` 加深。

### 5.7 状态色

| 状态 | Token | 底色 Token |
|------|-------|-----------|
| 危险/错误 | `--color-danger` | `--color-danger-light` |
| 警告 | `--color-warm` | `--color-warm-light` |
| 成功 | 待确认（见 5.2 注意） | — |
| 信息/强调 | `--color-accent` | `--color-accent-light` |

---

## 6. 实施分批

### PR 1: Token 基础设施与兼容桥接

**文件范围**：
- `frontend/src/assets/design-tokens.css` — 补充缺失 token（`--color-success` 待确认）
- `frontend/src/style.css` — 在 `:root` 中添加旧变量 → 新 token 的别名桥接（如 `--accent: var(--color-accent)`）
- `frontend/src/App.vue` — 确认 design-tokens.css 已被全局导入

**验收标准**：
- 旧变量名通过别名指向新 token，全站视觉不变
- 新 token 的 light/dark 主题都正常工作
- 无 CSS 变量 undefined 导致的回退

**测试建议**：手动在浏览器检查首页、帖子详情、管理后台，确认色彩无异常

**风险**：低。纯 CSS 变量别名，不改组件逻辑。

---

### PR 2: 基础组件库

**文件范围**：
- 新建 `frontend/src/components/base/` 目录
- 新建 `BaseButton.vue`, `BaseInput.vue`, `BaseTag.vue`, `BaseDialog.vue`, `EmptyState.vue`, `InlineError.vue`, `LoadingSpinner.vue`

**验收标准**：
- 每个组件支持必要的 props（如 BaseButton: variant, size, disabled, loading）
- 组件使用 design-tokens 变量
- 各组件可独立渲染、不依赖外部样式

**测试建议**：可在一个临时测试页面中渲染所有 base 组件的各 variant

**风险**：低。新增文件，不影响现有页面。

---

### PR 3: DefaultLayout 与全局导航重构

**文件范围**：
- `frontend/src/layouts/DefaultLayout.vue` — 导航结构调整
- `frontend/src/style.css` — topbar 相关样式迁移到 scoped 或拆分
- 关联：`NotificationDropdown.vue`

**验收标准**：
- 桌面端：导航栏 + 内嵌搜索 + 通知 + 用户菜单正常
- 移动端（≤960px）：折叠菜单包含导航链接 + 搜索入口
- 所有导航链接功能不变
- 管理员可见管理后台入口

**测试建议**：在 Chrome DevTools 模拟 375px / 768px / 1440px 三个断点，验证导航完整性

**风险**：中。全局 layout 改动影响所有页面，需仔细回归。

---

### PR 4: 首页 + 板块页 + 卡片组件 Token 迁移

**文件范围**：
- `frontend/src/views/HomeView.vue`
- `frontend/src/views/board/BoardsView.vue`
- `frontend/src/views/board/BoardView.vue`
- `frontend/src/components/board/BoardCard.vue`
- `frontend/src/components/post/PostCard.vue`

**验收标准**：
- 所有旧 `--accent` / `--border` / `--surface-card` 引用替换为新 token
- 首页 hero 缩减为简洁版
- 卡片圆角统一到 `--radius-md` / `--radius-lg`
- 去掉 hover 上浮动画，改为 shadow 变化
- 空状态使用 `EmptyState` 组件
- 色彩从蓝色系完全切换到 sage 系

**测试建议**：对比改动前后截图，确认无遗漏的蓝色残留

**风险**：中。视觉变化大，需人工确认色彩方向满意。

---

### PR 5: 帖子详情 + 评论 + 发帖页

**文件范围**：
- `frontend/src/views/post/PostDetailView.vue` 或 `frontend/src/views/board/PostDetailView.vue`（当前存在两个同名文件，需确认）
- `frontend/src/views/post/PostCreateView.vue`
- `frontend/src/components/comment/CommentInput.vue`
- `frontend/src/components/comment/CommentItem.vue`
- `frontend/src/components/comment/CommentList.vue`
- `frontend/src/components/post/ActionBar.vue`

**验收标准**：
- 帖子正文使用 `--font-reading` + `--leading-relaxed`
- 评论层级有清晰的视觉缩进
- 发帖页编辑区 + 侧栏布局正常（桌面双栏，移动单栏）
- ActionBar token 对齐
- 所有错误/空状态使用 base 组件

**测试建议**：创建一篇包含 Markdown、代码块、图片附件的长帖，验证渲染效果

**风险**：中。涉及内容渲染和交互。

---

### PR 6: 次级页面 + 管理后台 Token 对齐

**文件范围**：
- `frontend/src/views/search/SearchView.vue`
- `frontend/src/views/notification/NotificationView.vue`
- `frontend/src/views/profile/ProfileView.vue`
- `frontend/src/views/profile/UserView.vue`
- `frontend/src/views/user/UserProfileView.vue`
- `frontend/src/views/leaderboard/LeaderboardView.vue`
- `frontend/src/layouts/AdminLayout.vue`
- `frontend/src/views/admin/*.vue`（7 个管理页面）
- `frontend/src/style.css` — 清理旧变量别名（PR1 的桥接），删除不再使用的旧 `:root` 变量

**验收标准**：
- 所有页面使用 design-tokens.css 变量，`style.css` 中不再有旧变量定义
- 管理后台视觉与前台统一（色彩、圆角、阴影）
- 个人页面路径澄清完成（如决定合并）
- `style.css` 行数显著缩减

**测试建议**：全站回归——每个页面至少访问一次，检查无 CSS 异常

**风险**：中高。文件多、改动面广，建议分 2-3 个子 PR 如果过大。

---

## 7. 风险与人工审核问题

### 7.1 已决定的问题（Gate 2 确认）

| # | 问题 | 决策 |
|---|------|------|
| 1 | `--color-success` | 新增 `--color-success: #2A8A5C`（light）/ `#4EBF8A`（dark），不复用 accent |
| 2 | PostDetailView 重复 | 保留 `views/board/PostDetailView.vue`（完整中文实现），删除 `views/post/PostDetailView.vue`（英文桩），迁移路由 import |
| 3 | Profile 三页 | 保留 `ProfileView`（`/profile`）+ `UserView`（`/user/:id`），删除未被路由引用的 `UserProfileView` |
| 4 | 圆角幅度 | 统一到 `--radius-md: 6px` / `--radius-lg: 8px`，不保留 10-22px |
| 5 | hover 上浮 | 全部去除 `translateY(-2px)`，改为 `box-shadow` 从 `--shadow-sm` 到 `--shadow-md` |
| 6 | style.css 拆分 | 保持单文件，逐 PR 将样式迁移到组件 scoped style |
| 7 | 暗色主题 | 本轮不纳入，延后到下一轮（tokens 已就绪）|

### 7.2 仍需关注的问题

1. **Geist 字体引入方式**：CDN 还是本地？如果本地，需确认许可证和打包配置。
2. **管理后台信息密度**：token 统一后，管理表格行高是否需要比前台更紧凑？需实际数据验证。
3. **附件上传 UI**：当前 PostCreateView 的附件体验未详细审查，可能需要在 PR5 中补充设计。

### 7.2 实现前必须确认的约束

1. **不修改后端 API 契约** — 前端改动纯视觉和交互层，不涉及新接口或字段变更。

2. **不新增业务功能** — 例如不新增标签筛选、不新增 @ 提及、不新增私信。如果某个页面方案隐含了新功能需求，需要回退到现有能力范围。

3. **渐进式迁移** — 每个 PR 上线后全站应可正常使用，不允许中间态破坏用户体验。旧变量的别名桥接确保过渡平滑。

4. **Geist 字体可用性** — `--font-sans` 指定了 Geist 字体。需确认该字体已引入（CDN 或本地），否则回退到 system-ui。

5. **管理后台回归** — 管理后台与前台共享 `style.css`，任何全局 CSS 改动都需在管理后台页面验证。
