"""并发和压力测试 - 模拟多用户同时访问 API"""

import concurrent.futures
import os
import time
from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from posts.models import Board, Comment, Post


@pytest.fixture
def board(db, create_user):
    moderator = create_user(student_id="CONC_MOD001", username="conc_moderator")
    return Board.objects.create(
        name="并发测试板块",
        slug="concurrency-test",
        description="用于并发测试",
        moderator=moderator,
    )


@pytest.fixture
def post(db, board, create_user):
    author = create_user(student_id="CONC_POST001", username="conc_author")
    return Post.objects.create(
        title="并发测试帖子",
        body="这是并发测试的帖子内容",
        author=author,
        board=board,
    )


@pytest.mark.django_db(transaction=True)
@pytest.mark.skipif(
    os.environ.get("PERFORMANCE_TEST", "0") != "1",
    reason=(
        "并发测试默认关闭。设置 PERFORMANCE_TEST=1 以启用，"
        "且需 PostgreSQL + pytest --no-transaction"
    ),
)
class TestConcurrentReadOperations:
    """并发读操作测试（仅在 PostgreSQL 下运行）"""

    def test_concurrent_list_posts(self, api_client, board, create_user):
        """多个用户同时获取帖子列表"""
        author = create_user(student_id="CONC_READ001", username="conc_reader1")
        Post.objects.create(title="测试帖", body="内容", author=author, board=board)

        def fetch_posts():
            response = api_client.get("/api/posts/")
            return response.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_posts) for _ in range(20)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        assert all(status == 200 for status in results)

    def test_concurrent_list_boards(self, api_client, board):
        """多个用户同时获取板块列表"""

        def fetch_boards():
            response = api_client.get("/api/posts/boards/")
            return response.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_boards) for _ in range(20)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        assert all(status == 200 for status in results)

    def test_concurrent_hot_posts(self, api_client, post):
        """多个用户同时获取热门帖子"""

        def fetch_hot():
            response = api_client.get("/api/discovery/hot/")
            return response.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_hot) for _ in range(20)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        assert all(status == 200 for status in results)

    def test_concurrent_post_detail(self, api_client, post):
        """多个用户同时查看同一帖子详情"""

        def fetch_detail():
            response = api_client.get(f"/api/posts/{post.id}/")
            return response.status_code

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(fetch_detail) for _ in range(20)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        assert all(status == 200 for status in results)


@pytest.mark.django_db
class TestSequentialWriteOperations:
    """顺序写操作测试"""

    def test_sequential_post_creation(self, board, create_user):
        """多个用户顺序发帖（验证 API 正确性）"""
        users = [
            create_user(student_id=f"CONC_W{i}", username=f"conc_writer_{i}") for i in range(5)
        ]

        for user in users:
            client = APIClient()
            client.force_authenticate(user=user)
            response = client.post(
                "/api/posts/",
                {"title": f"顺序帖 {time.time()}", "body": "内容", "board_id": board.id},
            )
            assert response.status_code == 201

        assert Post.objects.filter(board=board).count() >= 5

    def test_sequential_comment_creation(self, post, create_user):
        """多个用户顺序评论"""
        users = [
            create_user(student_id=f"CONC_C{i}", username=f"conc_commenter_{i}") for i in range(5)
        ]

        for i, user in enumerate(users):
            client = APIClient()
            client.force_authenticate(user=user)
            response = client.post(
                f"/api/posts/{post.id}/comments/",
                {"body": f"顺序评论 {i}"},
            )
            assert response.status_code == 201

        assert Comment.objects.filter(post=post).count() >= 5


@pytest.mark.django_db
class TestPaginationBoundary:
    """分页边界测试"""

    def test_page_size_zero(self, api_client, board, create_user):
        """page_size=0 的边界情况 - 使用默认值"""
        author = create_user(student_id="CONC_PAGE0", username="page_zero")
        for i in range(5):
            Post.objects.create(title=f"帖{i}", body="内容", author=author, board=board)

        response = api_client.get("/api/posts/?page_size=0")
        assert response.status_code == 200

    def test_page_size_negative(self, api_client, board, create_user):
        """负数 page_size - 应该使用默认值"""
        author = create_user(student_id="CONC_PAGENEG", username="page_neg")
        Post.objects.create(title="测试", body="内容", author=author, board=board)

        response = api_client.get("/api/posts/?page_size=-1")
        assert response.status_code == 200

    def test_page_size_very_large(self, api_client, board, create_user):
        """超大分页大小"""
        author = create_user(student_id="CONC_PAGELG", username="page_large")
        for i in range(5):
            Post.objects.create(title=f"帖{i}", body="内容", author=author, board=board)

        response = api_client.get("/api/posts/?page_size=999999")
        assert response.status_code == 200


