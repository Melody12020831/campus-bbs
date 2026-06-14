"""
moderation 视图定义。

提供管理后台的用户管理、内容管理、板块管理、统计等 API。
当前实现：用户管理部分。
"""

from django.contrib.auth import get_user_model
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, views

from accounts.models import BanRecord
from campus_bbs.utils import format_response
from interactions.models import Notification, Report
from moderation.models import AuditLog
from posts.models import Board, Comment, Post
from posts.serializers import BoardSerializer

from .mixins import log_audit
from .permissions import IsAdmin, IsAdminOrModerator
from .serializers import (
    AdminBanRecordSerializer,
    AdminBanSerializer,
    AdminCommentListSerializer,
    AdminPostListSerializer,
    AdminReportSerializer,
    AdminReportUpdateSerializer,
    AdminUserListSerializer,
    AssignModeratorSerializer,
    AuditLogListSerializer,
    ChangeRoleSerializer,
    ToggleFeatureSerializer,
    TogglePinSerializer,
)

User = get_user_model()


class AdminUserListView(generics.ListAPIView):
    """
    管理员获取用户列表。

    功能：
        - 分页返回用户列表（每页 20 条）
        - 支持按学号、用户名、昵称搜索（?search=关键词）
        - 仅管理员和版主可访问

    HTTP GET /api/admin/users/?search=xxx
    """

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = AdminUserListSerializer
    permission_classes = [IsAdminOrModerator]

    def get_queryset(self):
        """
        根据搜索参数过滤用户列表。

        搜索关键词匹配学号、用户名、昵称三个字段。
        无搜索关键词时返回全部用户。

        返回:
            QuerySet: 过滤后的用户列表
        """
        queryset = super().get_queryset()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(student_id__icontains=search)
                | Q(username__icontains=search)
                | Q(nickname__icontains=search)
            )
        return queryset

    def list(self, request, *args, **kwargs):
        """
        重写 list 方法以返回统一响应格式。
        """
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)

    def get_paginated_response(self, data):
        """
        返回分页格式的统一响应。
        """
        return format_response(
            data={
                "count": self.paginator.page.paginator.count,
                "next": self.paginator.get_next_link(),
                "previous": self.paginator.get_previous_link(),
                "results": data,
            },
        )


class AdminUserDetailView(views.APIView):
    """
    管理员查看单个用户详情。

    HTTP GET /api/admin/users/{id>}/

    参数:
        id: 用户 ID
    """

    permission_classes = [IsAdminOrModerator]

    def get(self, request, user_id):
        """
        获取指定用户的详细信息。

        参数:
            request: HTTP 请求
            user_id: 目标用户 ID
        返回:
            Response: 统一格式的用户详情
        """
        user = get_object_or_404(User, pk=user_id)
        serializer = AdminUserListSerializer(user)
        return format_response(data=serializer.data)


class ChangeRoleView(views.APIView):
    """
    管理员变更用户角色。

    HTTP PATCH /api/admin/users/{id}/role/

    参数:
        id: 用户 ID
    请求体:
        role: "user" | "moderator" | "admin"
    """

    permission_classes = [IsAdmin]

    def patch(self, request, user_id):
        """
        变更指定用户的角色。

        参数:
            request: HTTP 请求（含 role 字段）
            user_id: 目标用户 ID
        返回:
            Response: 统一格式的操作结果
        """
        user = get_object_or_404(User, pk=user_id)
        serializer = ChangeRoleSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_role = user.role
        user.role = serializer.validated_data["role"]
        user.save(update_fields=["role"])
        log_audit(
            request,
            action="change_role",
            target_type="user",
            target_id=user.id,
            detail={"old_role": old_role, "new_role": user.role},
        )
        return format_response(
            data={"id": user.id, "username": user.username, "role": user.role},
            message=f"用户角色已变更为 {dict(User.ROLE_CHOICES).get(user.role, user.role)}",
        )


class UserBanHistoryView(generics.ListAPIView):
    """
    查看用户的封禁历史。

    HTTP GET /api/admin/users/{id}/ban-history/

    参数:
        id: 用户 ID
    """

    serializer_class = AdminBanRecordSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        """
        获取指定用户的所有封禁记录，按时间倒序排列。

        返回:
            QuerySet: 封禁记录列表
        """
        user_id = self.kwargs.get("user_id")
        return BanRecord.objects.filter(user_id=user_id).order_by("-created_at")

    def list(self, request, *args, **kwargs):
        """
        重写 list 方法，先验证用户存在。
        """
        get_object_or_404(User, pk=self.kwargs.get("user_id"))
        return super().list(request, *args, **kwargs)

    def get_paginated_response(self, data):
        """
        返回分页格式的统一响应。
        """
        return format_response(
            data={
                "count": self.paginator.page.paginator.count,
                "results": data,
            },
        )


