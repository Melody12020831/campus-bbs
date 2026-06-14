# Campus BBS 原型系统设计说明书

| 文档名称 | Campus BBS 原型系统设计说明书 |
| --- | --- |
| 文档类型 | 原型系统设计文档 / 原型系统评分表支撑文档 |
| 项目名称 | Campus BBS 校园论坛系统 |
| 主要依据 | 当前项目代码、前端设计文档、后端设计文档、测试文件、原型系统打分表 |

## 目录

[TOC]

## 文档介绍

### 编写目的

本文档用于说明 Campus BBS 校园论坛系统原型的总体设计、功能设计、数据设计、接口设计、界面设计、安全可靠性设计以及代码实现支撑情况。文档面向课程评分、项目验收和后续维护场景，重点回答“系统做了什么、怎样组织、怎样保证安全可靠、代码与测试如何支撑”的问题。

文档的具体目标包括：

- 明确 Campus BBS 原型系统的设计范围、业务边界和用户角色。
- 说明前端、后端、数据库、管理后台与测试体系之间的结构关系。
- 说明每个核心业务模块的功能目标、输入输出、异常处理和代码落点。
- 对照原型系统打分表，说明系统功能、用户界面、系统安全性、系统可靠性、代码质量、程序注释、帮助和其他特性如何被项目实现支撑。
- 为后续答辩、验收、迭代开发和缺陷修复提供正式设计依据。

### 文档范围

本文档覆盖当前 Campus BBS 代码仓库中已经实现或具备明确设计支撑的内容。范围包括：

- 用户账户相关功能：注册、登录、JWT 登录态、个人资料、头像上传、修改密码、他人主页和用户帖子列表。
- 内容社区相关功能：板块浏览、帖子发布、帖子编辑、草稿保存、匿名发帖、帖子详情、图片上传。
- 评论互动相关功能：一级评论、楼中楼回复、引用回复、匿名评论、点赞、收藏、关注、举报、通知。
- 内容发现相关功能：搜索、热帖、最新话题、积分、排行榜。
- 管理后台相关功能：用户管理、内容管理、评论管理、板块管理、举报处理、统计面板、审计日志。
- 前端实现范围：Vue 3 页面、Vue Router 路由、Pinia 状态管理、Axios API 客户端、设计 token、组件化页面。
- 后端实现范围：Django REST Framework 模型、序列化器、视图、权限、signals、统一响应和后台治理接口。
- 数据库设计范围：用户、封禁、板块、帖子、评论、互动、通知、举报、审计、积分规则、积分流水和用户等级等主要数据对象。

### 术语与缩写解释

术语解释保留为汇总表，便于评审查阅英文缩写与项目内概念。

| 术语或缩写 | 解释 |
| --- | --- |
| BBS | Bulletin Board System，论坛系统 |
| Campus BBS | 本项目名称，校园论坛系统 |
| DRF | Django REST Framework，用于构建后端 REST API |
| JWT | JSON Web Token，本系统用于登录态认证 |
| Access Token | 短期访问令牌，用于访问受保护接口 |
| Refresh Token | 长期刷新令牌，用于换取新的 Access Token |
| Pinia | Vue 3 状态管理库 |
| ViewSet | DRF 中用于组织一组 REST 操作的视图类 |
| Serializer | DRF 中用于数据序列化、反序列化和参数校验的组件 |
| Signal | Django 信号机制，本系统用于自动通知和积分流水 |
| AuditLog | 审计日志，记录后台关键操作 |
| Draft | 草稿帖子，默认不在公开帖子列表中展示 |
| Moderator | 版主，可访问部分后台管理能力 |

## 项目介绍

### 项目说明

Campus BBS 是面向校园用户的论坛系统。普通用户通过学号注册登录后，可以在不同板块中发布帖子、浏览帖子、评论回复、匿名发言、点赞收藏、关注用户、接收通知、搜索内容、查看热帖和积分榜。管理员和版主则通过后台页面进行用户治理、内容治理、举报处理、板块维护、统计分析和审计追踪。

系统定位不是单纯的帖子展示页，而是一个包含用户身份、内容流转、互动反馈、社区治理和积分激励的完整校园社区原型。它既覆盖普通用户日常发帖交流，也覆盖管理员对内容秩序的维护。

项目当前具备以下基本特征：

- 使用前后端分离架构，前端负责界面交互和状态管理，后端负责认证、业务规则、数据持久化和接口权限。
- 普通用户侧功能形成闭环：登录后浏览内容、发布内容、评论互动、接收通知、查看个人主页和积分成长。
- 管理侧功能形成闭环：管理员或版主进入后台，查看统计、管理用户、管理帖子评论、处理举报、维护板块并写入审计日志。
- 前端以 Vue 3、Vite、Vue Router、Pinia、Axios 和 `md-editor-v3` 为主要技术栈。
- 后端以 Django、Django REST Framework、Simple JWT 和 `django-cors-headers` 为主要技术栈。
- 数据层在开发和测试中可使用 SQLite，性能和部署场景更适合 PostgreSQL。
- 自动化测试文件覆盖前后端核心模块，可支撑原型系统可靠性和系统测试说明。

### 项目背景

校园中存在较多碎片化讨论需求，例如课程答疑、社团活动、校园生活、二手交易、资源分享和公告讨论。传统即时通信群组的内容容易被刷屏，历史信息难以检索，管理人员也难以沉淀高质量内容。Campus BBS 以板块化论坛形式组织校园讨论，使内容能够被分类、搜索、评论、收藏和治理。

系统的建设背景可以概括为：

- 校园用户需要一个按主题组织的公共讨论空间，替代完全依赖群聊的即时信息流。
- 用户希望在必要时匿名表达，但系统仍需要在后台保持可追踪能力，避免匿名机制被滥用。
- 管理员和版主需要可视化后台来处理举报、封禁用户、维护板块和查看社区统计。
- 社区需要通过点赞、收藏、热榜、积分和排行榜等机制提升内容发现效率和用户参与度。
- 系统需要具备课程项目评分所要求的系统功能、用户界面、安全性、可靠性、代码质量和程序注释。

### 项目目标

Campus BBS 的设计目标包括：

- 建立完整的校园论坛业务闭环，覆盖账号、内容、评论、互动、通知、发现、积分和后台治理。
- 提供清晰、统一、响应式的前端界面，让用户能够快速完成浏览、发帖、评论和管理操作。
- 使用 JWT、角色权限、路由守卫、接口权限和审计日志保证系统安全边界。
- 使用统一响应格式、数据校验、异常处理、分页缓存和自动化测试提升系统可靠性。
- 通过前后端分层、模块化目录结构、规范命名和可读测试提升代码质量。
- 通过表单提示、错误反馈、空状态、操作确认和加载状态提升用户帮助体验。

