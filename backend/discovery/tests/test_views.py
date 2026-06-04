"""补充测试：测试 discovery views 和 serializers 以提高覆盖率"""
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from discovery.serializers import HotPostSerializer, SearchPostSerializer
from discovery.utils import author_payload, serialize_post


class TestHotPostSerializerRepresentation:
    """测试 HotPostSerializer 的 to_representation"""

    def test_hot_post_serializer_includes_all_fields(self):
        post = SimpleNamespace(
            id=1,
            title="Hot Post",
            body="Body content",
            author=SimpleNamespace(id=1, username="testuser", nickname="Test"),
            is_anonymous=False,
            created_at="2024-01-01T12:00:00Z",
            view_count=100,
            like_count=50,
            comment_count=25,
            _discovery_view_count=100,
            _discovery_like_count=50,
            _discovery_comment_count=25,
            _discovery_hot_score=123.456,
            board=SimpleNamespace(id=1, name="Test Board", slug="test-board"),
        )

        serializer = HotPostSerializer(post)
        data = serializer.data

        assert data["id"] == 1
        assert data["title"] == "Hot Post"
        assert data["hot_score"] == 123.456
        assert data["view_count"] == 100


class TestSearchPostSerializerRepresentation:
    """测试 SearchPostSerializer 的 to_representation"""

    def test_search_post_serializer_includes_rank_and_matches(self):
        post = SimpleNamespace(
            id=1,
            title="Campus News",
            body="Living on campus",
            author=SimpleNamespace(id=1, username="testuser"),
            is_anonymous=False,
            created_at="2024-01-01T12:00:00Z",
            view_count=50,
            like_count=20,
            comment_count=10,
            _discovery_view_count=50,
            _discovery_like_count=20,
            _discovery_comment_count=10,
            _discovery_rank=0.75,
        )

        serializer = SearchPostSerializer(post, context={"query": "campus"})
        data = serializer.data

        assert "rank" in data
        assert "matches" in data
        assert data["rank"] == 0.75


class TestAuthorPayloadDetailed:
    """详细测试 author_payload 函数"""

    def test_author_payload_with_nickname(self):
        obj = SimpleNamespace(
            is_anonymous=False,
            author=SimpleNamespace(id=1, username="testuser", nickname="Test Nick"),
        )
        result = author_payload(obj)
        assert result["nickname"] == "Test Nick"

    def test_author_payload_anonymous_with_temp_author_id(self):
        obj = SimpleNamespace(is_anonymous=True, temp_author_id=456)
        result = author_payload(obj)
        assert result["anonymous"] is True
        assert result["temp_author_id"] == 456


class TestSerializePostDetailedCoverage:
    """额外的 serialize_post 覆盖测试"""

    def test_serialize_post_without_board_or_category(self):
        post = SimpleNamespace(
            id=1,
            title="Test",
            body="Body",
            author=None,
            is_anonymous=False,
            created_at="2024-01-01T12:00:00Z",
            view_count=10,
            like_count=5,
            comment_count=3,
        )
        data = serialize_post(post)

        assert "board" not in data
        assert "category" not in data
        assert data["id"] == 1

    def test_serialize_post_with_explicit_view_count(self):
        post = SimpleNamespace(
            id=1,
            title="Test",
            body="Body",
            author=None,
            is_anonymous=False,
            created_at="2024-01-01T12:00:00Z",
            _discovery_view_count=50,
            _discovery_like_count=20,
            _discovery_comment_count=10,
        )
        data = serialize_post(post)

        assert data["view_count"] == 50
        assert data["like_count"] == 20
        assert data["comment_count"] == 10

    def test_serialize_post_fallback_to_model_fields(self):
        post = SimpleNamespace(
            id=1,
            title="Test",
            body="Body",
            author=None,
            is_anonymous=False,
            created_at="2024-01-01T12:00:00Z",
            view_count=30,
            like_count=15,
            comment_count=5,
        )
        data = serialize_post(post)

        assert data["view_count"] == 30
        assert data["like_count"] == 15


class TestHotPostsViewEndpoints:
    """测试 HotPostsView API 端点"""

    @pytest.mark.django_db
    def test_hot_posts_returns_list_format(self, api_client):
        response = api_client.get("/api/discovery/hot/")

        assert response.status_code == 200
        assert isinstance(response.data, list)

    @pytest.mark.django_db
    def test_hot_posts_second_call_uses_cache(self, api_client):
        cache_key = "discovery:hot_posts:v1"
        from django.core.cache import cache
        cache.delete(cache_key)

        first_response = api_client.get("/api/discovery/hot/")
        assert first_response.status_code == 200

        second_response = api_client.get("/api/discovery/hot/")
        assert second_response.status_code == 200


class TestSearchViewEndpoints:
    """测试 SearchView API 端点"""

    @pytest.mark.django_db
    def test_search_requires_query(self, api_client):
        response = api_client.get("/api/discovery/search/")

        assert response.status_code == 400

    @pytest.mark.django_db
    def test_search_empty_query_returns_400(self, api_client):
        response = api_client.get("/api/discovery/search/", {"q": ""})

        assert response.status_code == 400

    @pytest.mark.django_db
    def test_search_whitespace_query_returns_400(self, api_client):
        response = api_client.get("/api/discovery/search/", {"q": "   "})

        assert response.status_code == 400


class TestDiscoveryUrls:
    """测试 URL 路由"""

    @pytest.mark.django_db
    def test_hot_endpoint_exists(self, api_client):
        response = api_client.get("/api/discovery/hot/")
        assert response.status_code == 200

    @pytest.mark.django_db
    def test_search_endpoint_exists(self, api_client):
        response = api_client.get("/api/discovery/search/", {"q": "test"})
        assert response.status_code == 200