class AdminBanUserView(views.APIView):
    """
    管理员封禁用户。

    HTTP POST /api/admin/users/{id}/ban/

    参数:
        id: 用户 ID
    请求体:
        reason: 封禁原因
        expires_at: 过期时间（ISO 8601）
    """

    permission_classes = [IsAdmin]

    def post(self, request, user_id):
        """
        封禁指定用户。

        参数:
            request: HTTP 请求（含 reason, expires_at）
            user_id: 目标用户 ID
        返回:
            Response: 统一格式的封禁结果
        """
        target_user = get_object_or_404(User, pk=user_id)
        serializer = AdminBanSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        BanRecord.objects.update_or_create(
            user=target_user,
            is_active=True,
            defaults={
                "moderator": request.user,
                "reason": serializer.validated_data["reason"],
                "expires_at": serializer.validated_data["expires_at"],
            },
        )
        target_user.is_active = False
        target_user.save(update_fields=["is_active"])
        log_audit(
            request,
            action="ban_user",
            target_type="user",
            target_id=target_user.id,
            detail={"reason": serializer.validated_data["reason"]},
        )
        return format_response(
            message=f"用户 {target_user.username} 已封禁",
        )


class AdminUnbanView(views.APIView):
    """
    管理员解禁用户（将封禁记录设为失效）。

    HTTP PATCH /api/admin/ban-records/{id}/unban/

    参数:
        id: 封禁记录 ID
    """

    permission_classes = [IsAdmin]

    def patch(self, request, record_id):
        """
        解禁指定封禁记录。

        参数:
            request: HTTP 请求
            record_id: 封禁记录 ID
        返回:
            Response: 统一格式的解禁结果
        """
        record = get_object_or_404(BanRecord, pk=record_id)
        record.is_active = False
        record.save(update_fields=["is_active"])
        has_other_active_ban = BanRecord.objects.filter(
            user=record.user, is_active=True
        ).exclude(pk=record.pk).exists()
        if not has_other_active_ban:
            record.user.is_active = True
            record.user.save(update_fields=["is_active"])
        log_audit(
            request,
            action="unban_user",
            target_type="user",
            target_id=record.user_id,
        )
        return format_response(
            data={"id": record.id, "is_active": False},
            message="解禁成功",
        )


# ============================================================
# 内容管理
# ============================================================


