from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.apps import apps
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from discovery.utils import HOT_POSTS_CACHE_KEY, attach_hot_scores, hot_score


def has_post_model():
    try:
        apps.get_model("posts", "Post")
    except LookupError:
        return False
    return True


def test_hot_score_uses_backend_formula():
    now = timezone.now()

    score = hot_score(
        like_count=2,
        comment_count=3,
        view_count=4,
        created_at=now - timedelta(hours=2),
        now=now,
    )

    assert score == pytest.approx((2 * 3 + 3 * 2 + 4) / ((2 + 2) ** 1.5))


def test_attach_hot_scores_sorts_descending_and_limits_are_view_responsibility():
    now = timezone.now()
    older_popular = SimpleNamespace(
        created_at=now - timedelta(hours=5),
        _discovery_like_count=10,
        _discovery_comment_count=5,
        _discovery_view_count=40,
    )
    newer_quiet = SimpleNamespace(
        created_at=now - timedelta(hours=1),
        _discovery_like_count=1,
        _discovery_comment_count=0,
        _discovery_view_count=2,
    )

    sorted_posts = attach_hot_scores([newer_quiet, older_popular], now=now)

    assert sorted_posts[0]._discovery_hot_score >= sorted_posts[1]._discovery_hot_score
    assert sorted_posts[0] is older_popular


def test_hot_dependency_missing_returns_clear_503():
    if has_post_model():
        pytest.skip("posts.Post exists; dependency-missing behavior is not applicable.")

    response = APIClient().get(reverse("discovery-hot"))

    assert response.status_code == 503
    assert "posts.Post" in response.data["detail"]


@pytest.mark.django_db
@pytest.mark.skipif(not has_post_model(), reason="M2 posts.Post is not implemented in this workspace.")
def test_hot_cache_key_exists_after_successful_request():
    cache.delete(HOT_POSTS_CACHE_KEY)

    response = APIClient().get(reverse("discovery-hot"))

    assert response.status_code == 200
    assert cache.get(HOT_POSTS_CACHE_KEY) is not None

