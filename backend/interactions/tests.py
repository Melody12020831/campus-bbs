import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework.test import APIClient

from interactions.models import Favorite, Follow, Like, Report
from posts.models import Board, Comment, Post

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    _counter = [0]

    def _factory(**kwargs):
        _counter[0] += 1
        n = _counter[0]
        defaults = {
            "username": f"user{n}",
            "student_id": f"202400{n}",
            "password": "testpass123",
            "department": "CS",
            "enrollment_year": 2024,
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return _factory


@pytest.fixture
def user(create_user):
    return create_user()


@pytest.fixture
def board(db):
    return Board.objects.create(name="测试板块", slug="test-board")


@pytest.fixture
def post(user, board):
    return Post.objects.create(title="测试帖子", body="帖子内容", author=user, board=board)


@pytest.fixture
def comment(user, post):
    return Comment.objects.create(post=post, author=user, body="评论内容")


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


# ===================== Like Tests =====================


class TestLikeToggle:
    endpoint = "/api/interactions/like/"

    def test_like_post(self, authenticated_client, post):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["liked"] is True
        assert data["like_count"] == 1

    def test_unlike_post(self, authenticated_client, post):
        authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        data = resp.json()["data"]
        assert data["liked"] is False
        assert data["like_count"] == 0

    def test_like_comment(self, authenticated_client, comment):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "comment", "target_id": comment.id}
        )
        data = resp.json()["data"]
        assert data["liked"] is True
        assert data["like_count"] == 1

    def test_like_nonexistent_target(self, authenticated_client):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": 99999}
        )
        assert resp.status_code == 400

    def test_like_invalid_type(self, authenticated_client):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "invalid", "target_id": 1}
        )
        assert resp.status_code == 400

    def test_like_requires_auth(self, api_client, post):
        resp = api_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        assert resp.status_code == 401

    def test_multiple_users_like(self, api_client, create_user, post):
        user_a = create_user()
        user_b = create_user()

        api_client.force_authenticate(user=user_a)
        api_client.post(self.endpoint, {"target_type": "post", "target_id": post.id})

        api_client.force_authenticate(user=user_b)
        resp = api_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        data = resp.json()["data"]
        assert data["like_count"] == 2


# ===================== Favorite Tests =====================


class TestFavorite:
    endpoint = "/api/interactions/favorites/"

    def test_add_favorite(self, authenticated_client, post):
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 201
        assert resp.json()["data"]["post"] == post.id
        assert resp.json()["data"]["post_title"] == post.title

    def test_duplicate_favorite(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.json()["code"] == 1001
        assert Favorite.objects.filter(post=post).count() == 1

    def test_list_favorites(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        resp = authenticated_client.get(self.endpoint)
        assert resp.status_code == 200
        assert resp.json()["data"]["count"] == 1
        assert len(resp.json()["data"]["results"]) == 1

    def test_remove_favorite(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        fav = Favorite.objects.get(post=post)
        resp = authenticated_client.delete(f"{self.endpoint}{fav.id}/")
        assert resp.status_code == 200
        assert Favorite.objects.count() == 0

    def test_favorite_requires_auth(self, api_client, post):
        resp = api_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 401

    def test_cannot_favorite_draft(self, authenticated_client, user, board):
        draft = Post.objects.create(
            title="草稿", body="内容", author=user, board=board, is_draft=True
        )
        resp = authenticated_client.post(self.endpoint, {"post": draft.id})
        assert resp.status_code == 400

    def test_only_see_own_favorites(self, api_client, create_user, post):
        user_a = create_user()
        user_b = create_user()

        api_client.force_authenticate(user=user_a)
        api_client.post(self.endpoint, {"post": post.id})

        api_client.force_authenticate(user=user_b)
        resp = api_client.get(self.endpoint)
        assert resp.json()["data"]["count"] == 0


# ===================== Follow Tests =====================


class TestFollow:
    endpoint = "/api/interactions/follow/"

    def test_follow_user(self, authenticated_client, create_user):
        target = create_user()
        resp = authenticated_client.post(self.endpoint, {"user_id": target.id})
        assert resp.status_code == 200
        assert resp.json()["data"]["followed"] is True
        assert Follow.objects.count() == 1

    def test_unfollow_user(self, authenticated_client, create_user):
        target = create_user()
        authenticated_client.post(self.endpoint, {"user_id": target.id})
        resp = authenticated_client.post(self.endpoint, {"user_id": target.id})
        assert resp.json()["data"]["followed"] is False
        assert Follow.objects.count() == 0

    def test_cannot_follow_self(self, authenticated_client, user):
        resp = authenticated_client.post(self.endpoint, {"user_id": user.id})
        assert resp.status_code == 400

    def test_follow_nonexistent_user(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"user_id": 99999})
        assert resp.status_code == 400

    def test_follow_requires_auth(self, api_client, user):
        resp = api_client.post(self.endpoint, {"user_id": user.id})
        assert resp.status_code == 401

    def test_following_list(self, authenticated_client, create_user):
        target_a = create_user()
        target_b = create_user()
        authenticated_client.post(self.endpoint, {"user_id": target_a.id})
        authenticated_client.post(self.endpoint, {"user_id": target_b.id})

        resp = authenticated_client.get("/api/interactions/following/")
        assert resp.status_code == 200
        assert len(resp.json()["data"]) == 2

    def test_follower_list(self, api_client, create_user):
        target = create_user()
        follower_a = create_user()
        follower_b = create_user()

        api_client.force_authenticate(user=follower_a)
        api_client.post(self.endpoint, {"user_id": target.id})
        api_client.force_authenticate(user=follower_b)
        api_client.post(self.endpoint, {"user_id": target.id})

        api_client.force_authenticate(user=target)
        resp = api_client.get("/api/interactions/followers/")
        assert resp.status_code == 200
        assert len(resp.json()["data"]) == 2


# ===================== Report Tests =====================


class TestReport:
    endpoint = "/api/interactions/report/"

    def test_report_post(self, authenticated_client, post):
        resp = authenticated_client.post(
            self.endpoint, {"post": post.id, "reason": "违规内容"}
        )
        assert resp.status_code == 201
        assert Report.objects.count() == 1
        assert Report.objects.first().status == "pending"

    def test_report_comment(self, authenticated_client, comment):
        resp = authenticated_client.post(
            self.endpoint, {"comment": comment.id, "reason": "恶意攻击"}
        )
        assert resp.status_code == 201

    def test_report_requires_reason(self, authenticated_client, post):
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 400

    def test_report_must_specify_target(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"reason": "违规"})
        assert resp.status_code == 400

    def test_cannot_report_both_post_and_comment(self, authenticated_client, post, comment):
        resp = authenticated_client.post(
            self.endpoint,
            {"post": post.id, "comment": comment.id, "reason": "违规"},
        )
        assert resp.status_code == 400

    def test_duplicate_pending_report(self, authenticated_client, post):
        authenticated_client.post(
            self.endpoint, {"post": post.id, "reason": "违规内容"}
        )
        resp = authenticated_client.post(
            self.endpoint, {"post": post.id, "reason": "再次举报"}
        )
        assert resp.json()["code"] == 1002
        assert Report.objects.count() == 1

    def test_report_requires_auth(self, api_client, post):
        resp = api_client.post(
            self.endpoint, {"post": post.id, "reason": "违规"}
        )
        assert resp.status_code == 401