### 项目用户

系统用户分为普通用户、版主和管理员：

- 普通用户是系统的主要使用者。普通用户可以注册登录、维护个人资料、发布帖子、保存草稿、发表评论、点赞收藏、关注用户、举报违规内容、接收通知并查看积分排行。
- 版主是社区治理角色。版主可以进入后台执行部分治理操作，例如查看用户和内容、处理举报、维护板块。版主只能查看自己管辖板块中的帖子和评论，只能管理自己管辖的板块。版主无权查看统计数据、审计日志、用户管理（封禁/改角色）、帖子置顶加精和删除操作。版主权限高于普通用户，但低于系统管理员。
- 管理员是最高管理角色。管理员可以执行用户封禁、角色变更、板块管理、帖子置顶加精、评论删除、举报处理、统计查看和审计日志查询等操作。管理员可以跨板块查看和管理所有内容。

## 系统总体设计

### 总体架构

Campus BBS 采用前后端分离架构。前端通过 Axios 客户端请求 REST API，后端通过 DRF 处理认证、权限、序列化、业务逻辑和数据库读写。用户操作经由前端页面触发 API 调用，后端完成数据校验和持久化后返回统一格式响应。系统同时使用 signals 处理通知和积分等跨模块副作用。

![Campus BBS 系统总体架构](assets/campus-bbs-system-architecture.svg)

总体架构包含以下层次：

- 表现层由 Vue 3 页面和组件构成，负责登录注册、首页、板块、发帖、帖子详情、通知中心、个人主页和后台页面的展示。
- 状态层由 Pinia store 构成，负责用户登录态、帖子列表、互动状态、通知轮询和全局 UI 状态。
- 接口层由前端 `frontend/src/api` 和后端 DRF API 共同构成，前端统一封装请求，后端统一校验请求与返回响应。
- 业务层由后端各 Django app 构成，包括 accounts、posts、interactions、discovery、reputation 和 moderation。
- 数据层通过 Django ORM 访问数据库，承载用户、帖子、评论、互动、通知、举报、审计和积分等数据。
- 支撑层包含 JWT、权限类、CORS、缓存、signals、测试文件和性能报告。

### 技术架构

系统技术架构按照职责划分：

- 前端技术栈：Vue 3 负责组件化开发，Vue Router 负责页面路由，Pinia 负责状态管理，Axios 负责接口请求，CSS design tokens 保证视觉一致性，`md-editor-v3` 提供 Markdown 编辑能力。
- 后端技术栈：Django 提供项目框架和 ORM，Django REST Framework 提供 REST API、ViewSet、Serializer 和 Permission，Simple JWT 提供双 token 登录态，Django signals 处理通知和积分联动。
- 数据与缓存：数据库通过 Django ORM 操作，开发环境可使用 SQLite，性能和部署场景可使用 PostgreSQL；热榜等高频读取使用 Django cache 进行短期缓存。
- 测试技术栈：后端使用 pytest、pytest-django 和 DRF APIClient；前端使用 Vitest、Vue Test Utils、jsdom 和 mock API。

### 模块划分

模块划分可概括为以下七个部分：

- 账户认证模块：对应后端 `backend/accounts`，前端包括 `views/auth`、`views/profile` 和 `stores/user.js`。负责注册、登录、资料维护、密码修改、用户详情和用户帖子。
- 内容社区模块：对应后端 `backend/posts`，前端包括 `views/board`、`views/post`、`components/post` 和 `components/comment`。负责板块、帖子、评论、草稿、匿名和图片上传。
- 互动通知模块：对应后端 `backend/interactions`，前端包括 `stores/interaction.js`、`components/notification`、`components/report` 和互动按钮。负责点赞、收藏、关注、通知和举报。
- 内容发现模块：对应后端 `backend/discovery`，前端包括首页、搜索页、最新话题页和帖子 store。负责热榜、搜索、排序、筛选和缓存。
- 积分成长模块：对应后端 `backend/reputation`，前端包括排行榜页、个人资料页和 reputation API。负责积分规则、积分流水、等级和排行榜。
- 后台治理模块：对应后端 `backend/moderation`，前端包括 `layouts/AdminLayout.vue`、`views/admin` 和 `stores/admin.js`。负责用户、内容、评论、板块、举报、统计和审计。
- 公共支撑模块：包括统一响应、API 客户端、全局 loading、toast、错误处理和测试体系。

### 普通用户业务流程

普通用户业务流程从登录开始，围绕内容浏览、内容发布和互动反馈展开。

![Campus BBS 普通用户主流程](assets/campus-bbs-user-flow.svg)

普通用户流程说明：

- 用户进入系统后可以先浏览首页、板块、热榜、最新话题和搜索结果。
- 用户登录后可以发布帖子或保存草稿。发帖时可选择板块、填写标题、编辑 Markdown 正文、上传图片、选择匿名或草稿状态。
- 用户进入帖子详情页后可以查看正文、评论列表、楼中楼回复和引用关系。
- 用户可以对帖子或评论点赞，对帖子收藏，对其他用户关注，对违规内容举报。
- 点赞、评论、回复、收藏和关注等行为通过 signals 触发通知，通知进入顶部下拉框和通知中心。
- 用户可以进入个人主页查看资料、帖子、草稿、收藏、积分和等级。

### 管理后台治理流程

后台治理流程由管理员或版主触发，重点在于内容治理和操作可追溯。

![Campus BBS 管理后台治理流程](assets/campus-bbs-admin-flow.svg)

后台治理流程说明：

- 管理员或版主登录后，前端导航显示管理后台入口。
- 后台首页展示统计概览，例如用户量、帖子量、评论量、举报量、活跃用户和近期趋势。
- 用户管理用于查询用户、查看详情、修改角色、封禁和解封。
- 内容管理用于查看帖子和评论，执行删除、置顶、取消置顶、加精和取消加精。
- 板块管理用于新增、编辑、删除板块，以及任命或移除版主。
- 举报管理用于查看待处理举报，选择驳回、标记已处理或同步删除被举报内容。
- 审计日志记录后台关键操作，便于追踪操作人、目标对象、时间和操作详情。

### 设计原则

系统设计遵循以下原则：

