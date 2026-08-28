# Campus BBS 测试指南

## 快速启动（手动测试）

### 前置条件

- Docker（运行 PostgreSQL）
- Python 3.12+（后端）
- Node.js 20+（前端）

### 1. 启动数据库

```bash
docker compose up -d postgres   # 仅启动 PostgreSQL（端口 5432），用于手动开发
```

### 2. 启动后端

```bash
cd backend
python -m venv venv                     # 创建虚拟环境（仅首次）
source venv/bin/activate                # Linux/macOS
# venv\Scripts\activate                 # Windows
pip install -r requirements.txt         # 安装依赖（仅首次）
python manage.py migrate                # 创建数据库表
python seed.py                          # 一键填充测试数据
python manage.py runserver              # 启动 Django（端口 8000）
```

### 3. 启动前端

```bash
cd frontend
npm install                             # 安装依赖（仅首次）
npm run dev                             # 启动 Vite 开发服务器（端口 5173）
```

### 4. 访问应用

打开浏览器访问 `http://localhost:5173`。

### 5. 登录账号

使用 **username** 登录，不是 student_id：

| username | password | role | 可访问的后台功能 |
|---|---|---|---|
| `admin` | `admin123` | 管理员 | 全部（数据总览、用户/帖子/评论/板块/举报管理、审计日志） |
| `moderator1` | `password123` | 版主 | 帖子/评论/板块/举报管理（仅自己管辖的板块） |
| `moderator2` | `password123` | 版主 | 同上 |
| `alice` | `password123` | 普通用户 | 无后台权限 |

所有用户的 student_id 见 `seed.py` 末尾的输出表格。

---

## 测试概览

项目采用前后端分离的测试策略，共 **46 个测试文件**：

| 端 | 框架 | 文件数 | 覆盖模块 |
|---|---|---|---|
| 后端 | pytest + pytest-django + DRF APIClient | 22 | accounts, posts, interactions, discovery, moderation, reputation, E2E |
| 前端 | Vitest + Vue Test Utils + jsdom | 22 | api, stores, components, views, layouts, assets, scripts, router |
| 代码规范 | ruff (Python) + ESLint (JS) | — | lint + format 门禁 |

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
python -m pytest posts/tests/test_post_api.py -v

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
| `posts/tests/test_board.py` | M2 | 板块模型、父子关系、CRUD 权限 |
| `posts/tests/test_post_api.py` | M2 | 发帖/草稿/匿名、列表筛选/分页/排序、编辑/删除权限 |
| `posts/tests/test_comment_api.py` | M2 | 评论创建/嵌套/引用、匿名评论、跨帖子约束 |
| `interactions/tests/test_like.py` | M3 | 点赞/取消点赞、多用户计数 |
| `interactions/tests/test_favorite.py` | M3 | 添加/删除/列表收藏、重复、草稿限制 |
| `interactions/tests/test_follow.py` | M3 | 关注/取消关注、不能关注自己、列表 |
| `interactions/tests/test_report.py` | M3 | 举报帖子/评论、原因校验、重复举报 |
| `interactions/tests/test_notification_signals.py` | M3 | 点赞/评论/回复/收藏/关注触发通知 |
| `interactions/tests/test_notification_api.py` | M3 | 通知列表、筛选、标记已读、全部已读 |
| `interactions/tests/test_anonymous.py` | M3 | 匿名 ID 一致性和格式 |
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
| `reputation/tests/test_signals.py` | M6 | 积分规则、发帖/评论/点赞积分 |
| `tests/test_e2e.py` | E2E | 注册登录、发帖评论、互动通知、积分排行榜、管理员全流程 |
| `tests/test_performance.py` | 性能 | 核心接口响应时间基准测试（terminal 报告） |
| `tests/locustfile.py` | 性能 | Locust 负载测试脚本 |

### 端到端集成测试 (E2E)

两种运行模式：

**1. Django test client 版（快速，无外部依赖）：**

```bash
cd backend
python -m pytest tests/test_e2e.py::BbsE2EClientTest -v
```

**2. requests 版（真实 HTTP 栈，需 `pip install requests`）：**

```bash
cd backend
python -m pytest tests/test_e2e.py::BbsE2ERequestsTest -v
```

所有测试均使用 `LiveServerTestCase` 自动启停服务，无需手动启动。

测试内容：注册登录、发帖评论、点赞收藏关注、搜索热榜、通知标记已读、积分流水排行榜、管理员用户管理/内容管理/板块管理/举报处理/审计日志/数据统计。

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
| `src/router/index.spec.js` | 路由 | beforeEach 守卫：requiresAuth、guestOnly、requiresAdmin |

---

## 性能基准测试

pytest 基准测试，并发请求核心接口并输出终端性能报告：

```bash
cd backend
python -m pytest tests/test_performance.py -v -s
```

输出示例：

```
  接口                                       | 请求 | avg  | med  | p90  | p95  | p99
  GET /api/posts/boards/ （公开）              |  20  | 27ms | 17ms | 55ms | 62ms | 62ms
  GET /api/discovery/hot/ （公开）             |  20  |  9ms |  0ms | 23ms | 25ms | 25ms
```

### Locust 负载测试

模拟多用户真实访问行为，每个虚拟用户自动创建独立账号并签发 JWT token，不经过 HTTP 登录接口（避免限流影响测试结果）。

**安装 Locust**

```bash
pip install locust
```

**启动 Django 服务**

```bash
cd backend
python manage.py migrate
python seed.py
python manage.py runserver
```

