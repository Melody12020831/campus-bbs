"""补充测试：提高 discovery 模块覆盖率达到 80% 以上"""
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from django.apps import apps
from django.core.cache import cache
from django.utils import timezone

from discovery.utils import (
    HOT_POSTS_CACHE_KEY,
    apply_author_filter,
    apply_board_or_category_filter,
    apply_relation_filter,
    apply_search_backend,
    apply_time_filters,
    concrete_field_names,
    field_matches,
    find_reverse_relation,
    get_model_or_none,
    get_post_model,
    has_concrete_field,
    hot_score,
    model_field_names,
    parse_datetime_bound,
    post_matches,
    public_posts_queryset,
    relation_payload,
    require_post_fields,
    search_score,
    serialize_post,
)


class TestGetPostModel:
    """测试 get_post_model 和相关辅助函数"""

    def test_get_model_or_none_returns_model_when_exists(self):
        model = get_model_or_none("posts", "Post")
        assert model is not None

    def test_get_model_or_none_returns_none_when_not_exists(self):
        model = get_model_or_none("nonexistent", "Model")
        assert model is None


class TestModelFieldHelpers:
    """测试模型字段辅助函数"""

    def test_model_field_names(self):
        names = model_field_names(apps.get_model("posts", "Post"))
        assert "title" in names
        assert "body" in names

    def test_concrete_field_names(self):
        names = concrete_field_names(apps.get_model("posts", "Post"))
        assert "title" in names
        assert "body" in names

    def test_has_concrete_field(self):
        model = apps.get_model("posts", "Post")
        assert has_concrete_field(model, "title") is True
        assert has_concrete_field(model, "nonexistent") is False


class TestHotScoreTimezone:
    """测试 hot_score 函数的时区处理"""

    def test_hot_score_with_naive_datetime_when_now_aware(self):
        naive_time = datetime(2024, 1, 1, 12, 0, 0)
        aware_now = timezone.make_aware(datetime(2024, 1, 1, 18, 0, 0))

        score = hot_score(
            like_count=10,
            comment_count=5,
            view_count=100,
            created_at=naive_time,
            now=aware_now,
        )

        assert isinstance(score, float)
        assert score > 0

    def test_hot_score_with_none_created_at(self):
        now = timezone.now()
        score = hot_score(
            like_count=10,
            comment_count=5,
            view_count=100,
            created_at=None,
            now=now,
        )
        assert isinstance(score, float)


class TestRelationPayload:
    """测试 relation_payload 函数"""

    def test_relation_payload_with_name(self):
        obj = SimpleNamespace(category=SimpleNamespace(id=1, name="Test Category", slug="test-cat"))
        result = relation_payload(obj, "category")
        assert result["id"] == 1
        assert result["name"] == "Test Category"

    def test_relation_payload_with_username(self):
        obj = SimpleNamespace(author=SimpleNamespace(id=1, username="testuser", nickname="T"))
        result = relation_payload(obj, "author")
        assert result["username"] == "testuser"

    def test_relation_payload_returns_none_when_missing(self):
        obj = SimpleNamespace()
        result = relation_payload(obj, "nonexistent")
        assert result is None


class TestSerializePostDetailed:
    """详细测试 serialize_post 函数"""

    def test_serialize_post_with_category(self):
        post = SimpleNamespace(
            id=1,
            title="Test",
            body="Body",
            author=None,
            is_anonymous=False,
            created_at=timezone.now(),
            category=SimpleNamespace(id=1, name="Category", slug="cat"),
            view_count=10,
            like_count=5,
            comment_count=3,
        )
        data = serialize_post(post)
        assert "category" in data
        assert data["category"]["name"] == "Category"

    def test_serialize_post_with_board(self):
        post = SimpleNamespace(
            id=1,
            title="Test",
            body="Body",
            author=None,
            is_anonymous=False,
            created_at=timezone.now(),
            board=SimpleNamespace(id=1, name="Board", slug="board"),
            view_count=10,
            like_count=5,
            comment_count=3,
        )
        data = serialize_post(post)
        assert "board" in data
        assert data["board"]["name"] == "Board"

    def test_serialize_post_with_rank_and_matches(self):
        post = SimpleNamespace(
            id=1,
            title="Campus Life",
            body="Living on campus",
            author=None,
            is_anonymous=False,
            created_at=timezone.now(),
        )
        data = serialize_post(post, include_rank=True, query="campus")
        assert "rank" in data
        assert "matches" in data
        assert len(data["matches"]) == 2


class TestApplyBoardOrCategoryFilterDetailed:
    """详细测试 apply_board_or_category_filter 函数"""

    def test_filter_raises_when_field_not_available(self):
        mock_qs = MagicMock()
        mock_model = MagicMock()

        with patch("discovery.utils.model_field_names", return_value=set()):
            with patch("discovery.utils.concrete_field_names", return_value={"title"}):
                from discovery.utils import DiscoveryDependencyUnavailable
                with pytest.raises(DiscoveryDependencyUnavailable):
                    apply_board_or_category_filter(mock_qs, {"board": "test"}, mock_model)


