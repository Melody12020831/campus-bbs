"""
moderation 视图定义。

提供管理后台的用户管理、内容管理、板块管理、统计等 API。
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
    """管理员获取用户列表"""

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = AdminUserListSerializer
    permission_classes = [IsAdminOrModerator]

    def get_queryset(self):
        """根据搜索参数过滤用户列表"""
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
        """重写 list 方法以返回统一响应格式"""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)

    def get_paginated_response(self, data):
        """返回分页格式的统一响应"""
        return format_response(
            data={
                "count": self.paginator.page.paginator.count,
                "next": self.paginator.get_next_link(),
                "previous": self.paginator.get_previous_link(),
                "results": data,
            },
        )


class AdminUserDetailView(views.APIView):
    """管理员查看单个用户详情"""

    permission_classes = [IsAdminOrModerator]

    def get(self, request, user_id):
        """获取指定用户的详细信息"""
        user = get_object_or_404(User, pk=user_id)
        serializer = AdminUserListSerializer(user)
        return format_response(data=serializer.data)


class ChangeRoleView(views.APIView):
    """管理员变更用户角色"""

    permission_classes = [IsAdmin]

    def patch(self, request, user_id):
        """变更指定用户的角色"""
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
    """查看用户的封禁历史"""

    serializer_class = AdminBanRecordSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        """获取指定用户的所有封禁记录"""
        user_id = self.kwargs.get("user_id")
        return BanRecord.objects.filter(user_id=user_id).order_by("-created_at")

    def list(self, request, *args, **kwargs):
        """重写 list 方法，先验证用户存在"""
        get_object_or_404(User, pk=self.kwargs.get("user_id"))
        return super().list(request, *args, **kwargs)

    def get_paginated_response(self, data):
        """返回分页格式的统一响应"""
        return format_response(
            data={
                "count": self.paginator.page.paginator.count,
                "results": data,
            },
        )


class AdminBanUserView(views.APIView):
    """管理员封禁用户"""

    permission_classes = [IsAdmin]

    def post(self, request, user_id):
        """封禁指定用户"""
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
    """管理员解禁用户"""

    permission_classes = [IsAdmin]

    def patch(self, request, record_id):
        """解禁指定封禁记录"""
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


class AdminPostListView(generics.ListAPIView):
    """管理员查看所有帖子列表"""

    queryset = Post.objects.all().select_related("author", "board").order_by("-created_at")
    serializer_class = AdminPostListSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        """筛选帖子：版主只能看管辖板块，管理员看全部"""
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
        """返回帖子列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminPostDeleteView(views.APIView):
    """强制删除帖子（管理员/版主）"""

    permission_classes = [IsAdminOrModerator]

    def delete(self, request, post_id):
        """删除指定帖子并通知作者"""
        post = get_object_or_404(Post, pk=post_id)
        if request.user.role != "admin" and post.board.moderator_id != request.user.id:
            return format_response(
                code=1001, message="无权操作此帖子",
                status=status.HTTP_403_FORBIDDEN,
            )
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
    """置顶/取消置顶帖子（管理员/版主）"""

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, post_id):
        """切换帖子置顶状态"""
        post = get_object_or_404(Post, pk=post_id)
        if request.user.role != "admin" and post.board.moderator_id != request.user.id:
            return format_response(
                code=1001, message="无权操作此帖子",
                status=status.HTTP_403_FORBIDDEN,
            )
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
    """加精/取消加精帖子（管理员/版主）"""

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, post_id):
        """切换帖子加精状态"""
        post = get_object_or_404(Post, pk=post_id)
        if request.user.role != "admin" and post.board.moderator_id != request.user.id:
            return format_response(
                code=1001, message="无权操作此帖子",
                status=status.HTTP_403_FORBIDDEN,
            )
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
    """管理员查看所有回帖列表"""

    queryset = Comment.objects.all().select_related("author", "post").order_by("-created_at")
    serializer_class = AdminCommentListSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        """筛选回帖：版主只能看管辖板块，管理员看全部"""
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
        """返回回帖列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminCommentDeleteView(views.APIView):
    """强制删除回帖（管理员/版主）"""

    permission_classes = [IsAdminOrModerator]

    def delete(self, request, comment_id):
        """删除指定回帖"""
        comment = get_object_or_404(Comment, pk=comment_id)
        if request.user.role != "admin" and comment.post.board.moderator_id != request.user.id:
            return format_response(
                code=1001, message="无权操作此评论",
                status=status.HTTP_403_FORBIDDEN,
            )
        comment.delete()
        log_audit(
            request,
            action="delete_comment",
            target_type="comment",
            target_id=comment_id,
        )
        return format_response(message=f"回帖 #{comment_id} 已删除")


class AdminBoardListView(generics.ListCreateAPIView):
    """管理员获取板块列表 / 创建板块"""

    queryset = Board.objects.all().select_related("parent", "moderator")
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        """筛选板块：版主只能看管辖板块"""
        qs = super().get_queryset()
        if self.request.user.role != "admin":
            qs = qs.filter(moderator=self.request.user)
        return qs

    def get_serializer_class(self):
        """返回板块序列化器"""
        return BoardSerializer

    def list(self, request, *args, **kwargs):
        """返回板块列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = BoardSerializer(queryset, many=True)
        return format_response(data=serializer.data)

    def create(self, request, *args, **kwargs):
        """创建新板块"""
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
        """保存新板块"""
        serializer.save()


