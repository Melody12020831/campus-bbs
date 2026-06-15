from django.contrib.auth import get_user_model
from rest_framework import permissions, status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.throttling import UserRateThrottle
from rest_framework.views import APIView

from campus_bbs.throttling import UserOrAnonScopedRateThrottle
from campus_bbs.utils import format_response

from .models import Favorite, Follow, Like, Notification, Report
from .serializers import (
    FavoriteSerializer,
    FollowSerializer,
    FollowUserSerializer,
    LikeSerializer,
    NotificationSerializer,
    ReportSerializer,
)

User = get_user_model()


class StandardPageNumberPagination(PageNumberPagination):
    """标准分页器"""
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100

    def get_paginated_response(self, data):
        """返回统一格式的分页响应"""
        return format_response(
            data={
                "count": self.page.paginator.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            },
        )


class LikeToggleView(APIView):
    """点赞/取消点赞切换"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """处理点赞或取消点赞请求"""
        serializer = LikeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        content_type = serializer.validated_data["content_type"]
        target_id = serializer.validated_data["target_id"]

        like, created = Like.objects.get_or_create(
            user=user,
            content_type=content_type,
            object_id=target_id,
        )

        if not created:
            like.delete()

        like_count = Like.objects.filter(
            content_type=content_type,
            object_id=target_id,
        ).count()

        return format_response(
            data={"liked": created, "like_count": like_count},
            message="点赞成功" if created else "已取消点赞",
            status=status.HTTP_200_OK,
        )


class FavoriteViewSet(viewsets.ModelViewSet):
    """收藏管理：列表 / 添加 / 删除"""

    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPageNumberPagination
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_throttles(self):
        """写入操作应用 write 限流范围"""
        self.throttle_scope = "write" if self.action in ("create", "destroy") else None
        return super().get_throttles()

    def get_queryset(self):
        """获取当前用户的收藏列表"""
        return (
            Favorite.objects.filter(user=self.request.user)
            .select_related("post")
            .order_by("-created_at")
        )

    def create(self, request, *args, **kwargs):
        """添加收藏"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        post = serializer.validated_data["post"]
        _, created = Favorite.objects.get_or_create(user=request.user, post=post)

        if not created:
            return format_response(code=1001, message="已经收藏过了")

        return format_response(
            data=FavoriteSerializer(
                Favorite.objects.select_related("post").get(user=request.user, post=post)
            ).data,
            message="收藏成功",
            status=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        """获取单个收藏详情"""
        instance = self.get_object()
        return format_response(data=self.get_serializer(instance).data)

    def destroy(self, request, *args, **kwargs):
        """取消收藏"""
        instance = self.get_object()
        instance.delete()
        return format_response(message="已取消收藏")


class FollowToggleView(APIView):
    """关注/取消关注切换"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """处理关注或取消关注请求"""
        serializer = FollowSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        target_user_id = serializer.validated_data["user_id"]
        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following_id=target_user_id,
        )

        if not created:
            follow.delete()

        return format_response(
            data={"followed": created},
            message="关注成功" if created else "已取消关注",
        )


class FollowingListView(APIView):
    """我的关注列表"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """获取当前用户的关注列表"""
        following_ids = Follow.objects.filter(follower=request.user).values_list(
            "following_id", flat=True
        )
        users = User.objects.filter(pk__in=following_ids)
        data = FollowUserSerializer(users, many=True).data
        return format_response(data=data)


class FollowerListView(APIView):
    """我的粉丝列表"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """获取当前用户的粉丝列表"""
        follower_ids = Follow.objects.filter(following=request.user).values_list(
            "follower_id", flat=True
        )
        users = User.objects.filter(pk__in=follower_ids)
        data = FollowUserSerializer(users, many=True).data
        return format_response(data=data)


class ReportCreateView(APIView):
    """提交举报"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """处理举报提交请求"""
        serializer = ReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        post = serializer.validated_data.get("post")
        comment = serializer.validated_data.get("comment")

        exists = Report.objects.filter(
            reporter=request.user,
            post=post,
            comment=comment,
            status=Report.STATUS_PENDING,
        ).exists()
        if exists:
            return format_response(code=1002, message="您已举报过该内容，正在处理中")

        serializer.save(reporter=request.user)
        return format_response(
            data=serializer.data,
            message="举报提交成功",
            status=status.HTTP_201_CREATED,
        )


class NotificationViewSet(viewsets.ModelViewSet):
    """通知管理：列表 / 未读数 / 标记已读"""

    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPageNumberPagination
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        """获取当前用户的通知列表"""
        return Notification.objects.filter(recipient=self.request.user).select_related(
            "sender", "post", "comment"
        )

    def list(self, request, *args, **kwargs):
        """获取通知列表，含未读数"""
        queryset = self.filter_queryset(self.get_queryset())

        is_read = request.query_params.get("is_read")
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == "true")

        unread_count = self.get_queryset().filter(is_read=False).count()

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            resp = self.get_paginated_response(serializer.data)
            resp.data["data"]["unread_count"] = unread_count
            return resp

        serializer = self.get_serializer(queryset, many=True)
        return format_response(data={"results": serializer.data, "unread_count": unread_count})


class MarkNotificationReadView(APIView):
    """标记单条通知为已读"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request, pk):
        """标记指定通知为已读"""
        updated = Notification.objects.filter(pk=pk, recipient=request.user, is_read=False).update(
            is_read=True
        )

        if not updated:
            return format_response(code=1003, message="通知不存在或已读")

        return format_response(message="已标记为已读")


class MarkAllNotificationsReadView(APIView):
    """标记所有通知为已读"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """将所有未读通知标记为已读"""
        count = Notification.objects.filter(recipient=request.user, is_read=False).update(
            is_read=True
        )

        return format_response(
            data={"marked_count": count},
            message=f"已将 {count} 条通知标记为已读",
        )