- 业务域清晰。后端按 accounts、posts、interactions、discovery、reputation、moderation 拆分 app，前端按 api、stores、components、views、layouts 分层。
- 接口职责明确。后端使用 serializer 做输入校验和输出组织，前端使用 API 文件统一封装请求，降低页面与具体接口路径耦合。
- 权限前后双控。前端通过路由守卫控制页面入口，后端通过 DRF permission 和角色字段进行真正的权限判断。
- 跨模块副作用集中管理。通知、积分和审计等副作用通过 signals 或 mixin 统一处理，避免分散在页面逻辑中。
- 用户体验状态完整。页面需要覆盖加载、空数据、错误、成功反馈和操作确认状态。
- 可测试性优先。核心业务都有对应的后端测试或前端 spec 文件，用例命名描述行为而不是仅描述实现细节。

## 系统功能

以下内容按业务模块展开，每个功能点都说明目标、输入输出、处理逻辑、异常情况和代码落点。

### 账户与认证模块

账户与认证模块负责用户身份建立、登录态维护和个人信息管理。后端主要位于 `backend/accounts`，前端主要位于 `frontend/src/views/auth`、`frontend/src/views/profile` 和 `frontend/src/stores/user.js`。

模块主要能力包括：

- 使用学号、用户名、邮箱、院系、入学年份和密码创建用户。
- 使用 JWT access token 与 refresh token 管理登录态。
- 支持查看和更新当前用户资料。
- 支持头像上传和密码修改。
- 支持查看他人主页及他人帖子列表。
- 支持管理员或后台接口进行封禁和解封。

#### 用户注册

用户注册用于建立系统账号。

- 输入内容包括 `student_id`、`username`、`email`、`department`、`enrollment_year`、`password` 和 `password_confirm`。
- 后端 `RegisterSerializer` 校验密码确认、必填字段、学号唯一性和入学年份合法性。
- 注册成功后通过 `User.objects.create_user` 创建用户，并默认赋予普通用户角色。
- 前端注册页负责收集表单、展示校验错误和提交注册请求。
- 异常场景包括密码不一致、必填项缺失、学号重复、入学年份非法和密码过短。
- 代码落点包括 `backend/accounts/serializers.py::RegisterSerializer`、`backend/accounts/views.py`、`frontend/src/views/auth/RegisterView.vue`。

#### 用户登录

用户登录用于获取 JWT 登录态。

- 输入内容包括学号或用户名以及密码。
- 后端 `CustomTokenObtainPairView` 支持使用学号映射到用户名后交给 Simple JWT 签发 token。
- 登录成功返回 access token、refresh token 和用户基本信息。
- 前端 `stores/user.js::login` 保存登录态，并将 access token 注入后续 API 请求头。
- 登录失败时返回明确错误，前端以 toast 或表单错误展示。
- 异常场景包括密码错误、用户不存在、用户名为空和 token 刷新失败。
- 代码落点包括 `backend/accounts/views.py::CustomTokenObtainPairView`、`frontend/src/views/auth/LoginView.vue`、`frontend/src/stores/user.js`。

#### 当前用户资料

当前用户资料功能用于维护个人信息和头像。

- 登录用户可以查看自己的昵称、邮箱、院系、入学年份、头像和角色。
- 更新资料时由 `UserSerializer` 控制可写字段，避免普通用户修改只读角色或敏感字段。
- 头像上传使用 `multipart/form-data`，后端通过 `ImageField` 写入 `MEDIA_ROOT`。
- 更新成功后前端刷新用户信息并显示成功反馈。
- 异常场景包括未登录访问、文件格式不合法、文件系统不可写和字段校验失败。
- 代码落点包括 `backend/accounts/views.py::ProfileView`、`frontend/src/views/profile/ProfileView.vue`。

#### 修改密码

修改密码功能用于提升账号安全性。

- 输入内容包括 `old_password`、`new_password` 和 `new_password_confirm`。
- 后端校验旧密码是否正确、新密码长度是否满足要求、新密码确认是否一致。
- 校验通过后调用 `set_password` 保存新密码，避免明文存储。
- 修改成功后前端提示用户重新使用新密码登录或继续当前会话。
- 异常场景包括旧密码错误、新密码过短、两次新密码不一致和未登录访问。
- 代码落点包括 `backend/accounts/views.py::ChangePasswordView`、`frontend/src/components/profile/ChangePasswordDialog.vue`。

#### 用户主页与用户帖子

用户主页用于展示用户公开资料和发布内容。

- 用户可以查看自己或他人的公开资料。
- 页面展示头像、昵称、角色、帖子数量、加精帖子标识和关注按钮。
- 查看自己主页时显示“我的主页”入口和个人相关操作。
- 查看他人主页时显示关注或已关注状态。
- 用户帖子接口按用户 ID 查询帖子列表。
- 异常场景包括目标用户不存在、未登录访问受保护接口和接口加载失败。
- 代码落点包括 `backend/accounts/views.py::UserDetailView`、`backend/accounts/views.py::UserPostsView`、`frontend/src/views/profile/UserView.vue`。

### 板块、帖子与评论模块

板块、帖子与评论模块是校园论坛的核心内容模块。后端主要位于 `backend/posts`，前端主要包括板块页面、发帖页、帖子详情页、帖子卡片和评论组件。

模块主要能力包括：

- 公开浏览板块列表和板块详情。
- 登录用户发布帖子、保存草稿和编辑自己的帖子。
- 帖子支持 Markdown 正文、图片上传、匿名发布、草稿状态和浏览量统计。
- 帖子列表支持分页、排序、板块筛选、作者筛选和草稿显式查询。
- 评论支持一级评论、回复、引用、匿名评论和删除。

#### 板块浏览

板块浏览用于组织校园讨论主题。

- 板块具有名称、slug、描述、父板块和帖子数量等信息。
- 公开用户可以查看板块列表和板块详情。
- 管理员或版主可通过后台创建、更新、删除板块和任命版主。
- 后端 `BoardViewSet` 负责公开板块接口，后台管理接口负责治理操作。
- 异常场景包括板块不存在、slug 重复、父板块循环和普通用户越权创建。
- 代码落点包括 `backend/posts/views.py::BoardViewSet`、`frontend/src/views/board/BoardsView.vue`、`frontend/src/views/board/BoardView.vue`、`frontend/src/components/board/BoardCard.vue`。

#### 帖子发布与编辑

帖子发布用于创建校园讨论内容。

- 输入内容包括 `board_id`、`title`、`body`、`is_anonymous` 和 `is_draft`。
- 登录用户才能创建帖子，作者由后端根据认证用户自动写入，前端不能伪造作者。
- 发帖页使用 Markdown 编辑器，支持实时编辑和图片插入。
- 草稿帖默认不进入公开列表，作者可在个人草稿入口查看。
- 作者可在允许时间内编辑帖子，过旧帖子禁止编辑但仍可删除。
- 异常场景包括未登录创建、板块不存在、标题或正文为空、无权限编辑他人帖子和旧帖编辑限制。
- 代码落点包括 `backend/posts/views.py::PostViewSet`、`frontend/src/views/post/PostCreateView.vue`。

