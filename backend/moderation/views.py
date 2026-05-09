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

from .permissions import IsAdminOrModerator
from .serializers import (
    AdminBanRecordSerializer,
    AdminBanSerializer,
    AdminUserListSerializer,
    ChangeRoleSerializer,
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
    permission_classes = [IsAdminOrModerator]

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
                code=1001, message="参数错误", data=serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.role = serializer.validated_data["role"]
        user.save(update_fields=["role"])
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
    permission_classes = [IsAdminOrModerator]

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
    permission_classes = [IsAdminOrModerator]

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
                code=1001, message="参数错误", data=serializer.errors,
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
    permission_classes = [IsAdminOrModerator]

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
        return format_response(
            data={"id": record.id, "is_active": False},
            message="解禁成功",
        )
