from rest_framework import serializers

from .utils import serialize_post


class HotPostSerializer(serializers.Serializer):
    def to_representation(self, instance):
        return serialize_post(instance, include_hot_score=True)


class SearchPostSerializer(serializers.Serializer):
    def to_representation(self, instance):
        query = self.context.get("query", "")
        return serialize_post(instance, include_rank=True, query=query)

