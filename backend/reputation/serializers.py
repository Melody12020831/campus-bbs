from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import PointRule, PointTransaction, UserLevel

User = get_user_model()


class PointTransactionSerializer(serializers.ModelSerializer):
    """积分流水序列化器"""

    class Meta:
        """序列化器元数据"""
        model = PointTransaction
        fields = ("id", "user", "amount", "reason", "post", "comment", "metadata", "created_at")
        read_only_fields = ("id", "user", "created_at")


class LeaderboardSerializer(serializers.Serializer):
    """排行榜序列化器"""
    user_id = serializers.IntegerField()
    username = serializers.CharField()
    points = serializers.IntegerField()


class UserLevelSerializer(serializers.ModelSerializer):
    """用户等级序列化器"""

    class Meta:
        """序列化器元数据"""
        model = UserLevel
        fields = ("id", "name", "min_points", "title", "privileges")


class PointRuleSerializer(serializers.ModelSerializer):
    """积分规则序列化器"""

    class Meta:
        """序列化器元数据"""
        model = PointRule
        fields = ("id", "action", "points", "description", "enabled")
        read_only_fields = ("id",)