#### 帖子列表与详情

帖子列表和详情承担内容浏览入口。

- 列表支持分页，默认每页展示固定数量帖子。
- 列表支持按板块筛选、作者筛选、回复数排序、热度排序和置顶优先。
- 公开列表排除草稿，作者可通过显式草稿筛选查看自己的草稿。
- 详情页展示标题、作者、板块、正文、评论、浏览量、点赞收藏状态和操作栏。
- 查看详情时后端增加浏览量。
- 匿名帖子在前台隐藏真实作者，但后台仍保留可追踪信息。
- 异常场景包括帖子不存在、无权查看他人草稿、无权编辑他人帖子和无权删除他人帖子。
- 代码落点包括 `backend/posts/views.py::PostViewSet`、`frontend/src/components/post/PostCard.vue`、`frontend/src/views/post/PostDetailView.vue`。

#### 评论、回复与引用

评论功能用于帖子下的进一步讨论。

- 登录用户可以在帖子详情页发表评论。
- 评论支持父评论，实现楼中楼回复。
- 评论支持引用其他评论，便于上下文追踪。
- 匿名评论隐藏评论者真实身份，同时后台仍可追踪。
- 评论模型拒绝自引用和跨帖子父评论或引用，保证评论树结构正确。
- 作者可删除自己的评论，管理员和版主可在后台删除违规评论。
- 异常场景包括未登录评论、评论空内容、父评论不属于同一帖子、引用不属于同一帖子、评论他人草稿和移动评论到其他帖子。
- 代码落点包括 `backend/posts/models.py::Comment`、`backend/posts/views.py::CommentViewSet`、`frontend/src/components/comment/CommentList.vue`、`frontend/src/components/comment/CommentItem.vue`、`frontend/src/components/comment/CommentInput.vue`。

#### 图片上传

图片上传用于丰富帖子正文。

- 发帖页上传图片时使用 `multipart/form-data`。
- 后端 `ImageUploadView` 接收图片并保存到 `MEDIA_ROOT/post_images/`。
- 上传成功后返回图片访问 URL，前端插入 Markdown 图片语法。
- 上传接口需要登录，避免匿名用户滥用文件存储。
- 异常场景包括未登录上传、文件格式不合法、文件过大和文件系统写入失败。
- 代码落点包括 `backend/posts/views.py::ImageUploadView`、`frontend/src/views/post/PostCreateView.vue` 和 Markdown 编辑器上传逻辑。

### 互动、通知与举报模块

互动、通知与举报模块负责用户之间的反馈关系和社区治理入口。后端主要位于 `backend/interactions`，前端主要位于 `frontend/src/stores/interaction.js`、`frontend/src/api/interaction.js`、`frontend/src/components/post/ActionBar.vue`、`frontend/src/components/notification` 和 `frontend/src/components/report/ReportDialog.vue`。

#### 点赞

点赞用于表达对帖子或评论的认可。

- 输入内容包括目标类型和目标 ID。
- 后端使用 `Like` 模型记录用户、目标 content type 和目标 object id。
- 同一用户对同一目标只能有一条点赞记录。
- 再次点击可取消点赞，接口返回 `liked` 状态和 `like_count`。
- 点赞他人帖子或评论会通过 signals 触发通知。
- 异常场景包括未登录、目标类型非法和目标不存在。
- 代码落点包括 `backend/interactions/models.py::Like`、`backend/interactions/views.py::LikeToggleView`、`frontend/src/stores/interaction.js::toggleLike`、`frontend/src/components/post/ActionBar.vue`。

#### 收藏

收藏用于保存帖子。

- 输入内容是帖子 ID。
- 后端 `Favorite` 模型通过 `(user, post)` 保证用户对同一帖子不会重复收藏。
- 收藏列表只返回当前用户自己的收藏。
- 草稿帖不可被他人收藏，避免未公开内容泄漏。
- 前端 store 缓存收藏状态，减少重复请求。
- 异常场景包括未登录、帖子不存在、重复收藏和收藏草稿。
- 代码落点包括 `backend/interactions/models.py::Favorite`、`backend/interactions/views.py::FavoriteViewSet`、`frontend/src/stores/interaction.js::toggleFavorite`。

#### 关注

关注用于建立用户关系。

- 输入内容是目标用户 ID。
- 后端 `Follow` 模型通过 `(follower, following)` 保证关注关系唯一。
- 用户不能关注自己。
- 关注成功后返回 `followed` 状态。
- 关注行为会触发通知，提醒被关注用户。
- 异常场景包括未登录、目标用户不存在和关注自己。
- 代码落点包括 `backend/interactions/models.py::Follow`、`backend/interactions/views.py::FollowToggleView`、`frontend/src/stores/interaction.js::toggleFollow`、`frontend/src/views/profile/UserView.vue`。

#### 通知

通知用于让用户感知互动事件。

- 通知类型包括点赞、评论、回复、收藏、关注和系统通知。
- 后端通过 Django signals 在互动行为发生后自动生成通知。
- 通知列表支持按类型和已读状态筛选。
- 用户可以标记单条通知已读，也可以一键全部已读。
- 前端顶部通知下拉框会轮询未读通知，通知中心提供完整列表和筛选能力。
- 用户只能查看自己的通知。
- 异常场景包括未登录访问、查看他人通知和重复标记已读。
- 代码落点包括 `backend/interactions/models.py::Notification`、`backend/interactions/views.py::NotificationViewSet`、`backend/interactions/signals.py`、`frontend/src/components/notification/NotificationDropdown.vue`、`frontend/src/views/notification/NotificationView.vue`。

#### 举报

举报用于让普通用户参与社区治理。

- 用户可举报帖子或评论，并填写举报原因。
- 一次举报只能指定帖子或评论中的一种目标。
- 同一用户对同一目标的待处理举报不可重复提交。
- 举报进入后台举报队列，由管理员或版主处理。
- 处理结果可为驳回、标记已处理或同步删除被举报内容。
- 异常场景包括未登录、未填写原因、未指定目标、同时指定帖子和评论、重复待处理举报。
- 代码落点包括 `backend/interactions/models.py::Report`、`backend/interactions/views.py::ReportViewSet`、`frontend/src/components/report/ReportDialog.vue`。

### 搜索与热榜模块

搜索与热榜模块负责内容发现。后端主要位于 `backend/discovery`，前端主要包括首页、搜索页和最新话题页。

