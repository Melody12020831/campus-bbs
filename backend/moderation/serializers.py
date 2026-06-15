"""
moderation 序列化器定义。

提供管理后台 API 使用的请求参数校验和响应格式化。
"""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import BanRecord
from interactions.models import Report
from moderation.models import AuditLog
from posts.models import Comment, Post

User = get_user_model()


class AdminUserListSerializer(serializers.ModelSerializer):
    """管理员视角的用户列表序列化器"""

    ban_count = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = User
        fields = (
            "id",
            "username",
            "student_id",
            "nickname",
            "email",
            "department",
            "enrollment_year",
            "role",
            "is_active",
            "date_joined",
            "ban_count",
        )

    def get_ban_count(self, obj):
        """获取该用户的封禁记录总数"""
        return obj.ban_records.count()


class ChangeRoleSerializer(serializers.Serializer):
    """变更用户角色的请求参数校验"""

    role = serializers.ChoiceField(
        choices=["user", "moderator", "admin"],
        help_text="目标角色：user（普通用户）/ moderator（版主）/ admin（管理员）",
    )


class AdminBanSerializer(serializers.Serializer):
    """封禁用户的请求参数校验"""

    reason = serializers.CharField(required=True, help_text="封禁原因")
    expires_at = serializers.DateTimeField(required=True, help_text="封禁过期时间")


class AdminBanRecordSerializer(serializers.ModelSerializer):
    """封禁记录的序列化器（管理员视角）"""

    user = AdminUserListSerializer(read_only=True)
    moderator = AdminUserListSerializer(read_only=True)

    class Meta:
        """序列化器元数据"""
        model = BanRecord
        fields = (
            "id",
            "user",
            "moderator",
            "reason",
            "expires_at",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "user", "moderator", "created_at")


class AdminPostListSerializer(serializers.ModelSerializer):
    """管理员视角的帖子列表序列化器"""

    author = serializers.SerializerMethodField()
    board_name = serializers.CharField(source="board.name", read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = Post
        fields = (
            "id",
            "title",
            "author",
            "board",
            "board_name",
            "is_pinned",
            "is_featured",
            "is_draft",
            "is_anonymous",
            "view_count",
            "comment_count",
            "created_at",
            "updated_at",
        )

    def get_author(self, obj):
        """获取作者信息"""
        if obj.author:
            return {"id": obj.author.id, "username": obj.author.username}
        return None

    def get_comment_count(self, obj):
        """获取评论总数"""
        return obj.comments.count()


class AdminCommentListSerializer(serializers.ModelSerializer):
    """管理员视角的回帖列表序列化器"""

    author = serializers.SerializerMethodField()
    post_title = serializers.CharField(source="post.title", read_only=True)

    class Meta:
        """序列化器元数据"""
        model = Comment
        fields = (
            "id",
            "post",
            "post_title",
            "author",
            "body",
            "is_anonymous",
            "created_at",
        )

    def get_author(self, obj):
        """获取作者信息"""
        if obj.author:
            return {"id": obj.author.id, "username": obj.author.username}
        return None


class TogglePinSerializer(serializers.Serializer):
    """置顶/取消置顶的请求参数校验"""

    is_pinned = serializers.BooleanField(required=True)


class ToggleFeatureSerializer(serializers.Serializer):
    """加精/取消加精的请求参数校验"""

    is_featured = serializers.BooleanField(required=True)


class AssignModeratorSerializer(serializers.Serializer):
    """任命/撤换版主的请求参数校验"""

    moderator_id = serializers.IntegerField(
        required=False, allow_null=True, help_text="版主用户 ID，不传或 null 则撤换版主"
    )


class AdminReportSerializer(serializers.ModelSerializer):
    """举报记录序列化器（管理员视角）"""

    reporter_name = serializers.SerializerMethodField()
    post_title = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = Report
        fields = (
            "id",
            "reporter",
            "reporter_name",
            "post",
            "post_title",
            "comment",
            "reason",
            "status",
            "created_at",
        )
        read_only_fields = ("id", "reporter", "created_at")

    def get_reporter_name(self, obj):
        """获取举报人用户名"""
        return obj.reporter.username if obj.reporter else None

    def get_post_title(self, obj):
        """获取被举报帖子标题"""
        return obj.post.title if obj.post else None


class AdminReportUpdateSerializer(serializers.Serializer):
    """处理举报的请求参数校验"""

    ACTION_CHOICES = ["mark_only", "delete_post", "delete_comment"]

    status = serializers.ChoiceField(
        choices=["resolved", "dismissed"],
        help_text="处理结果：resolved（已处理）/ dismissed（已驳回）",
    )
    action = serializers.ChoiceField(
        choices=ACTION_CHOICES,
        required=False,
        default="mark_only",
        help_text="处理动作：mark_only/delete_post/delete_comment",
    )
    resolution_note = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=500,
        help_text="处理说明或驳回理由",
    )

    def validate(self, attrs):
        """校验驳回时不能执行内容处理动作"""
        if attrs["status"] == "dismissed" and attrs.get("action") != "mark_only":
            raise serializers.ValidationError("驳回举报时不能执行内容处理动作")
        return attrs


class AuditLogListSerializer(serializers.ModelSerializer):
    """审计日志列表序列化器"""

    operator_name = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = AuditLog
        fields = (
            "id",
            "operator",
            "operator_name",
            "action",
            "target_type",
            "target_id",
            "detail",
            "created_at",
        )
        read_only_fields = fields

    def get_operator_name(self, obj):
        """获取操作人用户名"""
        if obj.operator:
            return obj.operator.username
        return "系统"
