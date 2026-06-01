# Campus BBS 前端重构实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 将已通过 Gate 3 的 Campus BBS 前端重构方案落地为可分批评审、可测试、可截图验证的 Vue 前端改动。

**架构：** 以 `frontend/src/assets/design-tokens.css` 作为唯一设计 token 来源，通过短期兼容桥接迁移旧变量；先建立基础 UI 组件，再改全局导航、首页/板块、帖子详情/发帖、次级页面和管理后台。每个批次都保持现有 API 契约和路由能力不变。

**技术栈：** Vue 3、Vite、Pinia、Vue Router、Vitest、@vue/test-utils、CSS design tokens。

---

## 0. Gate 4 决策输入

本计划基于以下人工选择：

- Gate 3 结论：有条件通过。
- 首页布局：保留当前样稿方向，即“板块主栏 + 热帖侧栏”。
- 发帖编辑器：不补 HTML demo，直接从 brief 实施。
- 管理后台：纳入第一轮实现。
- 板块图标：允许使用多色 token 序列。

非目标：

- 不改后端 API 契约。
- 不新增“关注”“热榜”“相关帖子”等未确认业务入口。
- 不引入底部导航。
- 不直接复制 HTML demo 类名和 CSS。
- 不禁用移动端缩放。

## 1. 文件结构与职责

### 新建文件

| 文件 | 职责 |
|---|---|
| `frontend/src/components/base/BaseButton.vue` | 统一 primary、secondary、ghost、danger 按钮 |
| `frontend/src/components/base/BaseInput.vue` | 统一 input、textarea、select 的容器、错误态和提示文本 |
| `frontend/src/components/base/BaseTag.vue` | 统一板块、置顶、精华、匿名等标签 |
| `frontend/src/components/base/EmptyState.vue` | 统一空状态 |
| `frontend/src/components/base/InlineError.vue` | 统一错误提示和重试按钮 |
| `frontend/src/components/base/LoadingSpinner.vue` | 统一小型和页面级加载状态 |
| `frontend/src/components/base/BaseButton.spec.js` | 验证按钮 variant、disabled、loading |
| `frontend/src/components/base/BaseInput.spec.js` | 验证输入组件 label、error、hint、textarea |
| `frontend/src/components/base/InlineError.spec.js` | 验证错误信息和 retry emit |
| `frontend/src/layouts/DefaultLayout.spec.js` | 验证导航、搜索、移动菜单、管理员入口 |
| `frontend/src/views/HomeView.spec.js` | 验证首页板块、热帖、错误态 |
| `frontend/src/components/board/BoardCard.spec.js` | 验证多色 token class 和内容 |
| `frontend/src/components/post/PostCard.spec.js` | 验证标签、meta 和 token class |

### 修改文件

| 文件 | 改动边界 |
|---|---|
| `frontend/src/assets/design-tokens.css` | 补充 success、board accent 序列、focus ring token |
| `frontend/src/style.css` | 建立旧变量到新 token 的桥接，收敛全局按钮、表单、panel、topbar、admin 通用样式 |
| `frontend/src/layouts/DefaultLayout.vue` | 统一顶部导航、搜索、通知、用户菜单、移动折叠菜单、管理员入口 |
| `frontend/src/layouts/AdminLayout.vue` | 管理后台 token 对齐和高密度表格样式 |
| `frontend/src/views/HomeView.vue` | 弱化 hero，保留板块主栏 + 热帖侧栏，补错误态 |
| `frontend/src/views/board/BoardsView.vue` | 使用统一状态组件和 token |
| `frontend/src/views/board/BoardView.vue` | 使用统一状态组件和 token，保持排序与分页 |
| `frontend/src/components/board/BoardCard.vue` | 多色 token 序列、去除上浮动画 |
| `frontend/src/components/post/PostCard.vue` | token 迁移、标签样式统一 |
| `frontend/src/views/post/PostDetailView.vue` | 保留现有完整实现，改中文 UI、token、阅读排版、状态组件 |
| `frontend/src/components/comment/CommentInput.vue` | token 对齐、按钮和错误态统一 |
| `frontend/src/components/comment/CommentItem.vue` | token 对齐、嵌套评论视觉统一 |
| `frontend/src/components/comment/CommentList.vue` | 中文文案、状态组件、排序控件统一 |
| `frontend/src/components/post/ActionBar.vue` | token 对齐和按钮状态统一 |
| `frontend/src/views/post/PostCreateView.vue` | 发帖编辑器视觉、侧栏、按钮、错误态统一 |
| `frontend/src/views/search/SearchView.vue` | 搜索页 token 和状态组件统一 |
| `frontend/src/views/notification/NotificationView.vue` | 通知页 token 和状态组件统一 |
| `frontend/src/components/notification/NotificationDropdown.vue` | topbar 内视觉统一 |
| `frontend/src/components/notification/NotificationItem.vue` | 通知项 token 对齐 |
| `frontend/src/views/profile/ProfileView.vue` | 个人页 token 和状态组件统一 |
| `frontend/src/views/profile/UserView.vue` | 他人主页 token 和状态组件统一 |
| `frontend/src/views/leaderboard/LeaderboardView.vue` | 积分榜 token 和状态组件统一 |
| `frontend/src/views/admin/*.vue` | 管理页表格、按钮、错误态、空状态统一 |

