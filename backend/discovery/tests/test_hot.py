from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.apps import apps
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from discovery.utils import HOT_POSTS_CACHE_KEY, attach_hot_scores, hot_posts_cache_key, hot_score


def has_post_model():
    """检查 Post 模型是否可用"""
    try:
        apps.get_model("posts", "Post")
    except LookupError:
        return False
    return True


def get_post_models():
    """获取 Board 和 Post 模型类"""
    return apps.get_model("posts", "Board"), apps.get_model("posts", "Post")


def test_hot_score_uses_backend_formula():
    """测试热度计算公式正确性"""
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
    """测试 attach_hot_scores 按热度降序排列"""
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
    """测试依赖缺失时返回 503"""
    if has_post_model():
        pytest.skip("posts.Post exists; dependency-missing behavior is not applicable.")

    response = APIClient().get(reverse("discovery-hot"))

    assert response.status_code == 503
    assert "posts.Post" in response.data["detail"]


@pytest.mark.django_db
@pytest.mark.skipif(
    not has_post_model(), reason="M2 posts.Post is not implemented in this workspace."
)
def test_hot_cache_key_exists_after_successful_request():
    """测试成功请求后缓存键存在"""
    cache.delete(HOT_POSTS_CACHE_KEY)

    response = APIClient().get(reverse("discovery-hot"))

    assert response.status_code == 200
    assert cache.get(HOT_POSTS_CACHE_KEY) is not None


@pytest.mark.django_db
@pytest.mark.skipif(
    not has_post_model(), reason="M2 posts.Post is not implemented in this workspace."
)
def test_hot_week_period_only_returns_recent_posts(create_user):
    """测试周榜只返回一周内的帖子"""
    cache.delete(hot_posts_cache_key("week"))
    Board, Post = get_post_models()
    author = create_user(student_id="HOTW001", username="hot_week_author")
    board = Board.objects.create(name="热榜周榜", slug="hot-week")
    recent = Post.objects.create(
        title="周内热帖", body="A", author=author, board=board, view_count=1
    )
    old = Post.objects.create(
        title="周外热帖", body="B", author=author, board=board, view_count=1000
    )
    Post.objects.filter(pk=recent.pk).update(created_at=timezone.now() - timedelta(days=3))
    Post.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=8))

    response = APIClient().get(reverse("discovery-hot"), {"period": "week"})

    titles = [item["title"] for item in response.data]
    assert response.status_code == 200
    assert recent.title in titles
    assert old.title not in titles


@pytest.mark.django_db
@pytest.mark.skipif(
    not has_post_model(), reason="M2 posts.Post is not implemented in this workspace."
)
def test_hot_month_period_includes_month_posts_but_excludes_older_posts(create_user):
    """测试月榜只返回一月内的帖子"""
    cache.delete(hot_posts_cache_key("month"))
    Board, Post = get_post_models()
    author = create_user(student_id="HOTM001", username="hot_month_author")
    board = Board.objects.create(name="热榜月榜", slug="hot-month")
    month_post = Post.objects.create(
        title="月内热帖", body="A", author=author, board=board, view_count=1
    )
    older_post = Post.objects.create(
        title="月外热帖", body="B", author=author, board=board, view_count=1000
    )
    Post.objects.filter(pk=month_post.pk).update(created_at=timezone.now() - timedelta(days=20))
    Post.objects.filter(pk=older_post.pk).update(created_at=timezone.now() - timedelta(days=31))

    response = APIClient().get(reverse("discovery-hot"), {"period": "month"})

    titles = [item["title"] for item in response.data]
    assert response.status_code == 200
    assert month_post.title in titles
    assert older_post.title not in titles


@pytest.mark.django_db
@pytest.mark.skipif(
    not has_post_model(), reason="M2 posts.Post is not implemented in this workspace."
)
def test_hot_all_period_keeps_older_posts(create_user):
    """测试总榜保留所有帖子"""
    cache.delete(hot_posts_cache_key("all"))
    Board, Post = get_post_models()
    author = create_user(student_id="HOTA001", username="hot_all_author")
    board = Board.objects.create(name="热榜总榜", slug="hot-all")
    older_post = Post.objects.create(
        title="总榜旧热帖", body="A", author=author, board=board, view_count=1000
    )
    Post.objects.filter(pk=older_post.pk).update(created_at=timezone.now() - timedelta(days=60))

    response = APIClient().get(reverse("discovery-hot"), {"period": "all"})

    assert response.status_code == 200
    assert older_post.title in [item["title"] for item in response.data]


@pytest.mark.django_db
@pytest.mark.skipif(
    not has_post_model(), reason="M2 posts.Post is not implemented in this workspace."
)
def test_hot_rejects_invalid_period():
    """测试无效周期参数返回 400"""
    response = APIClient().get(reverse("discovery-hot"), {"period": "year"})

    assert response.status_code == 400
    assert "Invalid hot period" in response.data["detail"]