class TestApplyRelationFilter:
    """测试 apply_relation_filter 函数"""

    def test_filter_by_id(self):
        mock_qs = MagicMock()
        mock_related_model = MagicMock()
        type(mock_related_model._meta).concrete_fields = property(lambda self: ["id", "name"])
        mock_field = MagicMock()
        mock_field.remote_field.model = mock_related_model

        mock_qs.model._meta.get_field.return_value = mock_field

        result = apply_relation_filter(mock_qs, "board", "123", force_id=True)
        assert result is not None


class TestApplyAuthorFilterDetailed:
    """详细测试 apply_author_filter 函数"""

    def test_filter_raises_when_author_not_available(self):
        mock_qs = MagicMock()
        mock_model = MagicMock()

        with patch("discovery.utils.model_field_names", return_value=set()):
            from discovery.utils import DiscoveryDependencyUnavailable
            with pytest.raises(DiscoveryDependencyUnavailable):
                apply_author_filter(mock_qs, {"author": "testuser"}, mock_model)


class TestParseDatetimeBoundDetailed:
    """详细测试 parse_datetime_bound 函数"""

    def test_parse_datetime_with_datetime_string(self):
        result = parse_datetime_bound("2024-06-01 10:30:00")
        assert result is not None

    def test_parse_datetime_with_date_string(self):
        result = parse_datetime_bound("2024-06-01")
        assert result is not None
        assert result.hour == 0
        assert result.minute == 0

    def test_parse_datetime_raises_for_invalid(self):
        with pytest.raises(ValueError):
            parse_datetime_bound("not-a-valid-date")


class TestApplyTimeFiltersDetailed:
    """详细测试 apply_time_filters 函数"""

    def test_filter_with_created_after(self):
        mock_qs = MagicMock()
        mock_model = MagicMock()

        with patch("discovery.utils.concrete_field_names", return_value=["created_at", "title"]):
            apply_time_filters(mock_qs, {"created_after": "2024-01-01"}, mock_model)

    def test_filter_raises_when_created_at_not_available(self):
        mock_qs = MagicMock()
        mock_model = MagicMock()

        with patch("discovery.utils.concrete_field_names", return_value=["title"]):
            from discovery.utils import DiscoveryDependencyUnavailable
            with pytest.raises(DiscoveryDependencyUnavailable):
                apply_time_filters(mock_qs, {"created_after": "2024-01-01"}, mock_model)


class TestApplySearchBackend:
    """测试 apply_search_backend 函数"""

    def test_apply_search_backend_with_sqlite(self):
        mock_qs = MagicMock()
        mock_model = MagicMock()

        with patch("discovery.utils.concrete_field_names", return_value=["title", "body"]):
            with patch("discovery.utils.connection.vendor", "sqlite"):
                apply_search_backend(mock_qs, "test", mock_model)
                mock_qs.filter.assert_called_once()


class TestSearchScoreDetailed:
    """详细测试 search_score 函数"""

    def test_search_score_empty_title_and_body(self):
        post = SimpleNamespace(title="", body="")
        score = search_score(post, "test")
        assert score == 0.0

    def test_search_score_mixed_case_match(self):
        post = SimpleNamespace(title="CAMPUS", body="campus")
        score = search_score(post, "campus")
        assert score == 3.0


class TestPostMatchesDetailed:
    """详细测试 post_matches 函数"""

    def test_post_matches_none_values(self):
        post = SimpleNamespace(title=None, body=None)
        matches = post_matches(post, "test")
        assert matches == []

    def test_post_matches_empty_text(self):
        post = SimpleNamespace(title="", body="")
        matches = post_matches(post, "test")
        assert matches == []


class TestFieldMatchesDetailed:
    """详细测试 field_matches 函数"""

    def test_field_matches_with_context_trimming(self):
        text = "A" * 100 + "CAMPUS" + "B" * 100
        matches = field_matches(text, "CAMPUS", "title", context=10)

        assert len(matches) == 1


class TestHotPostsViewCache:
    """测试 HotPostsView 的缓存行为"""

    @pytest.mark.django_db
    def test_hot_posts_view_returns_cached_data(self, api_client):
        cache.delete(HOT_POSTS_CACHE_KEY)
        first_response = api_client.get("/api/discovery/hot/")
        assert first_response.status_code == 200

        cached_data = cache.get(HOT_POSTS_CACHE_KEY)
        assert cached_data is not None


class TestSearchViewDetailed:
    """详细测试 SearchView"""

    @pytest.mark.django_db
    def test_search_with_pagination(self, api_client):
        response = api_client.get("/api/discovery/search/", {"q": "test"})
        assert response.status_code == 200

    @pytest.mark.django_db
    def test_search_with_board_filter(self, api_client):
        response = api_client.get("/api/discovery/search/", {"q": "test", "board": "campus-life"})
        assert response.status_code == 200

    @pytest.mark.django_db
    def test_search_with_time_range(self, api_client):
        response = api_client.get(
            "/api/discovery/search/",
            {"q": "test", "created_after": "2024-01-01", "created_before": "2024-12-31"},
        )
        assert response.status_code == 200


class TestFindReverseRelationDetailed:
    """测试 find_reverse_relation 函数"""

    def test_find_reverse_relation_no_match(self):
        mock_model = MagicMock()
        mock_model._meta.get_fields.return_value = []

        result = find_reverse_relation(mock_model, {"Like"}, {"likes"})
        assert result is None