### 不修改文件

- `frontend/src/api/*.js`：不改接口路径、参数或响应解析。
- `frontend/src/router/index.js`：除非导航可见入口需要名称引用，不改路由契约。
- `frontend/src/router/admin.js`：不改管理路由结构。

## 2. 实施批次

### PR 1：Token 基础设施与兼容桥接

**文件：**
- 修改：`frontend/src/assets/design-tokens.css`
- 修改：`frontend/src/style.css`

- [ ] **步骤 1：记录当前基线**

运行：

```bash
cd frontend
npm test -- --run
npm run build
```

预期：测试通过，构建通过。如失败，记录失败测试名并先判断是否与本计划无关。

- [ ] **步骤 2：补充 token**

在 `design-tokens.css` 增加：

```css
--color-success: #2A8A5C;
--color-success-light: #ECFDF5;
--color-focus-ring: rgba(46, 125, 96, 0.16);
--color-board-1: #2E7D60;
--color-board-2: #3B82B4;
--color-board-3: #7C5CBF;
--color-board-4: #C27803;
--color-board-5: #2563AA;
--color-board-6: #9A6B4C;
```

暗色主题补充：

```css
--color-success: #4EBF8A;
--color-success-light: rgba(78, 191, 138, 0.12);
--color-focus-ring: rgba(93, 184, 154, 0.22);
```

- [ ] **步骤 3：桥接旧变量**

在 `style.css` 的 `:root` 中把旧变量改为引用新 token：

```css
--bg-primary: var(--color-bg);
--bg-secondary: var(--color-surface);
--surface: var(--color-surface);
--surface-light: var(--color-surface-raised);
--surface-card: var(--color-surface);
--border: var(--color-border);
--border-strong: var(--color-divider);
--text-primary: var(--color-text-primary);
--text-secondary: var(--color-text-secondary);
--text-dark: var(--color-text-primary);
--accent: var(--color-accent);
--accent-strong: var(--color-accent-hover);
--accent-warm: var(--color-warm);
--danger: var(--color-danger);
--success: var(--color-success);
--warning: var(--color-warm);
```

- [ ] **步骤 4：运行验证**

运行：

```bash
cd frontend
npm test -- --run
npm run build
```

预期：测试和构建通过。

- [ ] **步骤 5：Commit**

```bash
git add frontend/src/assets/design-tokens.css frontend/src/style.css
git commit -m "style: bridge frontend design tokens"
```

### PR 2：基础 UI 组件

**文件：**
- 创建：`frontend/src/components/base/BaseButton.vue`
- 创建：`frontend/src/components/base/BaseInput.vue`
- 创建：`frontend/src/components/base/BaseTag.vue`
- 创建：`frontend/src/components/base/EmptyState.vue`
- 创建：`frontend/src/components/base/InlineError.vue`
- 创建：`frontend/src/components/base/LoadingSpinner.vue`
- 创建：`frontend/src/components/base/BaseButton.spec.js`
- 创建：`frontend/src/components/base/BaseInput.spec.js`
- 创建：`frontend/src/components/base/InlineError.spec.js`

