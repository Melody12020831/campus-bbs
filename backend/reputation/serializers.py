from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import PointTransaction, UserLevel, PointRule

User = get_user_model()


class PointTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PointTransaction
        fields = ("id", "user", "amount", "reason", "post", "comment", "metadata", "created_at")
        read_only_fields = ("id", "user", "created_at")


class LeaderboardSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    username = serializers.CharField()
    points = serializers.IntegerField()


class UserLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserLevel
        fields = ("id", "name", "min_points", "title", "privileges")


class PointRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PointRule
        fields = ("id", "action", "points", "description", "enabled")
        read_only_fields = ("id",)
