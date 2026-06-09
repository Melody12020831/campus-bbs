# Campus BBS 测试指南

## 测试概览

项目采用前后端分离的测试策略，共 **42 个测试文件**：

| 端 | 框架 | 文件数 | 覆盖模块 |
|---|---|---|---|
| 后端 | pytest + pytest-django + DRF APIClient | 21 | accounts, posts, interactions, discovery, moderation, reputation |
| 前端 | Vitest + Vue Test Utils + jsdom | 21 | api, stores, components, views, layouts, assets, scripts |

---

## 后端测试

### 环境要求

```bash
cd backend
python -m venv venv
source venv/bin/activate    # Linux/macOS
# venv\Scripts\activate     # Windows
pip install -r requirements.txt
python manage.py migrate
```

### 运行所有后端测试

```bash
cd backend
python -m pytest
```

### 按模块运行

```bash
# 用户与权限 (M1)
python -m pytest accounts/

# 帖子核心 (M2)
python -m pytest posts/

# 互动与匿名 (M3)
python -m pytest interactions/

# 发现与搜索 (M4)
python -m pytest discovery/

# 管理后台 (M5)
python -m pytest moderation/

# 积分系统 (M6)
python -m pytest reputation/
```

### 按文件运行

```bash
# 单个测试文件
python -m pytest accounts/tests/test_views.py

# 带 -v 详细输出
python -m pytest posts/tests.py -v

# 指定测试类
python -m pytest accounts/tests/test_views.py::TestRegister

# 指定测试函数
python -m pytest accounts/tests/test_views.py::TestRegister::test_register_success
```

### 生成覆盖率报告

```bash
# 终端输出缺失行
python -m pytest --cov=accounts --cov=posts --cov=interactions --cov=discovery --cov=moderation --cov=reputation --cov-report=term-missing

# HTML 报告 (生成在 backend/htmlcov/)
python -m pytest --cov=accounts --cov=posts --cov=interactions --cov=discovery --cov=moderation --cov=reputation --cov-report=html
```

### 运行压力/稳定性测试

```bash
# discovery 模块包含并发读写、分页边界、缓存验证等压力测试
python -m pytest discovery/tests/test_stress.py -v
```

> **启用并发性能测试**: `discovery/tests/test_stress.py` 中包含 4 个并发读写测试
> (`TestConcurrentReadOperations`)，默认关闭。如需启用：
> 1. 安装并启动 PostgreSQL，创建数据库 `campus_bbs`
> 2. 编辑 `backend/.env`（gitignored，不会提交）：
>    ```ini
>    DB_ENGINE=django.db.backends.postgresql
>    DB_NAME=campus_bbs
>    DB_USER=postgres
>    DB_PASSWORD=yourpassword
>    DB_HOST=127.0.0.1
>    DB_PORT=5432
>    PERFORMANCE_TEST=1
>    ```
> 3. 运行测试：
>    ```bash
>    PERFORMANCE_TEST=1 python -m pytest discovery/tests/test_stress.py -v
>    ```

### 后端测试文件清单

| 文件 | 模块 | 覆盖内容 |
|---|---|---|
| `accounts/tests/test_models.py` | M1 | User 模型、学号唯一性、默认角色、BanRecord |
| `accounts/tests/test_serializers.py` | M1 | 注册/封禁序列化器校验 |
| `accounts/tests/test_views.py` | M1 | 注册、登录、JWT 刷新、资料 CRUD、封禁解封、头像上传、权限边界 |
| `posts/tests.py` | M2 | 板块 CRUD、帖子创建/编辑/删除、草稿、匿名、评论、引用回复 |
| `interactions/tests.py` | M3 | 点赞、收藏、关注、举报、通知 signals、匿名 ID |
| `discovery/tests/test_hot.py` | M4 | 热度公式、热帖排序、缓存 |
| `discovery/tests/test_search.py` | M4 | 全文搜索、关键词匹配、SQLite fallback |
| `discovery/tests/test_utils.py` | M4 | 工具函数、过滤器、序列化、分页 |
| `discovery/tests/test_views.py` | M4 | 热帖/搜索 API、缓存行为 |
| `discovery/tests/test_stress.py` | M4 | 并发读、连续写、分页边界、缓存、旧帖限制、草稿可见性 |
| `moderation/tests/test_user_management.py` | M5 | 用户列表、搜索、角色变更、封禁历史 |
| `moderation/tests/test_content_management.py` | M5 | 帖子/评论管理、置顶、加精 |
| `moderation/tests/test_board_management.py` | M5 | 板块增删改、版主任命 |
| `moderation/tests/test_report_queue.py` | M5 | 举报处理、状态流转 |
| `moderation/tests/test_statistics.py` | M5 | 数据统计概览、日统计、活跃用户 |
| `moderation/tests/test_audit_log.py` | M5 | 审计日志自动记录、查询 |
| `moderation/tests/test_permissions.py` | M5 | 管理员/版主权限判定 |
| `moderation/tests/test_mixins.py` | M5 | AuditLogMixin 行为 |
| `moderation/tests/test_models.py` | M5 | AuditLog 模型 |
| `moderation/tests/test_serializers.py` | M5 | 管理操作序列化器 |
| `reputation/tests.py` | M6 | 积分规则、发帖/评论/点赞积分 |