- [ ] **步骤 1：先写 BaseButton 测试**

`BaseButton.spec.js` 覆盖：

```js
it('renders variant and loading state', () => {
  const wrapper = mount(BaseButton, {
    props: { variant: 'primary', loading: true },
    slots: { default: '发布' },
  })
  expect(wrapper.classes()).toContain('base-button--primary')
  expect(wrapper.attributes('aria-busy')).toBe('true')
  expect(wrapper.text()).toContain('发布')
})
```

- [ ] **步骤 2：实现 BaseButton**

支持 props：

```js
variant: { type: String, default: 'secondary' }
size: { type: String, default: 'md' }
type: { type: String, default: 'button' }
loading: { type: Boolean, default: false }
disabled: { type: Boolean, default: false }
```

禁用条件：`:disabled="disabled || loading"`。

- [ ] **步骤 3：先写 BaseInput 测试**

覆盖 input、textarea、error：

```js
it('renders label, hint and error message', () => {
  const wrapper = mount(BaseInput, {
    props: {
      label: '帖子标题',
      modelValue: '',
      hint: '最多 100 字',
      error: '标题不能为空',
    },
  })
  expect(wrapper.text()).toContain('帖子标题')
  expect(wrapper.text()).toContain('最多 100 字')
  expect(wrapper.text()).toContain('标题不能为空')
  expect(wrapper.find('input').attributes('aria-invalid')).toBe('true')
})
```

- [ ] **步骤 4：实现 BaseInput**

支持 `modelValue`、`label`、`hint`、`error`、`as="input|textarea|select"`，并透传原生 attrs。

- [ ] **步骤 5：实现 BaseTag、EmptyState、InlineError、LoadingSpinner**

`InlineError` 必须在存在 retry 监听时渲染重试按钮：

```js
it('emits retry when retry button is clicked', async () => {
  const wrapper = mount(InlineError, {
    props: { message: '加载失败' },
    attrs: { onRetry: () => {} },
  })
  await wrapper.find('button').trigger('click')
  expect(wrapper.emitted('retry')).toHaveLength(1)
})
```

- [ ] **步骤 6：运行组件测试**

```bash
cd frontend
npm test -- --run src/components/base
npm run build
```

预期：base 组件测试通过，构建通过。

- [ ] **步骤 7：Commit**

```bash
git add frontend/src/components/base
git commit -m "feat: add base UI components"
```

### PR 3：DefaultLayout 与全局导航

**文件：**
- 修改：`frontend/src/layouts/DefaultLayout.vue`
- 创建：`frontend/src/layouts/DefaultLayout.spec.js`
- 修改：`frontend/src/components/notification/NotificationDropdown.vue`

- [ ] **步骤 1：编写布局测试**

测试管理员入口、搜索、移动菜单：

```js
it('shows admin link only for admin users', async () => {
  const wrapper = mount(DefaultLayout, {
    global: { stubs: { RouterLink: true, RouterView: true, NotificationDropdown: true } },
  })
  expect(wrapper.text()).toContain('管理后台')
})
```

测试搜索提交：

```js
it('navigates to search page with query', async () => {
  await wrapper.find('input[type="search"]').setValue('高数')
  await wrapper.find('form').trigger('submit')
  expect(routerPushMock).toHaveBeenCalledWith({ name: 'search', query: { q: '高数' } })
})
```

- [ ] **步骤 2：调整 template**

保留现有入口，不增加新业务链接。桌面结构：

```text
brand | nav links | search | notification | user menu
```

移动结构：

```text
brand | notification | avatar | menu button
drawer: nav links + search + admin link when allowed
```

- [ ] **步骤 3：调整样式**

使用 tokens：

- `--color-surface`
- `--color-bg`
- `--color-border`
- `--color-accent`
- `--radius-lg`
- `--shadow-sm`

去掉 topbar hover 上浮和大阴影。

- [ ] **步骤 4：运行验证**

```bash
cd frontend
npm test -- --run src/layouts/DefaultLayout.spec.js src/components/notification/NotificationDropdown.spec.js
npm run build
```

- [ ] **步骤 5：截图检查**

检查 1440px、768px、390px：

