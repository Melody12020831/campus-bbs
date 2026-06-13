# Campus BBS 前端重构 - Gate 3 样稿评审记录

> 状态：草稿，待人工审核  
> 日期：2026-05-30  
> 输入：`docs/design/frontend-redesign-brief.md` 与 `docs/design/frontend-redesign-samples/*.html`  
> 范围：只评审 standalone HTML + CSS demo，不把样稿代码直接作为生产实现

## 1. 评审对象

| 样稿 | 路径 | 结论 |
|---|---|---|
| 桌面首页 | `docs/design/frontend-redesign-samples/desktop-home.html` | 有条件采纳 |
| 移动首页 | `docs/design/frontend-redesign-samples/mobile-home.html` | 有条件采纳 |
| 桌面帖子详情 | `docs/design/frontend-redesign-samples/desktop-post-detail.html` | 局部采纳 |
| 移动帖子详情 | `docs/design/frontend-redesign-samples/mobile-post-detail.html` | 局部采纳 |

## 2. 总体判断

样稿整体符合 Gate 2 冻结的方向：暖白背景、muted sage 主色、克制圆角、低阴影、顶部导航、移动端顶部折叠菜单、帖子正文阅读优化。它可以作为视觉参考进入 Gate 4 实施拆解。

但样稿不能直接转成 Vue 代码。进入实现前必须先过滤掉未确认业务功能、硬编码视觉值和样稿专用布局约束，并补齐 loading、empty、error、logged out、permission denied 等真实页面状态。

## 3. 采纳项

### 3.1 全局视觉语言

- 采纳暖白页面背景 `#FAF9F6`、白色 surface、muted sage 主色 `#2E7D60` 的整体方向。
- 采纳 6-8px 圆角、低对比边框、轻阴影的组件质感。
- 采纳去掉大面积渐变 hero、弱化装饰、让内容成为首屏主体的方向。
- 采纳明确的 focus-visible 样式，后续实现中应保留键盘可访问性。

### 3.2 首页

- 采纳桌面端顶部导航 + 搜索 + 通知 + 用户菜单的结构。
- 采纳独立导航链接行或紧凑导航区，但最终实现应与 `DefaultLayout.vue` 的现有结构合并，避免两套 topbar。
- 采纳简短欢迎横幅 + 发布新帖按钮。
- 采纳热帖 tab、排名列表、板块卡片的视觉样式。
- 移动首页采纳顶部 bar、通知入口、用户入口、汉堡菜单抽屉和横向板块 chip。

### 3.3 帖子详情

- 采纳正文最大宽度约 720px、正文衬线字体、1.75 行高、代码块深色背景的阅读方案。
- 采纳帖子标签、作者信息、浏览数、操作栏、评论输入区和评论列表的层级关系。
- 采纳移动端帖子详情的单栏结构、44px 触控目标、正文与评论分段。
- 采纳评论嵌套用左侧边线表达父子关系。

## 4. 需要修改项

### 4.1 首页热帖优先级仍不够高

人工选择已确认“首页主目标：热帖浏览优先”。桌面首页样稿仍然是左侧板块网格、右侧热帖侧栏，视觉重心更接近“板块发现”。进入实现前建议调整为：

- 桌面端首屏主栏放热帖列表，板块入口降级为横向快捷入口或次级网格。
- 热帖区域标题、tab、列表密度作为首页主组件处理。
- 板块列表保留，但不应抢占首屏最大区域。

### 4.2 移动端 meta viewport 不应禁用缩放

移动样稿使用 `maximum-scale=1.0, user-scalable=no`，不符合可访问性要求。生产实现中必须允许用户缩放，使用标准：

`width=device-width, initial-scale=1.0`

### 4.3 移动端硬编码容器尺寸不可采纳

移动样稿使用 `max-width: 390px`、`min-height: 844px` 模拟设备。生产实现不能把页面锁定到某个设备宽度，应使用响应式断点和真实 viewport。