模块功能说明：

- 热榜根据点赞数、评论数、浏览量和时间衰减计算热度分。
- 热榜支持按周、月、全部三个周期查询。
- 热榜结果使用缓存，减少重复计算。
- 搜索支持标题和正文匹配，并返回命中位置、snippet、rank 和帖子摘要。
- 搜索在 PostgreSQL 场景可使用更完整的搜索能力，在 SQLite 场景具备 fallback 行为。
- 搜索支持板块、作者和时间范围筛选。
- 最新话题页支持按最新或其他排序维度刷新列表。
- 异常场景包括空 query、空白 query、非法时间格式、非法 period 和依赖模型缺失。
- 代码落点包括 `backend/discovery/views.py`、`backend/discovery/utils.py`、`backend/discovery/serializers.py`、`frontend/src/views/HomeView.vue`、`frontend/src/views/SearchView.vue`、`frontend/src/views/post/NewTopicsView.vue`。

### 积分与排行榜模块

积分与排行榜模块用于构建用户成长与激励体系。后端主要位于 `backend/reputation`，前端包括排行榜页、个人资料页和 reputation API。

模块功能说明：

- `PointRule` 定义不同动作对应的积分变化。
- `PointTransaction` 记录积分流水，包括用户、动作、分值、关联对象和创建时间。
- 发帖、评论、被点赞等行为通过 signal 自动触发积分流水。
- `UserLevel` 根据累计积分计算用户等级。
- 排行榜支持周榜、月榜和总榜。
- 用户个人资料页展示积分、等级和成长信息。
- 异常场景包括规则未启用、重复触发、关联对象缺失和积分榜筛选参数非法。
- 代码落点包括 `backend/reputation/models.py`、`backend/reputation/signals.py`、`backend/reputation/views.py`、`frontend/src/views/LeaderboardView.vue`、`frontend/src/api/reputation.js`、`frontend/src/views/profile/ProfileView.vue`。

### 管理后台模块

管理后台模块用于系统治理，面向管理员和版主。后端主要位于 `backend/moderation`，前端主要位于 `frontend/src/layouts/AdminLayout.vue`、`frontend/src/views/admin` 和 `frontend/src/stores/admin.js`。

后台核心功能包括：

- 统计面板：展示用户数、帖子数、评论数、举报数、活跃用户、日统计和趋势数据。前端页面为 `DashboardView.vue`，后端接口包括 `/api/admin/stats/overview/` 和 `/api/admin/stats/daily/`。
- 用户管理：支持用户列表、按学号或昵称搜索、查看详情、修改角色、封禁、解封和查看封禁历史。前端页面为 `UserManageView.vue`，后端接口包括 `/api/admin/users/`、用户角色修改接口和用户封禁接口。
- 帖子管理：支持后台帖子列表、标题搜索、板块筛选、删除帖子、置顶、取消置顶、加精和取消加精。前端页面为 `PostManageView.vue`，后端接口包括 `/api/admin/posts/`、帖子置顶接口和帖子加精接口。
- 评论管理：支持后台评论列表、按帖子或作者筛选、删除违规评论。前端页面为 `CommentManageView.vue`，后端接口为 `/api/admin/comments/`。
- 板块管理：支持新增、编辑、删除板块，任命或移除版主。前端页面为 `BoardManageView.vue`，后端接口包括 `/api/admin/boards/` 和版主任命接口。
- 举报管理：支持查看举报队列、按状态筛选、处理举报、驳回举报和处理时删除被举报内容。前端页面为 `ReportManageView.vue`，后端接口包括 `/api/admin/reports/` 和举报处理接口。
- 审计日志：支持查看后台关键操作记录，按操作类型筛选。前端页面为 `AuditLogView.vue`，后端接口为 `/api/admin/audit-logs/`。

后台模块的特点是所有关键写操作都需要权限校验，并通过审计日志记录操作人、目标对象、操作类型和 detail 信息。

## 数据库设计

### 数据库环境说明

数据库设计以 Django ORM 模型为主。开发环境可使用 SQLite 方便快速启动，性能测试和生产部署更适合 PostgreSQL。数据库设计遵循以下原则：

- 数据表按业务域划分，模型归属清晰。
- 外键关系明确，用户、帖子、评论、互动、通知、举报、审计和积分之间保持可追踪关系。
- 重要唯一性通过数据库约束或 serializer 共同保证，例如学号唯一、点赞唯一、收藏唯一、关注唯一。
- 面向查询的字段应具备索引设计，例如用户 ID、帖子 ID、板块 ID、创建时间、已读状态、举报状态和后台列表筛选字段。

### 数据模型关系图

![Campus BBS 主要数据模型关系](assets/campus-bbs-data-model.svg)

### 主要数据表设计

主要数据表按实体说明核心字段、关系和设计意图。

#### 用户表 accounts_user

用户表是系统身份基础。

- 核心字段包括 `id`、`student_id`、`username`、`email`、`department`、`enrollment_year`、`role`、`avatar`、`bio`、`date_joined`。
- `student_id` 用于校园身份标识，要求唯一。
- `role` 区分普通用户、版主和管理员，是权限判断的重要依据。
- `avatar` 存储头像路径，配合 media 文件访问。
- 用户与帖子、评论、点赞、收藏、关注、通知、举报、封禁记录、审计日志和积分流水均存在关联。

#### 封禁记录表 ban_record

封禁记录表用于记录用户治理行为。

- 核心字段包括被封禁用户、操作人、原因、过期时间、是否生效和创建时间。
- 一个用户可以有多条封禁记录，便于保留历史。
- 操作人可为空，用于系统自动封禁或历史数据兼容。
- 管理员和版主通过后台接口创建或解除封禁。

#### 板块表 boards

板块表用于组织校园讨论主题。

- 核心字段包括 `name`、`slug`、`description`、`parent`、`moderator`、`created_at`。
- `slug` 用于前端路由和唯一板块标识。
- `parent` 支持板块层级，但需要避免父子循环。
- `moderator` 关联版主用户，支持板块治理分工。

#### 帖子表 posts

帖子是内容主体。

- 核心字段包括 `board`、`author`、`title`、`body`、`is_anonymous`、`is_draft`、`is_pinned`、`is_featured`、`view_count`、`reply_count`、`hot_score`、`created_at`、`updated_at`。
- `board` 关联板块，`author` 关联用户。
- `is_anonymous` 控制前台作者展示，后台仍可追踪真实作者。
- `is_draft` 控制公开可见性，草稿默认不进入公开列表。
- `is_pinned` 和 `is_featured` 支持后台治理和内容推荐。
- `view_count`、`reply_count`、`hot_score` 支撑列表排序、热榜和性能优化。