@pytest.mark.django_db
class TestCacheBehavior:
    """缓存行为测试"""

    def test_hot_posts_cache_persistence(self, api_client, post):
        """热门帖子缓存是否持久化"""
        from django.core.cache import cache

        from discovery.utils import HOT_POSTS_CACHE_KEY

        cache.delete(HOT_POSTS_CACHE_KEY)

        response1 = api_client.get("/api/discovery/hot/")
        assert response1.status_code == 200

        cached = cache.get(HOT_POSTS_CACHE_KEY)
        assert cached is not None

        response2 = api_client.get("/api/discovery/hot/")
        assert response2.data == cached

    def test_view_count_increments_correctly(self, api_client, post):
        """浏览量正确递增"""
        initial_views = post.view_count

        for _ in range(10):
            api_client.get(f"/api/posts/{post.id}/")

        post.refresh_from_db()
        assert post.view_count == initial_views + 10


@pytest.mark.django_db
class TestTimeBasedOperations:
    """时间相关操作测试"""

    def test_old_post_edit_blocked(self, api_client, board, create_user):
        """超过 30 分钟的帖子编辑被阻止"""
        author = create_user(student_id="CONC_OLD01", username="old_post_author")
        old_post = Post.objects.create(
            title="旧帖子",
            body="内容",
            author=author,
            board=board,
        )
        Post.objects.filter(pk=old_post.pk).update(
            created_at=timezone.now() - timedelta(minutes=31)
        )

        api_client.force_authenticate(user=author)
        response = api_client.patch(f"/api/posts/{old_post.pk}/", {"title": "新标题"})

        assert response.status_code == 403

    def test_draft_not_visible_to_others(self, api_client, board, create_user):
        """草稿对其他用户不可见"""
        author = create_user(student_id="CONC_DRAFT01", username="draft_author")
        other = create_user(student_id="CONC_DRAFT02", username="draft_other")

        Post.objects.create(
            title="私密草稿",
            body="内容",
            author=author,
            board=board,
            is_draft=True,
        )

        api_client.force_authenticate(user=other)
        response = api_client.get("/api/posts/")
        assert "私密草稿" not in str(response.data)

        api_client.force_authenticate(user=author)
        response = api_client.get("/api/posts/?is_draft=true")
        assert any(item["title"] == "私密草稿" for item in response.data["data"]["results"])


@pytest.mark.django_db
class TestSearchEdgeCases:
    """搜索边界情况测试"""

    def test_empty_search_query(self, api_client):
        """空搜索词"""
        response = api_client.get("/api/discovery/search/", {"q": ""})
        assert response.status_code == 400

    def test_whitespace_search_query(self, api_client):
        """空白字符搜索词"""
        response = api_client.get("/api/discovery/search/", {"q": "   "})
        assert response.status_code == 400

    def test_special_characters_search(self, api_client):
        """特殊字符搜索"""
        response = api_client.get("/api/discovery/search/", {"q": "<script>alert(1)</script>"})
        assert response.status_code == 200

    def test_very_long_search_query(self, api_client):
        """超长搜索词"""
        long_query = "a" * 1000
        response = api_client.get("/api/discovery/search/", {"q": long_query})
        assert response.status_code == 200


@pytest.mark.django_db
class TestAnonymousVsAuthenticated:
    """匿名用户 vs 认证用户测试"""

    def test_anonymous_cannot_create_post(self, api_client, board):
        """匿名用户不能发帖"""
        response = api_client.post(
            "/api/posts/",
            {"title": "匿名帖", "body": "内容", "board_id": board.id},
        )
        assert response.status_code in [401, 403]

    def test_anonymous_cannot_create_comment(self, api_client, post):
        """匿名用户不能评论"""
        response = api_client.post(
            f"/api/posts/{post.id}/comments/",
            {"body": "匿名评论"},
        )
        assert response.status_code in [401, 403]

    def test_anonymous_can_read_posts(self, api_client, post):
        """匿名用户可以读取帖子"""
        response = api_client.get("/api/posts/")
        assert response.status_code == 200

    def test_authenticated_can_create_post(self, authenticated_client, board):
        """认证用户可以发帖"""
        client, user = authenticated_client
        response = client.post(
            "/api/posts/",
            {"title": "认证用户帖", "body": "内容", "board_id": board.id},
        )
        assert response.status_code == 201
