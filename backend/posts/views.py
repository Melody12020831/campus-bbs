from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from django.core.files.storage import default_storage
from django.db.models import Count, ExpressionWrapper, F, IntegerField, Prefetch, Q, Value
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.views import APIView

from campus_bbs.throttling import UserOrAnonScopedRateThrottle
from campus_bbs.utils import format_response

from .models import Board, Comment, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    BoardSerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
)

POST_EDIT_TIME_LIMIT = timedelta(minutes=30)


class StandardPageNumberPagination(PageNumberPagination):
    """标准分页器，默认每页 20 条，最大 100 条"""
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


class StandardResponseModelViewSet(viewsets.ModelViewSet):
    """基础视图集，使用统一响应格式封装 CRUD 操作"""
    pagination_class = StandardPageNumberPagination
    create_success_message = "创建成功"
    update_success_message = "更新成功"
    destroy_success_message = "删除成功"

    def retrieve(self, request, *args, **kwargs):
        """获取单个资源详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return format_response(data=serializer.data)

    def create(self, request, *args, **kwargs):
        """创建新资源"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return format_response(
            data=serializer.data,
            message=self.create_success_message,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        """更新已有资源"""
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return format_response(data=serializer.data, message=self.update_success_message)

    def destroy(self, request, *args, **kwargs):
        """删除资源"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return format_response(message=self.destroy_success_message)


class BoardViewSet(StandardResponseModelViewSet):
    """
    Board API for listing campus sections and maintaining section metadata.
    """

    queryset = (
        Board.objects.select_related("parent", "moderator")
        .annotate(post_count=Count("posts", filter=Q(posts__is_draft=False)))
        .order_by("name")
    )
    serializer_class = BoardSerializer
    lookup_field = "slug"

    def get_permissions(self):
        """非安全操作需管理员权限，其余允许任意访问"""
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class PostViewSet(StandardResponseModelViewSet):
    """
    Post API for list, detail, create, update, delete and ordered pagination.
    """

    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    throttle_classes = [AnonRateThrottle, UserRateThrottle, UserOrAnonScopedRateThrottle]
    create_success_message = "帖子创建成功"
    update_success_message = "帖子更新成功"
    destroy_success_message = "帖子删除成功"

    def get_throttles(self):
        """写入操作应用 write 限流范围"""
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.throttle_scope = "write"
        else:
            self.throttle_scope = None
        return super().get_throttles()

    def get_serializer_class(self):
        """列表操作使用 PostListSerializer，其余使用 PostDetailSerializer"""
        if self.action == "list":
            return PostListSerializer
        return PostDetailSerializer

    def get_queryset(self):
        """构建帖子查询集，含注解字段、过滤条件及排序"""
        queryset = (
            Post.objects.select_related("author", "board", "board__parent")
            .annotate(comment_count=Count("comments", distinct=True))
            .annotate(
                hot_score=ExpressionWrapper(
                    F("view_count") + F("comment_count") * Value(2),
                    output_field=IntegerField(),
                ),
            )
        )
        if self.action == "retrieve":
            queryset = queryset.prefetch_related(
                Prefetch(
                    "comments",
                    queryset=Comment.objects.select_related(
                        "author", "quote", "quote__author"
                    ).order_by("created_at"),
                )
            )

        if self.action in ("list", "retrieve"):
            user = self.request.user
            if self.action == "list":
                is_draft = self.request.query_params.get("is_draft")
                if is_draft is None:
                    queryset = queryset.filter(is_draft=False)
                elif is_draft.lower() == "true":
                    if not user.is_authenticated:
                        queryset = queryset.none()
                    else:
                        queryset = queryset.filter(author=user, is_draft=True)
                else:
                    queryset = queryset.filter(is_draft=False)
            elif user.is_authenticated:
                queryset = queryset.filter(Q(is_draft=False) | Q(author=user))
            else:
                queryset = queryset.filter(is_draft=False)

        board_slug = self.request.query_params.get("board") or self.request.query_params.get(
            "board_slug"
        )
        if board_slug:
            queryset = queryset.filter(board__slug=board_slug)

        author_id = self.request.query_params.get("author")
        if author_id:
            queryset = queryset.filter(author_id=author_id)

        is_draft = self.request.query_params.get("is_draft")
        if is_draft is not None and self.action != "list":
            queryset = queryset.filter(is_draft=is_draft.lower() == "true")

        return self._order_queryset(queryset)

    def retrieve(self, request, *args, **kwargs):
        """获取帖子详情并增加浏览量"""
        instance = self.get_object()
        Post.objects.filter(pk=instance.pk).update(view_count=F("view_count") + 1)
        instance.view_count = (instance.view_count or 0) + 1
        serializer = self.get_serializer(instance)
        return format_response(data=serializer.data)

    def perform_create(self, serializer):
        """创建帖子时自动设置作者为当前用户"""
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        """更新帖子前检查编辑时间限制"""
        self._enforce_edit_time_limit(serializer.instance)
        serializer.save()

    def _order_queryset(self, queryset):
        """根据请求参数应用排序（最新/最旧/最热/回复数）"""
        ordering = (
            self.request.query_params.get("ordering")
            or self.request.query_params.get("sort")
            or "latest"
        )
        if ordering in ("time", "latest", "-created_at"):
            return queryset.order_by("-is_pinned", "-created_at")
        if ordering in ("oldest", "created_at"):
            return queryset.order_by("created_at")
        if ordering in ("hot", "hot_score"):
            return queryset.order_by("-is_pinned", "-is_featured", "-hot_score", "-created_at")
        if ordering in ("replies", "comments", "reply_count"):
            return queryset.order_by("-is_pinned", "-comment_count", "-created_at")
        return queryset.order_by("-is_pinned", "-created_at")

    def _enforce_edit_time_limit(self, post):
        """强制编辑时间限制，超过 30 分钟后禁止编辑"""
        if timezone.now() - post.created_at > POST_EDIT_TIME_LIMIT:
            raise PermissionDenied("帖子超过 30 分钟后不可编辑")


class ImageUploadView(APIView):
    """图片上传接口，支持 jpg/png/gif/webp 格式"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "upload"

    def post(self, request):
        """处理图片上传，校验格式后保存至存储后端"""
        file = request.FILES.get("image")
        if not file:
            return format_response(
                code=1001, message="请选择图片", status=status.HTTP_400_BAD_REQUEST
            )
        ext = Path(file.name).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
            return format_response(
                code=1002,
                message="仅支持 jpg/png/gif/webp 格式",
                status=status.HTTP_400_BAD_REQUEST,
            )
        filename = f"posts/{uuid4().hex}{ext}"
        path = default_storage.save(filename, file)
        url = f"/media/{path}"
        return format_response(
            data={"url": url}, message="上传成功", status=status.HTTP_201_CREATED
        )