#### 评论表 comments

评论表用于记录帖子下的讨论。

- 核心字段包括 `post`、`author`、`body`、`parent`、`quote`、`is_anonymous`、`created_at`、`updated_at`。
- `parent` 支持楼中楼回复。
- `quote` 支持引用回复。
- `parent` 与 `quote` 必须属于同一帖子，避免评论树混乱。
- 评论删除和后台治理会影响帖子回复数、通知和审计记录。

#### 互动

互动相关表包括点赞、收藏、关注、通知和举报。

- 点赞表 `Like` 记录用户、目标类型和目标 ID，通过唯一约束避免重复点赞。
- 收藏表 `Favorite` 记录用户和帖子，通过唯一约束避免重复收藏。
- 关注表 `Follow` 记录关注者和被关注者，禁止关注自己。
- 通知表 `Notification` 记录接收者、通知类型、发送者、关联帖子或评论、已读状态和创建时间。
- 举报表 `Report` 记录举报人、被举报帖子或评论、原因、状态、处理人、处理说明和处理时间。

#### 审计与积分表

审计与积分是系统治理和激励的支撑数据。

- `AuditLog` 记录后台关键操作，包括操作人、动作、目标类型、目标 ID、detail 和创建时间。
- `PointRule` 定义不同动作的积分值，例如发帖、评论、被点赞和加精。
- `PointTransaction` 记录用户积分流水，便于追踪积分来源。
- `UserLevel` 或等级计算逻辑根据累计积分生成用户等级。

## 接口设计

### 接口设计原则

接口设计遵循以下原则：

- REST 风格。资源列表、详情、创建、更新、删除尽量使用标准 HTTP 方法。
- 统一认证。需要登录的接口通过 JWT access token 认证，前端统一注入 `Authorization` 请求头。
- 统一响应。后端公共工具应保证成功和失败响应结构可预测，前端统一处理 loading、toast 和错误信息。
- 参数校验前置。后端 serializer 负责必填、类型、枚举和业务规则校验。
- 权限后端兜底。即使前端隐藏入口，后端仍要判断用户角色和资源归属。
- 分页默认开启。帖子、评论、通知、用户列表、举报列表和审计日志等列表接口均应分页。

### 主要接口清单

接口清单汇总表，用于对照功能与后端 API。

| 业务域 | 主要接口 |
| --- | --- |
| 账户认证 | `/api/auth/register/`<br />`/api/auth/login/`<br />`/api/auth/token/refresh/`<br />`/api/auth/profile/`<br />`/api/auth/change-password/` |
| 用户主页 | `/api/auth/users/<id>/`<br />`/api/auth/users/<id>/posts/` |
| 板块 | `/api/posts/boards/`<br />`/api/posts/boards/<id>/` |
| 帖子 | `/api/posts/`<br />`/api/posts/<id>/`<br />`/api/posts/upload-image/` |
| 评论 | `/api/posts/comments/`<br />`/api/posts/<post_id>/comments/` |
| 互动 | `/api/interactions/like/`<br />`/api/interactions/favorites/`<br />`/api/interactions/follow/` |
| 通知 | `/api/interactions/notifications/`<br />通知已读接口<br />全部已读接口 |
| 举报 | `/api/interactions/reports/` |
| 发现 | `/api/discovery/hot/`<br />`/api/discovery/search/` |
| 积分 | `/api/reputation/level/`<br />`/api/reputation/history/`<br />`/api/reputation/leaderboard/` |
| 后台 | `/api/admin/users/`<br />`/api/admin/posts/`<br />`/api/admin/comments/`<br />`/api/admin/boards/`<br />`/api/admin/reports/`<br />`/api/admin/audit-logs/`<br />`/api/admin/stats/overview/` |

## 前端路由与页面设计

### 页面路由设计

前端路由围绕普通用户页面和后台页面展开。

- 登录注册页面包括登录页和注册页，负责建立用户身份。
- 前台内容页面包括首页、板块列表、板块详情、最新话题、搜索结果、帖子详情和发帖编辑。
- 用户相关页面包括个人资料页、他人主页、通知中心、积分榜和收藏或草稿入口。
- 后台页面挂载在管理布局下，包括统计面板、用户管理、帖子管理、评论管理、板块管理、举报管理和审计日志。
- 路由元信息用于标记是否需要登录、是否需要管理员或版主权限。

### 路由守卫

路由守卫用于前端入口层面的用户体验控制。

- 未登录用户访问需要登录的页面时，跳转到登录页。
- 已登录用户访问登录页或注册页时，可跳转回首页或个人中心。
- 普通用户访问后台路由时，前端阻止进入并显示权限不足。
- 管理员或版主登录后，前台导航显示“管理后台”入口。
- 前端路由守卫只用于体验控制，真正权限仍由后端接口判断。

### 前端状态管理

前端状态管理按职责拆分：

- 用户 store 维护登录态、用户资料、token、角色和登出逻辑。
- 帖子 store 维护帖子列表、详情、分页、排序和筛选。
- 互动 store 维护点赞、收藏、关注、通知列表、未读数、通知轮询、toast 和局部动画状态。
- 后台 store 维护后台列表数据、筛选条件、统计数据和操作状态。
- 全局 app store 维护 loading、错误提示、toast 和布局级状态。

## 用户界面

### 视觉设计原则

用户界面设计遵循以下原则：

- 统一视觉语言。通过设计 token 统一颜色、间距、字体、边框、阴影和状态色。
- 信息层级清晰。论坛内容以标题、板块、作者、时间、统计信息和操作按钮形成可扫描布局。
- 操作反馈明确。发帖、保存草稿、点赞、收藏、关注、举报、删除和封禁等操作均应有成功或失败反馈。
- 前后台风格一致。后台界面更偏数据管理，布局保持清晰、紧凑和可筛选。
- 状态完整。页面覆盖 loading、empty、error、success 和 disabled 状态。

### 关键页面状态设计

关键页面状态包括：

- 首页和板块页：展示帖子卡片、板块入口、热帖或最新内容，支持加载中、无帖子和加载失败状态。
- 发帖页：展示板块选择、标题输入、Markdown 编辑器、匿名开关、草稿保存和发布按钮，标题字数和必填校验清晰可见。
- 帖子详情页：展示正文、作者、板块、互动按钮、评论列表、评论输入框和举报入口。
- 通知中心：展示通知统计、类型筛选、已读状态筛选、批量已读和分页加载。
- 个人主页：展示头像、昵称、角色、统计信息、帖子列表、关注按钮和错误/空态。
- 后台页面：展示筛选区、列表区、操作按钮、状态标签、分页和确认弹窗。

