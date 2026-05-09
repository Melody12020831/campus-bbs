"""
moderation 序列化器定义。

提供管理后台 API 使用的请求参数校验和响应格式化。
"""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import BanRecord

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