class AdminPostListView(generics.ListAPIView):
    """
    管理员查看所有帖子列表。

    包含草稿和匿名帖子，管理员可见真实作者。

    HTTP GET /api/admin/posts/

    查询参数:
        board: 按板块 slug 筛选
        search: 按标题搜索
    """

    queryset = Post.objects.all().select_related("author", "board").order_by("-created_at")
    serializer_class = AdminPostListSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != "admin":
            qs = qs.filter(board__moderator=self.request.user)
        board = self.request.query_params.get("board", "").strip()
        if board:
            qs = qs.filter(board__slug=board)
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(title__icontains=search)
        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminPostDeleteView(views.APIView):
    """
    管理员强制删除帖子。

    HTTP DELETE /api/admin/posts/{id}/

    参数:
        id: 帖子 ID
    """

    permission_classes = [IsAdmin]

    def delete(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        post_title = post.title
        post_id_val = post.id
        author = post.author
        author_id = getattr(author, "id", None)
        if author_id:
            Notification.objects.create(
                recipient=author,
                sender=request.user,
                type=Notification.TYPE_SYSTEM,
            )
        post.delete()
        log_audit(
            request,
            action="delete_post",
            target_type="post",
            target_id=post_id_val,
            detail={"title": post_title, "notified_author_id": author_id},
        )
        return format_response(message=f"帖子 #{post_id} 已删除")


class AdminPostPinView(views.APIView):
    """
    管理员置顶/取消置顶帖子。

    HTTP PATCH /api/admin/posts/{id}/pin/

    参数:
        id: 帖子 ID
    请求体:
        is_pinned: true=置顶，false=取消置顶
    """

    permission_classes = [IsAdmin]

    def patch(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        serializer = TogglePinSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        post.is_pinned = serializer.validated_data["is_pinned"]
        post.save(update_fields=["is_pinned"])
        log_audit(
            request,
            action="pin_post" if post.is_pinned else "unpin_post",
            target_type="post",
            target_id=post.id,
            detail={"title": post.title, "is_pinned": post.is_pinned},
        )
        action = "已置顶" if post.is_pinned else "已取消置顶"
        return format_response(
            data={"id": post.id, "title": post.title, "is_pinned": post.is_pinned},
            message=f"帖子 '{post.title}' {action}",
        )


class AdminPostFeatureView(views.APIView):
    """
    管理员加精/取消加精帖子。

    HTTP PATCH /api/admin/posts/{id}/feature/

    参数:
        id: 帖子 ID
    请求体:
        is_featured: true=加精，false=取消加精
    """

    permission_classes = [IsAdmin]

    def patch(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        serializer = ToggleFeatureSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        post.is_featured = serializer.validated_data["is_featured"]
        post.save(update_fields=["is_featured"])
        log_audit(
            request,
            action="feature_post" if post.is_featured else "unfeature_post",
            target_type="post",
            target_id=post.id,
            detail={"title": post.title, "is_featured": post.is_featured},
        )
        action = "已加精" if post.is_featured else "已取消加精"
        return format_response(
            data={"id": post.id, "title": post.title, "is_featured": post.is_featured},
            message=f"帖子 '{post.title}' {action}",
        )


class AdminCommentListView(generics.ListAPIView):
    """
    管理员查看所有回帖列表。

    HTTP GET /api/admin/comments/

    查询参数:
        post: 按帖子 ID 筛选
    """

    queryset = Comment.objects.all().select_related("author", "post").order_by("-created_at")
    serializer_class = AdminCommentListSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != "admin":
            qs = qs.filter(post__board__moderator=self.request.user)
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(body__icontains=search)
        author = self.request.query_params.get("author", "").strip()
        if author:
            qs = qs.filter(author__username__icontains=author)
        post_id = self.request.query_params.get("post", "").strip()
        if post_id:
            qs = qs.filter(post_id=post_id)
        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminCommentDeleteView(views.APIView):
    """
    管理员强制删除回帖。

    HTTP DELETE /api/admin/comments/{id}/

    参数:
        id: 回帖 ID
    """

    permission_classes = [IsAdmin]

    def delete(self, request, comment_id):
        comment = get_object_or_404(Comment, pk=comment_id)
        comment.delete()
        log_audit(
            request,
            action="delete_comment",
            target_type="comment",
            target_id=comment_id,
        )
        return format_response(message=f"回帖 #{comment_id} 已删除")


# ============================================================
# 板块管理
# ============================================================


class AdminBoardListView(generics.ListCreateAPIView):
    """
    管理员获取板块列表 / 创建板块。

    HTTP GET /api/admin/boards/      → 板块列表
    HTTP POST /api/admin/boards/     → 创建板块（需提供 name, slug）
    """

    queryset = Board.objects.all().select_related("parent", "moderator")
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != "admin":
            qs = qs.filter(moderator=self.request.user)
        return qs

    def get_serializer_class(self):
        return BoardSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = BoardSerializer(queryset, many=True)
        return format_response(data=serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = BoardSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        self.perform_create(serializer)
        return format_response(
            data=serializer.data, message="板块创建成功", status=status.HTTP_201_CREATED
        )

    def perform_create(self, serializer):
        serializer.save()


class AdminBoardDetailView(views.APIView):
    """
    管理员更新 / 删除板块。

    HTTP PUT /api/admin/boards/{slug}/    → 更新板块
    HTTP DELETE /api/admin/boards/{slug}/ → 删除板块

    参数:
        slug: 板块标识
    """

    permission_classes = [IsAdminOrModerator]

    def get_object(self, slug):
        board = get_object_or_404(Board, slug=slug)
        if self.request.user.role != "admin" and board.moderator != self.request.user:
            from django.http import Http404
            raise Http404
        return board

    def put(self, request, slug):
        board = self.get_object(slug)
        serializer = BoardSerializer(board, data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()
        return format_response(data=serializer.data, message="板块更新成功")

    def delete(self, request, slug):
        board = self.get_object(slug)
        board_id = board.id
        board_name = board.name
        board.delete()
        log_audit(
            request,
            action="delete_board",
            target_type="board",
            target_id=board_id,
            detail={"slug": slug, "name": board_name},
        )
        return format_response(message=f"板块 '{slug}' 已删除")


class AdminAssignModeratorView(views.APIView):
    """
    任命/撤换版主。

    HTTP PATCH /api/admin/boards/{slug}/moderator/

    参数:
        slug: 板块标识
    请求体:
        moderator_id: 版主用户 ID（不传或 null 则撤换版主）
    """

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, slug):
        board = get_object_or_404(Board, slug=slug)
        if request.user.role != "admin" and board.moderator != request.user:
            return format_response(
                code=1001, message="无权操作此板块",
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = AssignModeratorSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        moderator_id = serializer.validated_data.get("moderator_id")
        if moderator_id:
            moderator = get_object_or_404(User, pk=moderator_id)
            board.moderator = moderator
            board.save(update_fields=["moderator"])
            log_audit(
                request,
                action="assign_moderator",
                target_type="board",
                target_id=board.id,
                detail={
                    "slug": board.slug,
                    "moderator_id": moderator.id,
                    "moderator": moderator.username,
                },
            )
            return format_response(
                data={"slug": board.slug, "moderator": moderator.username},
                message=f"已任命 {moderator.username} 为 '{board.name}' 版主",
            )
        else:
            board.moderator = None
            board.save(update_fields=["moderator"])
            log_audit(
                request,
                action="remove_moderator",
                target_type="board",
                target_id=board.id,
                detail={"slug": board.slug},
            )
            return format_response(
                data={"slug": board.slug, "moderator": None},
                message=f"已撤换 '{board.name}' 的版主",
            )


class AdminAuditLogListView(generics.ListAPIView):
    """
    管理员查看审计日志列表。

    HTTP GET /api/admin/audit-logs/

    查询参数:
        action: 按操作类型筛选
        operator: 按操作人 ID 筛选
        target_type: 按对象类型筛选
    """

    queryset = AuditLog.objects.all().select_related("operator").order_by("-created_at")
    serializer_class = AuditLogListSerializer
    permission_classes = [IsAdmin]
    pagination_class = None

    def get_queryset(self):
        queryset = super().get_queryset()
        action = self.request.query_params.get("action", "").strip()
        if action:
            queryset = queryset.filter(action=action)
        operator = self.request.query_params.get("operator", "").strip()
        if operator:
            queryset = queryset.filter(operator_id=operator)
        target_type = self.request.query_params.get("target_type", "").strip()
        if target_type:
            queryset = queryset.filter(target_type=target_type)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


# ============================================================
# 数据统计
# ============================================================


class StatsOverviewView(views.APIView):
    """
    数据概览统计。

    HTTP GET /api/admin/stats/overview/

    返回总用户数、总帖子数、总回帖数、板块数。
    """

    permission_classes = [IsAdmin]

    def get(self, request):
        total_users = User.objects.count()
        total_posts = Post.objects.count()
        total_comments = Comment.objects.count()
        total_boards = Board.objects.count()
        return format_response(
            data={
                "total_users": total_users,
                "total_posts": total_posts,
                "total_comments": total_comments,
                "total_boards": total_boards,
            }
        )


class DailyStatsView(views.APIView):
    """
    每日统计数据。

    HTTP GET /api/admin/stats/daily/?days=7

    查询参数:
        days: 最近 N 天（默认 7）

    返回每日新增用户数、发帖量、回帖量。
    """

    permission_classes = [IsAdmin]

    def get(self, request):
        from datetime import timedelta

        from django.utils import timezone

        days = request.query_params.get("days", 7)
        try:
            days = int(days)
        except (ValueError, TypeError):
            days = 7
        if days < 1:
            days = 7
        if days > 365:
            days = 365

        today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        daily_data = []
        for i in range(days - 1, -1, -1):
            day_start = today - timedelta(days=i)
            day_end = day_start + timedelta(days=1)
            date_str = day_start.strftime("%Y-%m-%d")

            new_users = User.objects.filter(
                date_joined__gte=day_start, date_joined__lt=day_end
            ).count()
            new_posts = Post.objects.filter(
                created_at__gte=day_start, created_at__lt=day_end
            ).count()
            new_comments = Comment.objects.filter(
                created_at__gte=day_start, created_at__lt=day_end
            ).count()

            daily_data.append(
                {
                    "date": date_str,
                    "new_users": new_users,
                    "new_posts": new_posts,
                    "new_comments": new_comments,
                }
            )

        return format_response(data=daily_data)


class ActiveUsersView(views.APIView):
    """
    活跃用户统计。

    HTTP GET /api/admin/stats/active-users/

    返回日活（DAU）和周活（WAU）用户数。
    活跃定义为当天/当周有回帖或发帖的用户。
    """

    permission_classes = [IsAdmin]

    def get(self, request):
        from datetime import timedelta

        from django.utils import timezone

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())

        # 日活：今天有发帖或回帖的用户
        dau_users = set()
        for model in (Post, Comment):
            ids = (
                model.objects.filter(created_at__gte=today_start)
                .values_list("author_id", flat=True)
                .distinct()
            )
            dau_users.update(ids)

        # 周活：本周有发帖或回帖的用户
        wau_users = set()
        for model in (Post, Comment):
            ids = (
                model.objects.filter(created_at__gte=week_start)
                .values_list("author_id", flat=True)
                .distinct()
            )
            wau_users.update(ids)

        return format_response(
            data={
                "dau": len(dau_users),
                "wau": len(wau_users),
            }
        )


# ============================================================
# 举报队列
# ============================================================


class AdminReportListView(generics.ListAPIView):
    """
    管理员查看举报队列。

    HTTP GET /api/admin/reports/

    查询参数:
        status: 按状态筛选（pending / resolved / dismissed）
    """

    queryset = (
        Report.objects.all().select_related("reporter", "post", "comment").order_by("-created_at")
    )
    serializer_class = AdminReportSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role != "admin":
            qs = qs.filter(
                Q(post__board__moderator=self.request.user)
                | Q(comment__post__board__moderator=self.request.user)
            )
        status = self.request.query_params.get("status", "").strip()
        if status:
            qs = qs.filter(status=status)
        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminReportUpdateView(views.APIView):
    """
    管理员处理举报。

    HTTP PATCH /api/admin/reports/{id}/

    参数:
        id: 举报记录 ID
    请求体:
        status: "resolved"（通过）或 "dismissed"（驳回）
    """

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, report_id):
        report = get_object_or_404(Report, pk=report_id)
        if request.user.role != "admin":
            in_board = Report.objects.filter(
                pk=report_id,
            ).filter(
                Q(post__board__moderator=request.user)
                | Q(comment__post__board__moderator=request.user)
            ).exists()
            if not in_board:
                return format_response(
                    code=1001, message="无权操作此举报",
                    status=status.HTTP_403_FORBIDDEN,
                )
        serializer = AdminReportUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return format_response(
                code=1001,
                message="参数错误",
                data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_status = serializer.validated_data["status"]
        action = serializer.validated_data.get("action", "mark_only")
        resolution_note = serializer.validated_data.get("resolution_note", "")

        if action == "delete_post" and not report.post_id:
            return format_response(
                code=1001,
                message="该举报没有关联帖子",
                status=status.HTTP_400_BAD_REQUEST,
            )
        if action == "delete_comment" and not report.comment_id:
            return format_response(
                code=1001,
                message="该举报没有关联评论",
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_snapshot = {
            "post_id": report.post_id,
            "post_title": report.post.title if report.post_id else None,
            "comment_id": report.comment_id,
        }

        log_detail = {
            "status": target_status,
            "action": action,
            "resolution_note": resolution_note,
            **target_snapshot,
        }

        if target_status == Report.STATUS_RESOLVED and action in ("delete_post", "delete_comment"):
            self._notify_reporter(
                report, action, resolution_note, request.user, include_target=False
            )
            log_audit(
                request,
                action="handle_report",
                target_type="report",
                target_id=report.id,
                detail=log_detail,
            )
            if action == "delete_post":
                report.post.delete()
            else:
                report.comment.delete()
            return format_response(
                data={"id": report.id, "status": target_status, "action": action},
                message=f"举报 #{report_id} 已处理",
            )

        report.status = target_status
        report.save(update_fields=["status"])
        self._notify_reporter(report, action, resolution_note, request.user)
        log_audit(
            request,
            action="handle_report",
            target_type="report",
            target_id=report.id,
            detail=log_detail,
        )
        status_text = "已处理" if report.status == "resolved" else "已驳回"
        return format_response(
            data={"id": report.id, "status": report.status, "action": action},
            message=f"举报 #{report_id} {status_text}",
        )

    def _notify_reporter(self, report, action, resolution_note, operator, include_target=True):
        if not report.reporter_id:
            return

        Notification.objects.create(
            recipient=report.reporter,
            sender=operator,
            type=Notification.TYPE_SYSTEM,
            post=report.post if include_target and report.post_id else None,
            comment=report.comment if include_target and report.comment_id else None,
        )