### 核心组件交互设计

核心组件包括：

- `PostCard`：展示帖子摘要、板块、标题、徽标、作者信息和统计信息，并支持点击进入详情。
- `ActionBar`：统一处理点赞、收藏和举报按钮，展示激活态、忙碌态和操作事件。
- `CommentInput`：支持普通评论、回复模式、匿名选项、清空草稿和提交事件。
- `CommentItem`：展示作者、匿名标识、引用内容、正文、点赞和回复按钮。
- `NotificationDropdown`：顶部未读通知入口，支持轮询、未读徽标、预览和全部已读。
- `NotificationItem`：展示通知类型、发送者、关联帖子和已读状态，点击可跳转对应内容。
- `BoardCard`：展示板块名称、描述和帖子数量，并根据板块身份派生稳定视觉样式。

### 后台界面设计

后台界面强调可管理和可追踪：

- 左侧或顶部导航清晰区分统计、用户、帖子、评论、板块、举报和审计模块。
- 列表页面支持搜索、筛选、分页和状态标签。
- 高风险操作如删除、封禁、角色变更和举报处理需要二次确认。
- 后台操作成功后刷新列表并写入审计日志。
- 管理员和版主能看到与自己权限相匹配的入口和操作按钮。

## 系统安全性

### JWT 认证机制

系统采用 JWT 双 token 机制：

- access token 用于访问受保护接口，生命周期较短。
- refresh token 用于刷新 access token，生命周期较长。
- 前端在 Axios 客户端中统一注入 access token。
- access token 过期时可通过刷新接口获取新的 token。
- 登出时前端清理本地 token 和用户状态。

### 角色权限控制

角色权限设计包括：

- 普通用户可访问前台功能，不能访问后台治理接口。
- 版主可访问部分后台治理功能（举报、内容、板块管理），但只能查看和管理自己管辖板块的数据。
- 管理员可访问完整后台治理能力，跨板块管理所有数据。
- 后端 `IsAdminOrModerator` 和 `IsAdmin` 权限类负责最终权限判断。
- 资源归属由后端判断，例如版主只能访问自己管辖板块的帖子、评论和举报。

### CORS 配置

CORS 配置用于支持前后端分离开发：

- 开发环境允许前端 Vite dev server 请求 Django API。
- 认证接口支持携带授权请求头。
- 生产环境应收紧允许来源，避免开放过宽。

### 举报与审计

举报和审计共同支撑社区安全：

- 普通用户可举报违规帖子或评论。
- 管理员和版主在后台处理举报。
- 后台关键操作写入 `AuditLog`。
- 审计日志保留操作人、操作类型、目标对象和详细信息，支持后续追踪。

### 富文本与上传安全

富文本和上传是系统后续安全重点：

- Markdown 渲染需要控制原始 HTML，避免 XSS。
- 图片上传需要校验 MIME 类型、文件大小和存储路径。
- media 文件访问需要区分公开资源和受保护资源。

## 系统可靠性设计

### 统一响应格式

统一响应格式用于降低前后端联调成本：

- 成功响应包含业务数据和状态信息。
- 失败响应包含错误消息和字段级校验信息。
- 前端 API 客户端统一处理接口错误、登录过期和 toast 提示。

### 异常处理

异常处理覆盖以下场景：

- 认证失败返回未认证错误。
- 权限不足返回禁止访问错误。
- 资源不存在返回不存在错误。
- 参数校验失败返回字段级错误。
- 文件上传失败返回可展示错误信息。

### 数据校验

数据校验由前后端共同承担：

- 前端做基础表单校验和按钮禁用，减少明显无效请求。
- 后端 serializer 做最终校验，确保绕过前端也无法写入非法数据。
- 模型层保证唯一约束、外键关系和核心业务规则。

### 分页与缓存

分页和缓存提升高频读取可靠性：

- 帖子列表、评论列表、通知列表、后台列表和审计日志均应分页。
- 热榜结果缓存约 300 秒，减少重复计算。
- 前端 store 对点赞、收藏、关注和通知状态进行缓存，降低重复请求。

### 事务保护

事务保护用于保证复杂写操作一致性：

- 后台举报处理同时修改举报状态和内容状态时应保持一致。
- 积分流水与用户积分累计应避免重复写入。
- 通知、积分和审计等副作用需要避免部分写入造成数据不一致。

### 自动化测试覆盖

自动化测试为可靠性提供证据：

- 后端测试覆盖模型、序列化器、接口、权限、signals、后台治理、搜索热榜和稳定性。
- 前端测试覆盖 API、store、组件、页面、布局、设计 token 和辅助脚本。
- 性能报告覆盖 50 并发和 100 并发接口压力数据。

## 程序注释

程序注释和命名共同承担可读性。

### 代码风格原则

- **可读性 > 简洁性**：Campus BBS 更强调业务表达清晰，复杂逻辑宁可拆成多个小步骤，也不追求过度压缩。
- **一致性 > 个人偏好**：前后端命名、目录、组件职责和测试命名都尽量保持统一，避免局部风格冲突。
- **小函数 > 大函数**：视图、工具函数和前端方法按单一职责拆分，便于定位问题和编写测试。
- **有意义的命名**：模型、序列化器、组件、store action 和测试名称都直接表达业务含义。

### 注释约定

- 关键业务逻辑注释重点说明**为什么**这样做，而不是重复说明**做了什么**。
- 公共接口、前端导出组件和后端 API 应保留足够的文档注释，便于后续维护和评分审阅。
- TODO 统一使用 `// TODO(姓名): 说明要做的事情` 的格式，避免随意注释散落。

### 后端注释规范

后端代码注释主要体现在：

- 模型字段命名能够直接表达业务含义，例如 `student_id`、`is_draft`、`is_anonymous`、`is_pinned`、`is_featured`、`is_read`。
- serializer 方法通过校验函数集中说明业务规则，例如密码确认、封禁参数、举报处理状态和置顶加精参数。
- 视图类按资源命名，例如 `PostViewSet`、`CommentViewSet`、`FavoriteViewSet`、`NotificationViewSet`。
- 权限类命名直接表达访问规则，例如 `IsAdminOrModerator`。
- signals 文件说明触发条件和副作用，例如点赞触发通知、评论触发通知、发帖触发积分。
- moderation 的 mixin 将审计日志记录抽离，便于理解后台操作的统一记录方式。
- 后端公共接口和关键 serializer 方法保持明确命名，便于直接从代码结构理解业务边界。

### 前端注释规范

前端代码可读性主要体现在：

