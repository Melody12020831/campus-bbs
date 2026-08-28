# 代码规范

## 通用原则

1. **可读性 > 简洁性**: 宁可多几行让别人看懂，也不写一行炫技
2. **一致性 > 个人偏好**: 规范冲突时以本文档为准
3. **小函数 > 大函数**: 一个函数太大就该拆
4. **有意义的命名**: `getUserById` 不是 `getData`

## 技术栈

| 端 | 框架 | 语言 | 测试 | 规范 |
|:--|:-----|:-----|:-----|:-----|
| 后端 | Django 5.1 + DRF | Python 3.12 | pytest + pytest-django | ruff |
| 前端 | Vue 3 + Vite + Pinia | JavaScript (ES2021) | Vitest + Vue Test Utils | ESLint |

---

## 后端规范

### 目录结构

```
backend/
├── {app_name}/                     # Django app
│   ├── migrations/                 # 数据库迁移
│   ├── templates/                  # 模板（如有）
│   ├── __init__.py
│   ├── admin.py                    # Django admin 注册
│   ├── apps.py                     # App 配置
│   ├── models.py                   # 数据模型
│   ├── serializers.py              # DRF 序列化器
│   ├── urls.py                     # URL 路由
│   ├── views.py                    # 视图
│   ├── permissions.py              # 权限类
│   ├── signals.py                  # 信号处理器
│   ├── utils.py                    # 工具函数
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py             # 共享 fixture
│       ├── test_models.py
│       ├── test_views.py
│       └── test_serializers.py
├── campus_bbs/                     # 项目配置
│   ├── settings.py                 # Django 配置
│   ├── urls.py                     # 根路由
│   ├── utils.py                    # 全局工具（format_response 等）
│   └── throttling.py               # 自定义限流类
├── tests/                          # 跨 app 测试
│   ├── conftest.py
│   ├── test_e2e.py                 # 端到端集成测试
│   ├── test_performance.py         # 性能基准测试
│   └── locustfile.py               # Locust 负载脚本
├── requirements.txt
├── pytest.ini
└── pyproject.toml                  # ruff 配置
```

### 命名

| 项 | 格式 | 示例 |
|:---|:-----|:-----|
| 模块/包 | 小写下划线 | `interactions`, `utils` |
| 类 | 大驼峰 | `UserSerializer`, `PostViewSet` |
| 函数/方法 | 小写下划线 | `get_queryset`, `format_response` |
| 变量 | 小写下划线 | `post_id`, `target_status` |
| 常量 | 全大写下划线 | `STATUS_PENDING`, `TYPE_SYSTEM` |
| URL 路由 | 小写连字符 | `/api/posts/{id}/`, `/api/admin/users/` |
| 数据库表 | 复数小写下划线 | `ban_records`, `reports` |

### 分层职责

| 层 | 职责 | 不应做的事 |
|:---|:-----|:-----------|
| `models.py` | 数据模型定义、字段、约束、`__str__` | 不含业务逻辑 |
| `serializers.py` | 请求校验、响应格式化 | 不含数据库查询 |
| `views.py` | 请求处理、调用序列化器和模型 | 不含复杂业务逻辑 |
| `permissions.py` | 权限判定 | 不含数据操作 |
| `signals.py` | 信号处理（积分、通知） | 不含 API 逻辑 |
| `utils.py` | 纯工具函数 | 不含副作用 |

### 统一响应格式

所有 API 使用 `format_response()` 返回统一结构:

```python
from campus_bbs.utils import format_response

# 成功
return format_response(data={"id": 1}, message="创建成功", status=201)

# 失败
return format_response(code=1001, message="参数错误", data=errors, status=400)
```

响应格式:

```json
{
  "code": 0,
  "message": "ok",
  "data": { ... }
}
```

### 错误码

| 范围 | 含义 |
|:----|:-----|
| `0` | 成功 |
| `1xxx` | 参数/业务错误（如 `1001` 参数错误、`1002` 重复操作） |
| `2xxx` | 认证/授权错误（如 `2001` 账号或密码错误、`2002` 旧密码错误） |
| `3xxx` | 资源不存在（如 `3001` 用户不存在） |

