import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework.test import APIClient

from interactions.models import Favorite, Follow, Like, Notification, Report
from interactions.utils import generate_anonymous_id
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


# ===================== Notification Signal Tests =====================


class TestNotificationSignals:

    def test_like_post_creates_notification(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})

        notif = Notification.objects.get(recipient=author)
        assert notif.type == "like"
        assert notif.sender == liker
        assert notif.post == p

    def test_like_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=author)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})

        assert Notification.objects.count() == 0

    def test_comment_creates_notification(self, api_client, create_user, board):
        author = create_user()
        commenter = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=commenter)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "good post"})

        notif = Notification.objects.get(recipient=author)
        assert notif.type == "comment"
        assert notif.sender == commenter

    def test_reply_creates_notification_for_parent_author(self, api_client, create_user, board):
        post_author = create_user()
        commenter = create_user()
        replier = create_user()
        p = Post.objects.create(title="t", body="b", author=post_author, board=board)

        api_client.force_authenticate(user=commenter)
        resp = api_client.post(f"/api/posts/{p.id}/comments/", {"body": "comment"})
        comment_id = resp.json()["data"]["id"]

        Notification.objects.all().delete()

        api_client.force_authenticate(user=replier)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "reply", "parent": comment_id})

        types = set(Notification.objects.values_list("type", flat=True))
        assert "reply" in types

        reply_notif = Notification.objects.get(type="reply")
        assert reply_notif.recipient == commenter
        assert reply_notif.sender == replier

    def test_comment_on_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=author)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "self comment"})

        assert Notification.objects.count() == 0

    def test_favorite_creates_notification(self, api_client, create_user, board):
        author = create_user()
        collector = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=collector)
        api_client.post("/api/interactions/favorites/", {"post": p.id})

        notif = Notification.objects.get(recipient=author)
        assert notif.type == "favorite"
        assert notif.sender == collector
        assert notif.post == p

    def test_favorite_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=author)
        api_client.post("/api/interactions/favorites/", {"post": p.id})

        assert Notification.objects.count() == 0

    def test_follow_creates_notification(self, api_client, create_user):
        target = create_user()
        follower = create_user()

        api_client.force_authenticate(user=follower)
        api_client.post("/api/interactions/follow/", {"user_id": target.id})

        notif = Notification.objects.get(recipient=target)
        assert notif.type == "follow"
        assert notif.sender == follower


# ===================== Notification API Tests =====================


class TestNotificationAPI:
    endpoint = "/api/interactions/notifications/"

    def test_list_notifications(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})

        api_client.force_authenticate(user=author)
        resp = api_client.get(self.endpoint)
        assert resp.status_code == 200
        assert resp.json()["data"]["count"] == 1
        assert resp.json()["data"]["unread_count"] == 1

    def test_filter_unread(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})

        Notification.objects.create(
            recipient=author, sender=liker, type="system", is_read=True
        )

        api_client.force_authenticate(user=author)
        resp = api_client.get(f"{self.endpoint}?is_read=false")
        assert resp.json()["data"]["count"] == 1

    def test_mark_single_read(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)

        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})

        notif = Notification.objects.get(recipient=author)
        api_client.force_authenticate(user=author)
        resp = api_client.post(f"/api/interactions/notifications/{notif.id}/read/")
        assert resp.status_code == 200

        notif.refresh_from_db()
        assert notif.is_read is True

    def test_mark_all_read(self, api_client, create_user, board):
        author = create_user()
        for _ in range(3):
            Notification.objects.create(
                recipient=author, type="system", is_read=False
            )

        api_client.force_authenticate(user=author)
        resp = api_client.post("/api/interactions/notifications/read-all/")
        assert resp.status_code == 200
        assert resp.json()["data"]["marked_count"] == 3
        assert Notification.objects.filter(recipient=author, is_read=False).count() == 0

    def test_cannot_see_others_notifications(self, api_client, create_user):
        user_a = create_user()
        user_b = create_user()
        Notification.objects.create(recipient=user_a, type="system")

        api_client.force_authenticate(user=user_b)
        resp = api_client.get(self.endpoint)
        assert resp.json()["data"]["count"] == 0

    def test_notification_requires_auth(self, api_client):
        resp = api_client.get(self.endpoint)
        assert resp.status_code == 401


# ===================== Anonymous Utility Tests =====================


class TestAnonymousId:

    def test_same_user_same_post_consistent(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(1, 100)
        assert id1 == id2

    def test_different_users_different_ids(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(2, 100)
        assert id1 != id2

    def test_same_user_different_posts_different_ids(self, db):
        id1 = generate_anonymous_id(1, 100)
        id2 = generate_anonymous_id(1, 200)
        assert id1 != id2

    def test_format_starts_with_prefix(self, db):
        aid = generate_anonymous_id(1, 1)
        assert aid.startswith("匿名")