- 导航不换行挤压。
- 搜索框在桌面可见。
- 移动端抽屉包含版面列表、新帖、搜索、通知、积分榜。
- 管理员可见管理后台入口。

- [ ] **步骤 6：Commit**

```bash
git add frontend/src/layouts/DefaultLayout.vue frontend/src/layouts/DefaultLayout.spec.js frontend/src/components/notification/NotificationDropdown.vue
git commit -m "feat: redesign default layout navigation"
```

### PR 4：首页、板块与卡片组件

**文件：**
- 修改：`frontend/src/views/HomeView.vue`
- 创建：`frontend/src/views/HomeView.spec.js`
- 修改：`frontend/src/views/board/BoardsView.vue`
- 修改：`frontend/src/views/board/BoardView.vue`
- 修改：`frontend/src/components/board/BoardCard.vue`
- 创建：`frontend/src/components/board/BoardCard.spec.js`
- 修改：`frontend/src/components/post/PostCard.vue`
- 创建：`frontend/src/components/post/PostCard.spec.js`

- [ ] **步骤 1：为 HomeView 写测试**

覆盖板块、热帖和错误态：

```js
it('renders board list and hot posts', async () => {
  const wrapper = mount(HomeView, { global: { plugins: [createPinia()] } })
  await flushPromises()
  expect(wrapper.text()).toContain('板块列表')
  expect(wrapper.text()).toContain('热帖推荐')
})
```

错误态要求 store action reject 时显示 `InlineError` 文案和重试按钮。

- [ ] **步骤 2：调整 HomeView**

保留 Gate 3 人工选择：

```text
简短欢迎横幅
左侧：板块主栏
右侧：热帖 sticky 侧栏
移动端：热帖与板块纵向排列，热帖在板块前或后由视觉密度决定，不能溢出
```

不新增最近帖子流。

- [ ] **步骤 3：调整 BoardCard**

使用 board color class，不使用 inline style：

```js
const colorClass = computed(() => `board-card--tone-${((Number(board.id) || 1) % 6) + 1}`)
```

CSS 使用 `--color-board-1` 到 `--color-board-6`。

- [ ] **步骤 4：调整 PostCard**

置顶、精华、板块标签使用 `BaseTag` 或相同 token 规则。保留作者、时间、浏览、评论，不新增字段。

- [ ] **步骤 5：调整 BoardsView 和 BoardView**

使用 `LoadingSpinner`、`EmptyState`、`InlineError`。不改 `fetchBoards`、`fetchBoardDetail`、`fetchBoardPosts` 的接口调用。

- [ ] **步骤 6：运行验证**

```bash
cd frontend
npm test -- --run src/views/HomeView.spec.js src/components/board/BoardCard.spec.js src/components/post/PostCard.spec.js
npm run build
```

- [ ] **步骤 7：截图检查**

检查首页 1440px、390px，板块页 1440px、390px：

- 首页保留“板块主栏 + 热帖侧栏”。
- 热帖 sticky 不遮挡 topbar。
- 移动端无横向滚动。
- 没有蓝色旧 accent 残留。

- [ ] **步骤 8：Commit**

```bash
git add frontend/src/views/HomeView.vue frontend/src/views/HomeView.spec.js frontend/src/views/board frontend/src/components/board frontend/src/components/post
git commit -m "feat: redesign home boards and post cards"
```

### PR 5：帖子详情、评论与发帖编辑器

**文件：**
- 修改：`frontend/src/views/post/PostDetailView.vue`
- 修改：`frontend/src/views/post/PostDetailView.spec.js`
- 修改：`frontend/src/components/comment/CommentInput.vue`
- 修改：`frontend/src/components/comment/CommentItem.vue`
- 修改：`frontend/src/components/comment/CommentList.vue`
- 修改：`frontend/src/components/post/ActionBar.vue`
- 修改：`frontend/src/views/post/PostCreateView.vue`
- 修改：`frontend/src/views/post/PostCreateView.spec.js`

- [ ] **步骤 1：扩展 PostDetailView 测试**

把现有英文断言改为中文 UI：

```js
expect(wrapper.text()).toContain('3 条评论')
expect(wrapper.text()).toContain('最早')
expect(wrapper.text()).toContain('最新')
```