class CommentViewSet(StandardResponseModelViewSet):
    """
    Comment API for creating, editing and deleting post replies.
    """

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    throttle_classes = [AnonRateThrottle, UserRateThrottle, UserOrAnonScopedRateThrottle]
    create_success_message = "回复创建成功"
    update_success_message = "回复更新成功"
    destroy_success_message = "回复删除成功"

    def get_throttles(self):
        """写入操作应用 write 限流范围"""
        if self.action in ("create", "update", "partial_update", "destroy"):
            self.throttle_scope = "write"
        else:
            self.throttle_scope = None
        return super().get_throttles()

    def get_queryset(self):
        """构建评论查询集，支持按帖子过滤及预取回复"""
        queryset = Comment.objects.select_related(
            "post", "author", "parent", "quote", "quote__author"
        )
        if self.action in ("list", "retrieve"):
            queryset = queryset.prefetch_related(
                Prefetch(
                    "replies",
                    queryset=Comment.objects.select_related(
                        "author", "quote", "quote__author"
                    ).order_by("created_at"),
                )
            )
        post_pk = self.kwargs.get("post_pk") or self.request.query_params.get("post")
        if post_pk:
            queryset = queryset.filter(post_id=post_pk)
        return queryset

    def get_serializer_context(self):
        """将关联帖子加入序列化器上下文"""
        context = super().get_serializer_context()
        post_pk = self.kwargs.get("post_pk")
        if post_pk:
            context["post"] = get_object_or_404(Post, pk=post_pk, is_draft=False)
        return context

    def perform_create(self, serializer):
        """创建评论时校验帖子可评论性并设置作者"""
        post = serializer.context.get("post") or serializer.validated_data.get("post")
        self._enforce_commentable_post(post)
        if post is not None:
            serializer.save(author=self.request.user, post=post)
            return
        serializer.save(author=self.request.user)

    def _enforce_commentable_post(self, post):
        """禁止回复未公开的草稿帖子"""
        if post is not None and post.is_draft and post.author_id != self.request.user.id:
            raise PermissionDenied("不能回复未公开的草稿")
