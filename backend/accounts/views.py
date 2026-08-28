from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import permissions, status, views
from rest_framework.pagination import PageNumberPagination
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, UserRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

from campus_bbs.throttling import UserOrAnonScopedRateThrottle
from campus_bbs.utils import format_response

from .serializers import (
    ChangePasswordSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterView(views.APIView):
    """用户注册"""

    permission_classes = [permissions.AllowAny]
    throttle_classes = [AnonRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """处理用户注册请求"""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return format_response(
                data=UserSerializer(user).data, message="注册成功", status=status.HTTP_201_CREATED
            )
        return format_response(
            code=1001,
            message="参数错误",
            data=serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    自定义登录：
    1. 增加限流（防止暴力破解）
    2. 返回统一格式
    """

    throttle_scope = "login"
    throttle_classes = [ScopedRateThrottle]

    def post(self, request, *args, **kwargs):
        """处理登录请求，返回 JWT token"""
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            return format_response(data=serializer.validated_data, message="登录成功")
        except Exception:
            return format_response(
                code=2001, message="账号或密码错误", status=status.HTTP_401_UNAUTHORIZED
            )


class ProfileView(views.APIView):
    """个人资料查看与更新"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]

    def get_throttles(self):
        """写入操作应用 write 限流范围"""
        self.throttle_scope = "write" if self.request.method in {"PUT", "PATCH"} else None
        return super().get_throttles()

    def get(self, request):
        """获取当前用户个人资料"""
        serializer = UserSerializer(request.user)
        return format_response(data=serializer.data)

    def put(self, request):
        """更新当前用户个人资料（允许部分更新）"""
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return format_response(data=serializer.data, message="资料更新成功")
        return format_response(code=1001, data=serializer.errors, message="更新失败")


class ChangePasswordView(views.APIView):
    """修改密码"""

    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [UserRateThrottle, UserOrAnonScopedRateThrottle]
    throttle_scope = "write"

    def post(self, request):
        """处理修改密码请求"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            # 校验旧密码是否正确
            if not user.check_password(serializer.validated_data.get("old_password")):
                return format_response(
                    code=2002, message="旧密码错误", status=status.HTTP_400_BAD_REQUEST
                )

            # 设置新密码并保存
            user.set_password(serializer.validated_data.get("new_password"))
            user.save()
            return format_response(message="密码修改成功")
        return format_response(code=1001, data=serializer.errors, message="参数校验失败")





class UserDetailView(views.APIView):
    """用户详情"""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, user_id=None, pk=None):
        """获取指定用户的详情信息"""
        lookup_id = user_id or pk
        try:
            user = User.objects.annotate(
                post_count=Count("posts", distinct=True),
                comment_count=Count("comments", distinct=True),
            ).get(id=lookup_id)
        except User.DoesNotExist:
            return format_response(
                code=3001, message="用户不存在", status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserSerializer(user)
        data = serializer.data
        # 补充额外字段
        data["created_at"] = user.date_joined.isoformat() if hasattr(user, "date_joined") else None
        data["post_count"] = user.posts.count() if hasattr(user, "posts") else 0
        data["comment_count"] = user.comments.count() if hasattr(user, "comments") else 0
        return format_response(data=data)


class StandardPageNumberPagination(PageNumberPagination):
    """标准分页器，默认每页 20 条"""
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class UserPostsView(views.APIView):
    """用户帖子列表"""

    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPageNumberPagination

    def get(self, request, user_id):
        """获取指定用户的帖子列表"""
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return format_response(
                code=3001, message="用户不存在", status=status.HTTP_404_NOT_FOUND
            )

        if not hasattr(user, "posts"):
            return format_response(data=[])

        posts = user.posts.all().order_by("-created_at")
        results = []
        for post in posts:
            if post.is_anonymous:
                author_data = {
                    "anonymous": True,
                    "temp_author_id": getattr(post, "temp_author_id", None),
                }
            elif post.author is None:
                author_data = None
            else:
                author_data = {
                    "id": post.author.id,
                    "username": post.author.username,
                    "nickname": getattr(post.author, "nickname", None),
                }

            results.append(
                {
                    "id": post.id,
                    "title": post.title,
                    "author": author_data,
                    "is_anonymous": post.is_anonymous,
                    "temp_author_id": getattr(post, "temp_author_id", None),
                    "created_at": post.created_at.isoformat(),
                    "view_count": post.view_count,
                    "comment_count": post.comments.count(),
                    "board": {"id": post.board.id, "slug": post.board.slug, "name": post.board.name}
                    if post.board
                    else None,
                }
            )
        return format_response(data=results)
