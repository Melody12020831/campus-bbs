from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from posts.models import Comment, Post

from .models import Favorite, Like


class LikeSerializer(serializers.Serializer):
    """点赞请求序列化器"""

    target_type = serializers.ChoiceField(choices=["post", "comment"])
    target_id = serializers.IntegerField()

    def validate(self, attrs):
        target_type = attrs["target_type"]
        target_id = attrs["target_id"]

        if target_type == "post":
            model_class = Post
        else:
            model_class = Comment

        if not model_class.objects.filter(pk=target_id).exists():
            raise serializers.ValidationError({"target_id": "目标对象不存在"})

        attrs["content_type"] = ContentType.objects.get_for_model(model_class)
        return attrs


class LikeStatusSerializer(serializers.Serializer):
    """点赞状态响应"""

    liked = serializers.BooleanField()
    like_count = serializers.IntegerField()


class FavoriteSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source="post.title", read_only=True)

    class Meta:
        model = Favorite
        fields = ("id", "post", "post_title", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_post(self, value):
        if value.is_draft:
            raise serializers.ValidationError("不能收藏草稿帖子")
        return value