### 4.4 导航项必须回到现有业务范围

桌面帖子详情样稿出现了“热榜”“关注”等未在本轮确认的导航项。生产实现不得新增这些入口。导航应保持现有核心路径：

- 首页
- 版面列表
- 新帖
- 搜索
- 通知
- 积分榜
- 管理后台入口（仅管理员可见）

### 4.5 相关帖子侧栏暂不采纳

桌面帖子详情样稿包含 related sidebar。当前未确认后端是否有“相关帖子”数据能力，且本轮约束是不新增业务功能。该侧栏暂不进入实现。

### 4.6 样稿色值需要映射到 design tokens

样稿中大量直接使用 `#2E7D60`、`#FAF9F6`、`#E5E2DD`，并有 board icon 的一次性内联颜色。实现时必须映射到 `frontend/src/assets/design-tokens.css`：

- `--color-bg`
- `--color-surface`
- `--color-accent`
- `--color-accent-hover`
- `--color-border`
- `--color-text-primary`
- `--color-text-secondary`
- `--color-text-muted`
- `--color-warm`
- `--color-danger`

板块图标色不应散落为任意 inline style；可以采用固定 token 序列或仅使用主色浅底。

### 4.7 发帖编辑器样稿缺失

Gate 2 已确认本轮覆盖发帖编辑器，但当前 HTML demo 只覆盖首页和帖子详情。进入 Gate 4 前需要决定：

- 追加一个 `desktop-post-create.html` 与一个 `mobile-post-create.html` 样稿；或
- 不再补样稿，直接以 `frontend-redesign-brief.md` 中 PostCreateView 方案进入实施计划。

### 4.8 管理后台未出样稿

Gate 2 已确认管理后台纳入同一系统。当前样稿没有覆盖后台列表、表格、批量操作。建议 Gate 4 中把管理后台作为独立后续 PR，不阻塞前台首页和帖子详情实现。

### 4.9 页面状态缺失

样稿未展示真实页面必须覆盖的状态：

- loading
- empty
- error + retry
- logged out
- permission denied
- submitting / disabled

Gate 4 实施计划必须把这些状态纳入验收标准。

## 5. 暂不采纳项

- 不采纳样稿中的 footer。当前 SPA 不需要新增页脚，且它不是高频路径。
- 不采纳“关注”“热榜”等未经确认的导航入口。
- 不采纳 related sidebar，除非后续人工确认已有数据来源且不需要 API 变更。
- 不采纳直接复制 HTML demo 的类名和 CSS，样稿只作为视觉参考。
- 不采纳禁用移动端缩放。
- 不采纳固定 390px 移动容器。

## 6. Gate 3 结论

建议状态：**有条件通过 Gate 3**。

可进入 Gate 4 实施拆解，但必须带着以下约束：

1. 首页实现时把热帖浏览提升为主内容，而不是侧栏补充。
2. 移动端采用顶部折叠菜单，但不锁定设备宽度、不禁用缩放。
3. 不新增未确认业务入口，不修改后端 API 契约。
4. 所有视觉值落到 design tokens，不直接搬运样稿硬编码色值。
5. 发帖编辑器和管理后台样稿缺口需要人工确认处理方式。
6. 实施计划必须覆盖页面状态、截图验证和构建/测试。

## 7. 需要人工确认的问题

1. 是否接受“有条件通过 Gate 3”，直接进入 Gate 4 实施拆解？ 有条件
2. 首页热帖优先的最终布局是“热帖主栏 + 板块侧栏/快捷入口”，还是保留当前样稿“板块主栏 + 热帖侧栏”？ 保留当前样稿“板块主栏 + 热帖侧栏”
3. 是否需要补发帖编辑器 HTML demo？ 不用
4. 管理后台是否在第一轮实现中覆盖，还是进入后续 PR？ 第一轮实现中覆盖
5. 板块图标是否允许使用多色 token 序列，还是统一使用 muted sage 浅底样式？使用多色 token 序列
