"""
moderation 序列化器定义。

提供管理后台 API 使用的请求参数校验和响应格式化。
"""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import BanRecord
from interactions.models import Report
from moderation.models import AuditLog
from posts.models import Board, Comment, Post

User = get_user_model()


class AdminUserListSerializer(serializers.ModelSerializer):
    """
    管理员视角的用户列表序列化器。

    字段说明：
        id: 用户 ID
        username: 用户名
        student_id: 学号
        nickname: 昵称
        email: 邮箱
        department: 院系
        enrollment_year: 入学年份
        role: 角色（user / moderator / admin）
        is_active: 账号是否激活（封禁时设为 False）
        date_joined: 注册时间
        ban_count: 累计封禁次数
    """
    ban_count = serializers.SerializerMethodField()

    class Meta:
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
        """
        计算该用户的封禁记录总数。

        参数:
            obj: User 实例
        返回:
            int: 封禁记录条数
        """
        return obj.ban_records.count()


class ChangeRoleSerializer(serializers.Serializer):
    """
    变更用户角色的请求参数校验。

    字段说明：
        role: 目标角色，必须是 'user'、'moderator'、'admin' 之一
    """
    role = serializers.ChoiceField(
        choices=["user", "moderator", "admin"],
        help_text="目标角色：user（普通用户）/ moderator（版主）/ admin（管理员）",
    )


class AdminBanSerializer(serializers.Serializer):
    """
    封禁用户的请求参数校验。

    字段说明：
        reason: 封禁原因
        expires_at: 封禁过期时间（ISO 8601 格式，如 "2026-12-31T23:59:59Z"）
    """
    reason = serializers.CharField(required=True, help_text="封禁原因")
    expires_at = serializers.DateTimeField(required=True, help_text="封禁过期时间")


class AdminBanRecordSerializer(serializers.ModelSerializer):
    """
    封禁记录的序列化器（管理员视角）。

    字段说明：
        id: 记录 ID
        user: 被封禁用户的信息
        moderator: 执行封禁的管理员信息
        reason: 封禁原因
        expires_at: 过期时间
        is_active: 是否生效
        created_at: 创建时间
    """
    user = AdminUserListSerializer(read_only=True)
    moderator = AdminUserListSerializer(read_only=True)

    class Meta:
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
    """
    管理员视角的帖子列表序列化器。

    显示所有帖子（含草稿），包含作者和板块信息。

    字段说明：
        id: 帖子 ID
        title: 标题
        author: 作者信息
        board: 板块信息
        is_pinned: 是否置顶
        is_featured: 是否加精
        is_draft: 是否草稿
        is_anonymous: 是否匿名
        view_count: 浏览量
        comment_count: 回帖数
        created_at: 创建时间
        updated_at: 更新时间
    """
    author = serializers.SerializerMethodField()
    board_name = serializers.CharField(source="board.name", read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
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
        if obj.author:
            return {"id": obj.author.id, "username": obj.author.username}
        return None

    def get_comment_count(self, obj):
        annotated_count = getattr(obj, "comment_count_value", None)
        if annotated_count is not None:
            return annotated_count
        return obj.comments.count()


class AdminCommentListSerializer(serializers.ModelSerializer):
    """
    管理员视角的回帖列表序列化器。

    字段说明：
        id: 回帖 ID
        post: 所属帖子 ID
        author: 作者信息
        body: 回帖内容
        is_anonymous: 是否匿名
        created_at: 创建时间
    """
    author = serializers.SerializerMethodField()
    post_title = serializers.CharField(source="post.title", read_only=True)

    class Meta:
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
        if obj.author:
            return {"id": obj.author.id, "username": obj.author.username}
        return None


class TogglePinSerializer(serializers.Serializer):
    """
    置顶/取消置顶的请求参数校验。

    字段说明：
        is_pinned: true=置顶，false=取消置顶
    """
    is_pinned = serializers.BooleanField(required=True)


class ToggleFeatureSerializer(serializers.Serializer):
    """
    加精/取消加精的请求参数校验。

    字段说明：
        is_featured: true=加精，false=取消加精
    """
    is_featured = serializers.BooleanField(required=True)


class AssignModeratorSerializer(serializers.Serializer):
    """
    任命/撤换版主的请求参数校验。

    字段说明：
        moderator_id: 版主用户 ID，设为 null 则撤换版主
    """
    moderator_id = serializers.IntegerField(required=False, allow_null=True, help_text="版主用户 ID，不传或 null 则撤换版主")


class AdminReportSerializer(serializers.ModelSerializer):
    """
    举报记录序列化器（管理员视角）。

    字段说明：
        id: 举报 ID
        reporter: 举报人信息
        post: 被举报帖子 ID
        comment: 被举报回帖 ID
        reason: 举报原因
        status: 处理状态
        created_at: 举报时间
    """
    reporter_name = serializers.SerializerMethodField()
    post_title = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = (
            "id", "reporter", "reporter_name",
            "post", "post_title", "comment",
            "reason", "status", "created_at",
        )
        read_only_fields = ("id", "reporter", "created_at")

    def get_reporter_name(self, obj):
        return obj.reporter.username if obj.reporter else None

    def get_post_title(self, obj):
        return obj.post.title if obj.post else None


class AdminReportUpdateSerializer(serializers.Serializer):
    """
    处理举报的请求参数校验。

    字段说明：
        status: 目标状态，"resolved"=已处理，"dismissed"=已驳回
    """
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
        if attrs["status"] == "dismissed" and attrs.get("action") != "mark_only":
            raise serializers.ValidationError("驳回举报时不能执行内容处理动作")
        return attrs


class AuditLogListSerializer(serializers.ModelSerializer):
    """
    审计日志列表序列化器。

    字段说明：
        id: 日志 ID
        operator: 操作人信息
        action: 操作类型
        target_type: 对象类型
        target_id: 对象 ID
        detail: 操作详情
        created_at: 操作时间
    """
    operator_name = serializers.SerializerMethodField()

    class Meta:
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
        if obj.operator:
            return obj.operator.username
        return "系统"
