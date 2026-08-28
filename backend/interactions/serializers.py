from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from posts.models import Comment, Post

from .models import Favorite, Notification, Report

User = get_user_model()


class LikeSerializer(serializers.Serializer):
    """点赞请求序列化器"""

    target_type = serializers.ChoiceField(choices=["post", "comment"])
    target_id = serializers.IntegerField()

    def validate(self, attrs):
        """校验点赞目标是否存在并获取 content_type"""
        target_type = attrs["target_type"]
        target_id = attrs["target_id"]

        model_class = Post if target_type == "post" else Comment

        if not model_class.objects.filter(pk=target_id).exists():
            raise serializers.ValidationError({"target_id": "目标对象不存在"})

        attrs["content_type"] = ContentType.objects.get_for_model(model_class)
        return attrs


class LikeStatusSerializer(serializers.Serializer):
    """点赞状态响应"""

    liked = serializers.BooleanField()
    like_count = serializers.IntegerField()


class FavoriteSerializer(serializers.ModelSerializer):
    """收藏序列化器，含帖子标题"""
    post_title = serializers.CharField(source="post.title", read_only=True)

    class Meta:
        """序列化器元数据"""
        model = Favorite
        fields = ("id", "post", "post_title", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_post(self, value):
        """校验不能收藏草稿帖子"""
        if value.is_draft:
            raise serializers.ValidationError("不能收藏草稿帖子")
        return value


class FollowSerializer(serializers.Serializer):
    """关注请求序列化器"""

    user_id = serializers.IntegerField()

    def validate_user_id(self, value):
        """校验被关注的用户是否存在"""
        if not User.objects.filter(pk=value).exists():
            raise serializers.ValidationError("用户不存在")
        return value

    def validate(self, attrs):
        """校验不能关注自己"""
        request = self.context.get("request")
        if request and attrs["user_id"] == request.user.id:
            raise serializers.ValidationError({"user_id": "不能关注自己"})
        return attrs


class FollowUserSerializer(serializers.ModelSerializer):
    """关注列表中的用户信息"""

    id = serializers.IntegerField(source="pk")
    username = serializers.CharField()
    nickname = serializers.CharField()

    class Meta:
        """序列化器元数据"""
        model = User
        fields = ("id", "username", "nickname")
        read_only_fields = fields


class ReportSerializer(serializers.ModelSerializer):
    """举报序列化器"""

    class Meta:
        """序列化器元数据"""
        model = Report
        fields = ("id", "post", "comment", "reason", "status", "created_at")
        read_only_fields = ("id", "status", "created_at")

    def validate(self, attrs):
        """校验必须且只能指定帖子或评论中的一个"""
        post = attrs.get("post")
        comment = attrs.get("comment")
        if not post and not comment:
            raise serializers.ValidationError("必须指定举报的帖子或评论")
        if post and comment:
            raise serializers.ValidationError("不能同时举报帖子和评论，请分开提交")
        return attrs


class NotificationSerializer(serializers.ModelSerializer):
    """通知序列化器"""

    sender_name = serializers.SerializerMethodField()
    post_title = serializers.CharField(source="post.title", read_only=True, default=None)

    class Meta:
        """序列化器元数据"""
        model = Notification
        fields = (
            "id",
            "sender",
            "sender_name",
            "type",
            "post",
            "post_title",
            "comment",
            "is_read",
            "created_at",
        )
        read_only_fields = fields

    def get_sender_name(self, obj):
        """获取发送者名称，系统通知返回'系统'"""
        if obj.sender is None:
            return "系统"
        return obj.sender.nickname or obj.sender.username