### 权限类

| 类 | 允许的角色 | 用途 |
|:---|:----------|:-----|
| `IsAuthorOrReadOnly` | 安全方法公开，写操作仅作者 | 帖子/评论 CRUD |
| `IsAdminOrModerator` | admin + moderator | 管理后台列表页 |
| `IsAdmin` | admin 仅 | 敏感操作（改角色、审计日志、统计） |
| `IsAuthenticated` | 任何登录用户 | 互动接口（点赞、收藏、关注） |

### 视图编写约定

- 简单的 CRUD 用 `generics.ListAPIView` / `generics.CreateAPIView` 等
- 自定义逻辑用 `views.APIView`，手动调用 serializer
- 数据范围隔离: 版主只能看到自己管辖板块的数据，在 `get_queryset()` 中按 `request.user.role` 过滤
- 使用 `select_related()` 和 `prefetch_related()` 减少 N+1 查询

### 模型编写约定

- 使用 `class Meta` 定义 `db_table`、`ordering`、`verbose_name`、`indexes`
- 外键字段显式指定 `related_name`
- 使用 `auto_now_add=True` 和 `auto_now=True` 管理时间戳
- 使用 `CheckConstraint` 保证数据完整性（如举报必须关联帖子或评论）

### 测试约定

- 测试类命名: `Test{Model}{Action}`（如 `TestReport`, `TestPostListView`）
- 使用 `pytest-django` 的 `api_client` / `authenticated_client` fixture
- 测试函数名: `test_{场景}_{预期}`（如 `test_report_post`, `test_duplicate_pending_report`）
- E2E 测试使用 `LiveServerTestCase`
- 性能测试使用 `django.test.Client` + `concurrent.futures.ThreadPoolExecutor`

---

## 前端规范

### 目录结构

```
frontend/src/
├── api/                      # API 调用封装
│   ├── client.js             # axios 实例 + 拦截器
│   ├── post.js
│   └── interaction.js
├── components/               # 通用组件
│   ├── board/                # 板块相关组件
│   ├── comment/              # 评论相关组件
│   ├── common/               # 通用组件（Toast, Dialog）
│   ├── notification/         # 通知组件
│   ├── post/                 # 帖子相关组件
│   ├── pulse/                # 校园脉搏组件
│   ├── report/               # 举报组件
│   └── tour/                 # 引导组件
├── layouts/                  # 布局组件
│   ├── DefaultLayout.vue     # 用户主布局
│   └── AdminLayout.vue       # 管理后台布局
├── router/                   # 路由配置
│   ├── index.js              # 根路由 + 守卫
│   └── admin.js              # 管理后台路由
├── stores/                   # Pinia 状态管理
│   ├── admin.js
│   ├── app.js
│   ├── interaction.js
│   ├── post.js
│   ├── theme.js
│   └── user.js
├── utils/                    # 工具函数
│   └── format.js
├── views/                    # 页面组件
│   ├── admin/                # 管理后台页面
│   ├── auth/                 # 登录/注册
│   ├── board/                # 板块页
│   ├── guide/                # 使用文档
│   ├── leaderboard/          # 积分榜
│   ├── notification/         # 通知页
│   ├── post/                 # 帖子详情/创建
│   ├── profile/              # 个人中心
│   ├── search/               # 搜索页
│   └── user/                 # 用户主页
└── assets/                   # 样式/资源
```

### 命名

| 项 | 格式 | 示例 |
|:---|:-----|:-----|
| Vue 组件 | 大驼峰 | `PostCard.vue`, `CommentList.vue` |
| 非组件文件 | 小驼峰 | `format.js`, `client.js` |
| 变量 | 小驼峰 | `searchQuery`, `postId` |
| 函数 | 小驼峰 | `fetchPosts`, `togglePin` |
| 常量 | 全大写下划线 | `ACCESS_TOKEN_KEY` |
| Pinia store | 小驼峰 | `useUserStore`, `useAppStore` |
| 路由 name | 小写连字符 | `post-detail`, `admin-posts` |
| CSS 类名 | 小写连字符 | `post-title`, `action-link` |

