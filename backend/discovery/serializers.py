from rest_framework import serializers

from .utils import serialize_post


class HotPostSerializer(serializers.Serializer):
    """热点帖子序列化器"""

    def to_representation(self, instance):
        """序列化热点帖子，包含热度分数"""
        return serialize_post(instance, include_hot_score=True)


class SearchPostSerializer(serializers.Serializer):
    """搜索结果帖子序列化器"""

    def to_representation(self, instance):
        """序列化搜索结果，包含排名和匹配信息"""
        query = self.context.get("query", "")
        return serialize_post(instance, include_rank=True, query=query)