**启动压测**

新开一个终端：

```bash
cd backend
locust -f tests/locustfile.py --host=http://localhost:8000
```

**在 Web UI 中设置参数**

浏览器访问 `http://localhost:8089`，填写：

| 参数 | 建议值 | 说明 |
|---|---|---|
| Number of users | `50` | 模拟的并发用户总数 |
| Spawn rate | `10` | 每秒新建的用户数（平滑递增） |
| Host | `http://localhost:8000` | 目标服务器地址（通常已自动填好） |

点击 "Start swarming" 开始压测。Web UI 会实时显示 RPS、响应时间、失败率等指标。

**无头模式（生成 CSV 报告）**

```bash
cd backend
mkdir -p reports/performance
locust -f tests/locustfile.py --host=http://localhost:8000 \
  --csv=reports/performance/report --headless -u 50 -r 10 -t 60s
```

参数说明：
- `-u 50` — 并发用户数
- `-r 10` — 每秒启动数
- `-t 60s` — 测试持续时间
- `--csv` — CSV 报告输出路径（不含扩展名）

生成的文件：
- `report_stats.csv` — 接口级统计
- `report_stats_history.csv` — 时间采样历史
- `report_failures.csv` — 失败请求明细
- `report_exceptions.csv` — 异常记录

## 代码规范工具

### 后端 (ruff)

```bash
cd backend
ruff check .                 # 检查所有文件
ruff check . --fix           # 自动修复可修复项
ruff format .                # 自动格式化
```

### 前端 (ESLint)

```bash
cd frontend
npm run lint                 # 检查 src/ 下的 JS 文件
npx eslint src/ --fix        # 自动修复
```

## CI 流水线

项目包含 GitHub Actions CI 配置 `.github/workflows/ci.yml`，在以下情况自动触发：

- **push** 到 main 分支
- **pull_request**（任何分支）
- 手动触发（workflow_dispatch）

CI 包含 4 个独立 job：

| Job | 运行内容 |
|---|---|
| lint-backend | `ruff check .` |
| lint-frontend | `eslint src/` |
| test-backend | 全部 pytest（含 PostgreSQL 服务容器） |
| test-frontend | `npm test`（全部 Vitest） |

如需在本地模拟 CI 环境：

```bash
docker compose up -d postgres     # 启动 PostgreSQL（供 CI 测试）
cd backend
PERFORMANCE_TEST=1 python -m pytest --cov=...  # 带覆盖率运行
```

## Docker 开发/测试环境

`docker-compose.yml` 包含三个服务：`postgres`、`backend`（Django + Gunicorn）、`frontend`（Nginx）。

### 仅启动数据库（手动开发）

```bash
docker compose up -d postgres
```

然后在 `backend/.env`（已被 `.gitignore` 排除，不会提交到仓库）中写入数据库配置：

```ini
DB_ENGINE=django.db.backends.postgresql
DB_NAME=campus_bbs
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=127.0.0.1
DB_PORT=5432
```

### 一键启动全栈（Docker Compose）

```bash
docker compose up -d
```

访问 `http://localhost:80` 即可使用完整应用（前端 → Nginx, 后端 → Gunicorn）。

### 停止并清理

```bash
docker compose down
```

## 路由守卫测试

前端的导航守卫（`router.beforeEach`）覆盖三种权限检查，共 8 个测试：

```bash
cd frontend
npx vitest run src/router/index.spec.js -v
```

测试内容：
- 未登录访问需要认证的页面 → 重定向到 `/login`（含 redirect 参数）
- 已登录访问登录/注册页 → 重定向到 `/home`
- 非管理员访问后台 → 重定向到 `/home`
- 管理员访问后台 → 允许通过
- 首次访问时自动 bootstrap 用户状态

## 测试分类速查

| 目的 | 命令 |
|---|---|
| 运行所有后端测试 | `cd backend && python -m pytest` |
| 运行所有前端测试 | `cd frontend && npm test` |
| 运行单个后端模块 | `cd backend && python -m pytest accounts/` |
| 运行单个前端文件 | `cd frontend && npx vitest src/api/post.spec.js` |
| 后端覆盖率报告 | `cd backend && python -m pytest --cov=accounts --cov-report=term-missing` |
| 前端 watch 模式 | `cd frontend && npx vitest --watch` |
| E2E 集成测试 | `cd backend && python -m pytest tests/test_e2e.py -v` |
| 路由守卫测试 | `cd frontend && npx vitest run src/router/index.spec.js` |
| 代码规范检查(后端) | `cd backend && ruff check .` |
| 代码规范检查(前端) | `cd frontend && npm run lint` |
| 性能基准测试 | `cd backend && python -m pytest tests/test_performance.py -v -s` |
| Locust 负载测试 | `cd backend && python manage.py runserver` 后新终端运行 `locust -f tests/locustfile.py --host=http://localhost:8000` |
| Docker 启动数据库 | `docker compose up -d` |
| 积分场景测试 | `cd backend && python manage.py reputation_scenario` |

## 已知限制

- **浏览器 E2E**: 前端测试全部运行在 jsdom 中，无法覆盖真实浏览器交互（点击、跳转、异步渲染、响应式布局）
- **代码规范**: ruff/ESLint 已配置，但部分存量代码尚未修复所有 lint 警告（不影响功能）
- **Locust 负载测试**: 需要手动启动 Django 服务方可运行，非自动化 CI 测试；压测后可通过 `python manage.py flush` 清理测试数据