增加加载失败测试：

```js
it('shows retry action when post loading fails', async () => {
  client.get.mockRejectedValueOnce(new Error('network error'))
  const wrapper = mount(PostDetailView)
  await flushPromises()
  expect(wrapper.text()).toContain('加载帖子失败')
  expect(wrapper.find('button').text()).toContain('重试')
})
```

- [ ] **步骤 2：调整 PostDetailView**

采纳样稿：

- 面包屑：首页 > 板块 > 当前帖子。
- 正文 `max-width: var(--content-max-width)`。
- 正文使用 `--font-reading` 和 `--leading-relaxed`。
- 操作栏位于正文底部，不浮动。

不采纳：

- related sidebar。
- “关注”“热榜”导航。

- [ ] **步骤 3：调整评论组件**

中文化文案：

- `comments` → `条评论`
- `Oldest` → `最早`
- `Newest` → `最新`
- `Loading comments...` → `正在加载评论...`
- `No comments yet.` → `还没有评论，来说两句？`
- `Load more` → `加载更多`

- [ ] **步骤 4：调整 PostCreateView**

保持现有 API payload：

```js
{
  board_id,
  title,
  body,
  is_anonymous,
  is_draft,
}
```

视觉结构：

```text
页面标题
主编辑区：板块、标题、Markdown 编辑器
侧栏：匿名、保存草稿、发布
移动端：侧栏下移
```

不新增附件管理 API；保留现有 `uploadImage`。

- [ ] **步骤 5：运行验证**

```bash
cd frontend
npm test -- --run src/views/post/PostDetailView.spec.js src/views/post/PostCreateView.spec.js
npm run build
```

- [ ] **步骤 6：截图检查**

检查帖子详情和发帖页 1440px、390px：

- 正文行宽不超过 720px。
- 代码块可横向滚动。
- 评论嵌套不溢出。
- 发帖编辑器移动端不遮挡发布按钮。

- [ ] **步骤 7：Commit**

```bash
git add frontend/src/views/post frontend/src/components/comment frontend/src/components/post/ActionBar.vue
git commit -m "feat: redesign post reading and editor views"
```

### PR 6：次级页面与管理后台

**文件：**
- 修改：`frontend/src/views/search/SearchView.vue`
- 修改：`frontend/src/views/notification/NotificationView.vue`
- 修改：`frontend/src/views/notification/NotificationView.spec.js`
- 修改：`frontend/src/components/notification/NotificationItem.vue`
- 修改：`frontend/src/views/profile/ProfileView.vue`
- 修改：`frontend/src/views/profile/UserView.vue`
- 修改：`frontend/src/views/profile/UserView.spec.js`
- 修改：`frontend/src/views/leaderboard/LeaderboardView.vue`
- 修改：`frontend/src/layouts/AdminLayout.vue`
- 修改：`frontend/src/views/admin/AuditLogView.vue`
- 修改：`frontend/src/views/admin/BoardManageView.vue`
- 修改：`frontend/src/views/admin/CommentManageView.vue`
- 修改：`frontend/src/views/admin/DashboardView.vue`
- 修改：`frontend/src/views/admin/PostManageView.vue`
- 修改：`frontend/src/views/admin/ReportManageView.vue`
- 修改：`frontend/src/views/admin/UserManageView.vue`

- [ ] **步骤 1：保护现有通知测试**

运行：

```bash
cd frontend
npm test -- --run src/views/notification/NotificationView.spec.js src/components/notification/NotificationItem.spec.js
```

预期：当前测试通过后再改样式和文案。

- [ ] **步骤 2：迁移次级页面 token**

搜索、通知、个人页、积分榜使用：

- `BaseButton`
- `EmptyState`
- `InlineError`
- `LoadingSpinner`
- `--color-*` token

不改变请求参数和路由 query。

- [ ] **步骤 3：迁移 AdminLayout**

保持侧边栏 + 顶栏 + 内容区。管理后台允许更高信息密度：

```css
.data-table th,
.data-table td {
  padding: 8px var(--space-3);
}
```

所有旧蓝色 hover 改为 `--color-accent-light`。

- [ ] **步骤 4：迁移管理页**