### 端到端测试 (E2E)

需要先启动后端服务：

```bash
cd backend
python manage.py migrate
python manage.py seed_boards
python manage.py runserver 0.0.0.0:8000

# 新终端
pip install requests
python scripts/e2e_test.py
```

脚本会自动注册用户、发帖、评论、点赞、搜索，并测试管理员后台功能。

### 积分场景测试

```bash
cd backend
python manage.py reputation_scenario
```

该命令在独立内存数据库中模拟完整的积分产生、查询和排行榜流程。

---

## 前端测试

### 环境要求

```bash
cd frontend
npm install
```

### 运行所有前端测试

```bash
cd frontend
npm test
# 或
npx vitest
```

### 运行特定文件

```bash
# API 测试
npx vitest src/api/post.spec.js

# 组件测试
npx vitest src/components/post/PostCard.spec.js

# Store 测试
npx vitest src/stores/interaction.spec.js

# 页面测试
npx vitest src/views/post/PostCreateView.spec.js
```

### 运行 UI 模式

```bash
npx vitest --ui
```

### 观察模式

```bash
npx vitest --watch
```

### 前端测试文件清单

| 文件 | 分类 | 覆盖内容 |
|---|---|---|
| `vite.config.spec.js` | 构建配置 | API/Media 代理转发到 Django |
| `src/assets/design-tokens.spec.js` | 设计令牌 | Bugatti 主题 CSS 变量一致性 |
| `src/api/post.spec.js` | API | 板块列表、帖子 CRUD、图片上传 |
| `src/api/interaction.spec.js` | API | 通知、点赞、关注、收藏 |
| `src/api/reputation.spec.js` | API | 等级、积分历史 |
| `src/components/board/BoardCard.spec.js` | 组件 | 板块信息渲染 |
| `src/components/post/PostCard.spec.js` | 组件 | 帖子卡片、匿名作者、跳转 |
| `src/components/post/ActionBar.spec.js` | 组件 | 点赞/收藏/举报按钮交互 |
| `src/components/comment/CommentInput.spec.js` | 组件 | 评论输入、回复模式 |
| `src/components/comment/CommentItem.spec.js` | 组件 | 评论渲染、匿名、嵌套 |
| `src/components/comment/CommentList.spec.js` | 组件 | 评论列表排序、错误重试 |
| `src/components/notification/NotificationDropdown.spec.js` | 组件 | 通知轮询、未读徽标 |
| `src/components/notification/NotificationItem.spec.js` | 组件 | 通知类型、标记已读 |
| `src/layouts/DefaultLayout.spec.js` | 布局 | 管理员入口、搜索路由 |
| `src/stores/interaction.spec.js` | Store | 通知分页/轮询、点赞/收藏/关注缓存 |
| `src/views/post/PostCreateView.spec.js` | 页面 | 发帖表单、草稿、编辑模式 |
| `src/views/post/PostDetailView.spec.js` | 页面 | 回复嵌套渲染 |
| `src/views/post/NewTopicsView.spec.js` | 页面 | 最新话题加载、排序切换 |
| `src/views/notification/NotificationView.spec.js` | 页面 | 通知筛选、已读管理 |
| `src/views/profile/UserView.spec.js` | 页面 | 用户资料、帖子列表、关注 |
| `scripts/redesign-demo/gemini.spec.js` | 脚本 | Gemini demo prompt 生成 |

---

## 测试分类速查

| 目的 | 命令 |
|---|---|
| 运行所有后端测试 | `cd backend && python -m pytest` |
| 运行所有前端测试 | `cd frontend && npm test` |
| 运行单个后端模块 | `cd backend && python -m pytest accounts/` |
| 运行单个前端文件 | `cd frontend && npx vitest src/api/post.spec.js` |
| 后端覆盖率报告 | `cd backend && python -m pytest --cov=accounts --cov-report=term-missing` |
| 前端 watch 模式 | `cd frontend && npx vitest --watch` |
| E2E 集成测试 | `cd backend && python manage.py runserver` 然后 `python scripts/e2e_test.py` |
| 积分场景测试 | `cd backend && python manage.py reputation_scenario` |

---

## 浏览器端 E2E 测试

前端测试全部运行在 jsdom 环境中，无法覆盖真实浏览器交互行为（点击、跳转、异步渲染、响应式布局等）。
建议补充 Playwright 或 Cypress 测试，覆盖用户注册→登录→发帖→评论的完整链路及管理员后台操作。

## 已知限制

- **覆盖率**: 项目中无 `coverage.xml` 文件，覆盖率仅通过 `--cov-report=term-missing` 实时查看
- **E2E 测试**: 依赖后端服务运行，非自动化 CI 测试
