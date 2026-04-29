from rest_framework import serializers
from accounts.serializers import UserSerializer
from .models import Post, Category, Like


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category",
        write_only=True, required=False, allow_null=True,
    )
    like_count = serializers.IntegerField(read_only=True, default=0)
    is_liked = serializers.BooleanField(read_only=True, default=False)

    class Meta:
        model = Post
        fields = ("id", "title", "body", "author", "category", "category_id",
                  "is_anonymous", "view_count", "like_count", "is_liked",
                  "created_at", "updated_at")
        read_only_fields = ("view_count", "created_at", "updated_at")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.is_anonymous:
            data["author"] = None
        return data