逐页迁移：

- `DashboardView.vue`
- `UserManageView.vue`
- `PostManageView.vue`
- `CommentManageView.vue`
- `BoardManageView.vue`
- `ReportManageView.vue`
- `AuditLogView.vue`

保留现有表单字段、按钮事件和 store 调用。

- [ ] **步骤 5：运行验证**

```bash
cd frontend
npm test -- --run
npm run build
```

- [ ] **步骤 6：截图检查**

检查：

- 搜索页 1440px、390px。
- 通知页 1440px、390px。
- 个人页 1440px、390px。
- 管理后台 dashboard、users、posts、reports 1440px。
- 管理后台 390px 侧边栏可打开和关闭。

- [ ] **步骤 7：Commit**

```bash
git add frontend/src/views/search frontend/src/views/notification frontend/src/components/notification frontend/src/views/profile frontend/src/views/leaderboard frontend/src/layouts/AdminLayout.vue frontend/src/views/admin
git commit -m "style: align secondary pages and admin UI"
```

### PR 7：旧样式清理与最终验证

**文件：**
- 修改：`frontend/src/style.css`
- 修改：`docs/design/frontend-redesign-review-notes.md`
- 修改：`docs/design/frontend-redesign-implementation-plan.md`

- [ ] **步骤 1：扫描旧 token 残留**

运行：

```bash
rg "var\\(--accent|var\\(--text-secondary|var\\(--surface-card|var\\(--border\\)" frontend/src
```

预期：只允许 `style.css` 的桥接层保留旧变量。

- [ ] **步骤 2：扫描硬编码旧蓝色**

运行：

```bash
rg "#2563eb|#1d4ed8|37, 99, 235" frontend/src
```

预期：无结果，或只出现在历史注释中。样式中出现则改为新 token。

- [ ] **步骤 3：运行全量验证**

```bash
cd frontend
npm test -- --run
npm run build
```

预期：测试和构建通过。

- [ ] **步骤 4：截图验收清单**

保存或附上以下截图：

- 首页：1440px、390px。
- 板块详情：1440px、390px。
- 帖子详情：1440px、390px。
- 发帖页：1440px、390px。
- 搜索页：390px。
- 通知页：390px。
- 管理后台：1440px、390px。

- [ ] **步骤 5：更新文档状态**

在 `frontend-redesign-review-notes.md` 标记 Gate 4 已生成，并在本计划中记录最终验证命令结果。

- [ ] **步骤 6：Commit**

```bash
git add frontend/src/style.css docs/design/frontend-redesign-review-notes.md docs/design/frontend-redesign-implementation-plan.md
git commit -m "docs: finalize frontend redesign implementation plan"
```

## 3. 风险控制

| 风险 | 控制方式 |
|---|---|
| 全局 token 改动影响所有页面 | PR 1 只做桥接，不重排布局 |
| DefaultLayout 影响所有路由 | 单独 PR，加入布局测试和三断点截图 |
| 首页热帖优先和样稿不完全一致 | 按人工选择保留板块主栏 + 热帖侧栏 |
| 发帖编辑器涉及第三方 `md-editor-v3` | 不替换编辑器，只改外围布局和 token |
| 管理后台文件多 | 放入独立 PR，保留表格和 store 调用 |
| CSS 旧变量迁移过大 | 允许桥接层跨 PR 存在，PR 7 再清理 |

## 4. 自检结果

规格覆盖：

- Gate 2 的设计原则、信息架构、页面级方案、组件策略、token 策略、分批实施均已映射到 PR 1-7。
- Gate 3 的有条件修改项已纳入 PR 3-7。
- 发帖编辑器不补样稿，已在 PR 5 从 brief 直接实施。
- 管理后台纳入第一轮，已在 PR 6 实施。

占位符扫描：

- 本计划没有使用 `TODO`。
- 本计划没有使用“待定”。
- 本计划没有把未确认业务功能放入实施范围。

类型一致性：

- Base 组件命名在文件结构、任务和使用位置中一致。
- 路由名沿用现有 `home`、`search`、`post-create`、`post-detail`、`boards`、`board`、`notifications`、`leaderboard`、`admin-*`。
- API payload 保持现有字段。