- API 文件按业务域拆分，例如 `post.js`、`interaction.js`、`reputation.js`。
- store action 命名描述用户行为，例如 `toggleLike`、`toggleFavorite`、`toggleFollow`、`loadNotifications`。
- 组件名称与职责一致，例如 `PostCard`、`ActionBar`、`CommentInput`、`NotificationDropdown`。
- 页面文件按路由功能命名，例如 `PostCreateView.vue`、`PostDetailView.vue`、`NotificationView.vue`、`UserView.vue`。
- 测试文件通过 describe 和 it 文案说明组件应如何表现，增强维护者理解。
- 前端公共组件与页面的说明信息集中在清晰命名和少量必要注释上，避免把实现细节写进注释。

### 测试文件注释与命名

测试文件虽然不一定依赖大量注释，但通过测试名称表达业务场景：

- 后端测试方法以 `test_` 开头，直接描述行为，例如注册成功、重复学号、普通用户不可创建板块、草稿不可见、通知已读。
- 前端 spec 使用英文测试描述说明组件和页面行为，例如加载通知、切换筛选、提交发帖、显示空态。
- 测试命名本身可作为代码行为说明，有助于后续维护和缺陷定位。

## 代码质量

### 后端代码质量

后端代码质量体现在：

- 按业务域拆分 app，避免所有逻辑集中在单一模块。
- 使用 serializer 统一参数校验，减少视图中手写校验。
- 使用 permission 类统一权限判断，避免每个接口重复写权限分支。
- 使用 signals 处理通知和积分副作用，降低 posts、interactions 与 reputation 之间的耦合。
- 使用 mixin 记录审计日志，减少后台视图重复代码。
- 使用测试文件覆盖关键路径，便于发现权限、边界和数据一致性问题。

### 前端代码质量

前端代码质量体现在：

- API、store、component、view 分层明确。
- 页面组件负责业务编排，通用组件负责局部展示和交互。
- Pinia store 统一管理跨页面状态，例如通知、点赞、收藏和关注。
- Axios 客户端统一配置 base URL、token 和错误处理。
- 设计 token 保证 UI 风格一致，降低页面间样式漂移。

### 测试覆盖

测试覆盖是代码质量的重要支撑：

- 后端 21 个测试文件覆盖 accounts、posts、interactions、discovery、moderation 和 reputation。
- 前端 21 个测试文件覆盖 API、store、组件、页面、layout、assets 和脚本。
- 测试内容覆盖模型、serializer、接口、权限、信号、缓存、分页、轮询、空态、错误态和性能数据。

## 帮助设计

帮助设计强调用户在操作过程中能够理解当前状态、下一步操作和错误原因。

### 表单输入提示

表单输入提示包括：

- 注册页提示学号、用户名、邮箱、院系、入学年份和密码要求。
- 登录页提示使用学号或用户名登录。
- 发帖页提示选择板块、标题字数、正文要求、匿名选项和草稿保存。
- 评论输入框区分普通评论和回复模式。
- 举报弹窗提示举报原因和提交要求。

### 错误提示

错误提示包括：

- 登录失败时提示账号或密码错误。
- 表单校验失败时在字段附近展示具体原因。
- 接口请求失败时展示 toast，并在部分页面提供重试按钮。
- 权限不足时展示页面级错误说明。
- 文件上传失败时提示文件类型、大小或网络问题。

### 操作引导

操作引导包括：

- 空状态显示明确说明，例如暂无帖子、暂无收藏、暂无通知。
- 空状态可提供下一步入口，例如去发帖、返回首页、查看热门内容。
- 删除帖子、删除评论、封禁用户和处理举报等高风险操作需要确认弹窗。
- 请求期间按钮进入 loading 或 disabled 状态，避免重复提交。
- 管理员登录后导航显示管理后台入口。

## 其他特性

### 草稿保存功能

草稿保存用于降低发帖中断成本。

- 用户可在发帖页选择保存草稿而不公开发布。
- 草稿不出现在公开帖子列表中。
- 草稿只对作者本人可见，并可在个人中心继续编辑。
- 他人无法评论或收藏草稿。
- 后端通过 `Post.is_draft` 控制可见性，前端通过草稿入口展示。

### 匿名发帖与评论

匿名机制用于保护校园讨论中的表达隐私。

- 用户在发帖或评论时可选择匿名。
- 匿名后前台隐藏真实作者。
- 系统为同一用户在同一帖子中生成稳定匿名 ID，便于讨论上下文识别。
- 同一用户在不同帖子中的匿名 ID 不同，降低跨帖关联风险。
- 后台仍可追踪真实作者，避免匿名被滥用。

### Markdown 富文本支持

Markdown 富文本提升帖子表达能力。

- 发帖页使用 `md-editor-v3` 提供 Markdown 编辑能力。
- 支持标题、加粗、斜体、代码块、引用、列表和表格。
- 支持图片上传后自动插入 Markdown 图片语法。
- 帖子详情页将 Markdown 渲染为 HTML 展示。
- 后续需要加强原始 HTML 过滤，避免 XSS 风险。

### 通知轮询机制

通知轮询提升互动实时性。

- `NotificationDropdown` 组件挂载时启动轮询，卸载时停止轮询。
- 轮询获取未读通知和未读数量。
- 用户可在顶部下拉框预览通知，也可进入通知中心查看完整列表。
- 通知中心支持类型筛选、已读状态筛选、单条已读、批量已读和全部已读。
- interaction store 负责轮询状态、通知缓存和未读数更新。

### 热度公式与内容发现

热榜用于提升内容发现效率。

- 热度分综合点赞数、评论数、浏览量和时间衰减。
- 热榜支持周、月、全部三个时间维度。
- 热榜结果缓存约 300 秒。
- 搜索支持标题和正文命中，并返回匹配片段。
- 最新话题页支持排序切换，帮助用户快速发现新内容。

### 积分与成长体系

积分体系用于鼓励正向参与。

- 发布帖子可获得积分。
- 发表评论可获得积分。
- 帖子被点赞可为作者增加积分。
- 帖子被加精可获得额外积分。
- 积分累计影响用户等级。
- 排行榜展示周榜、月榜和总榜排名。

### 审计日志追踪

审计日志用于保证后台治理可追溯。

- 封禁用户记录操作人、被封禁用户、原因和过期时间。
- 修改角色记录操作人、目标用户和新角色。
- 删除帖子或评论记录操作人和目标内容。
- 置顶、加精和取消操作记录目标帖子和操作类型。
- 任命版主记录操作人、板块和版主用户。
- 代码落点为 `backend/moderation/mixins.py::LogAuditMixin` 和后台治理视图。