### Vue 组件规范

- 全部使用 `<script setup>` 组合式 API
- 模板部分在前，`<script setup>` 在中，`<style scoped>` 在后
- `defineProps` 和 `defineEmits` 放在 `<script setup>` 顶部
- `emits` 必须显式声明（不推荐 `emits: ['click']` 简写）
- 组件内部状态用 `ref()` / `reactive()`，跨组件状态用 Pinia store
- 计算属性用 `computed()`，避免在模板中写复杂表达式
- 异步操作放在 `async function` 中，用 `try/catch/finally` 处理
- `onMounted` 用于初始化数据获取

### Store 规范

- 使用 `defineStore('{name}', { ... })` 定义
- 同步数据用 `state`，派生数据用 `getters`，修改逻辑用 `actions`
- API 调用放在 `actions` 中，返回数据和 loading 状态
- store 不直接引用其他 component，只引用其他 store

### API 调用规范

- 使用 `frontend/src/api/client.js` 的默认导出 axios 实例
- baseURL 为 `/api`，开发环境通过 Vite proxy 代理到 `localhost:8000`
- 请求拦截器自动附加 `Authorization: Bearer {token}`
- 响应拦截器自动解包 `{ code, data, message }` 格式
  - `code === 0` → 返回 `data`
  - `code !== 0` → throw Error(message)
- 401 自动尝试 refresh token，失败则清除登录态并跳转登录页

### 路由规范

- 路由统一在 `router/index.js` 定义，`router/admin.js` 存放管理后台路由
- `guestOnly` 元数据: 仅未登录可访问（登录/注册页）
- `requiresAuth` 元数据: 需登录
- `requiresAdmin` 元数据: 需管理员或版主角色
- 路由守卫在 `beforeEach` 中统一处理认证和权限

### 样式规范

- 使用 `scoped` 样式，避免污染全局
- 使用 CSS 变量（在 `assets/` 中定义的设计令牌）保持一致性
- 变量命名: `--color-{用途}`、`--space-{大小}`、`--text-{大小}`、`--radius-{大小}`
- 响应式布局优先使用 CSS Grid 和 Flexbox
- 移动端适配断点: `640px`、`820px`、`1024px`

### 测试约定

- 测试文件与源文件同目录，后缀 `.spec.js`
- 文件头加 `// @vitest-environment jsdom`
- 使用 `mount()`（非 `shallowMount`）测试组件渲染
- 测试命名: `describe('{ComponentName}', () => { it('{场景}', ...) })`

---

## 注释规范

### 通用

- 关键业务逻辑注释**为什么**，而不是**做了什么**
- 公共接口(后端 API view、前端导出组件、store action)必须有文档注释
- 注释用中文，便于团队理解

### Python（后端）

```python
def format_response(data=None, code=0, message="ok", status=200):
    """统一 API 响应格式"""
    return Response({"code": code, "data": data, "message": message}, status=status)


class AdminPostDeleteView(views.APIView):
    """强制删除帖子（管理员/版主）"""

    permission_classes = [IsAdminOrModerator]

    def delete(self, request, post_id):
        """删除指定帖子并通知作者"""
        ...
```

### JavaScript / Vue（前端）

```javascript
/** 切换帖子置顶状态 */
async function togglePin(p) {
  ...
}
```

### 覆盖率门禁

| 端 | 工具 | 目标 |
|:---|:-----|:----:|
| Python docstring | interrogate | ≥65% |
| JS/Vue 注释行 | 自定义脚本 | ≥3% |

---

## Git 工作流

- 分支命名: `feature/{描述}`、`fix/{描述}`、`docs/{描述}`
- commit 信息: 中文，简要描述改动
- 禁止 `console.log` / `print` 调试语句进入 main 分支
- 禁止提交敏感信息（密码、token、API key）
- 禁止提交编译产物（`dist/`、`node_modules/`）
- 禁止大段注释掉的代码（用 git 历史即可）
- AI 生成代码需 review 后合并