class AdminBoardDetailView(views.APIView):
    """管理员更新 / 删除板块"""

    permission_classes = [IsAdminOrModerator]

    def get_object(self, slug):
        """获取板块实例并校验权限"""
        board = get_object_or_404(Board, slug=slug)
        if self.request.user.role != "admin" and board.moderator != self.request.user:
            from django.http import Http404
            raise Http404
        return board

    def put(self, request, slug):
        """更新板块信息"""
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
        """删除板块"""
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
    """任命/撤换版主"""

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, slug):
        """任命或撤换指定板块的版主"""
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
    """管理员查看审计日志列表"""

    queryset = AuditLog.objects.all().select_related("operator").order_by("-created_at")
    serializer_class = AuditLogListSerializer
    permission_classes = [IsAdmin]
    pagination_class = None

    def get_queryset(self):
        """按操作类型、操作人、对象类型筛选"""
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
        """返回审计日志列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class StatsOverviewView(views.APIView):
    """数据概览统计"""

    permission_classes = [IsAdmin]

    def get(self, request):
        """返回总用户数、总帖子数、总回帖数、板块数"""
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
    """每日统计数据"""

    permission_classes = [IsAdmin]

    def get(self, request):
        """返回最近 N 天的每日新增用户、帖子、回帖量"""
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
    """活跃用户统计"""

    permission_classes = [IsAdmin]

    def get(self, request):
        """返回日活（DAU）和周活（WAU）用户数"""
        from datetime import timedelta

        from django.utils import timezone

        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())

        dau_users = set()
        for model in (Post, Comment):
            ids = (
                model.objects.filter(created_at__gte=today_start)
                .values_list("author_id", flat=True)
                .distinct()
            )
            dau_users.update(ids)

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


class AdminReportListView(generics.ListAPIView):
    """管理员查看举报队列"""

    queryset = (
        Report.objects.all().select_related("reporter", "post", "comment").order_by("-created_at")
    )
    serializer_class = AdminReportSerializer
    permission_classes = [IsAdminOrModerator]
    pagination_class = None

    def get_queryset(self):
        """筛选举报：版主只看管辖板块，管理员看全部"""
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
        """返回举报列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class AdminReportUpdateView(views.APIView):
    """管理员处理举报"""

    permission_classes = [IsAdminOrModerator]

    def patch(self, request, report_id):
        """处理举报：通过或驳回，可选删除内容"""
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
        """通知举报人处理结果"""
        if not report.reporter_id:
            return

        Notification.objects.create(
            recipient=report.reporter,
            sender=operator,
            type=Notification.TYPE_SYSTEM,
            post=report.post if include_target and report.post_id else None,
            comment=report.comment if include_target and report.comment_id else None,
        )
