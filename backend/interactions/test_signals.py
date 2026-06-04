import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from interactions.models import Notification
from posts.models import Board, Comment, Post

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    counter = {"value": 0}

    def factory(**kwargs):
        counter["value"] += 1
        value = counter["value"]
        defaults = {
            "username": f"m3_signal_user_{value}",
            "student_id": f"m3signal{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


@pytest.fixture
def board(db):
    return Board.objects.create(name="互动信号板块", slug="m3-signal-board")


def authenticate(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
def test_like_comment_creates_notification_for_comment_author(api_client, create_user, board):
    post_author = create_user()
    comment_author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)
    comment = Comment.objects.create(post=post, author=comment_author, body="评论")
    authenticate(api_client, liker)

    api_client.post(
        "/api/interactions/like/",
        {"target_type": "comment", "target_id": comment.id},
    )

    notice = Notification.objects.get(recipient=comment_author)
    assert notice.type == Notification.TYPE_LIKE
    assert notice.comment == comment
    assert notice.post == post


@pytest.mark.django_db
def test_self_like_comment_does_not_create_notification(api_client, create_user, board):
    author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    comment = Comment.objects.create(post=post, author=author, body="评论")
    authenticate(api_client, author)

    api_client.post(
        "/api/interactions/like/",
        {"target_type": "comment", "target_id": comment.id},
    )

    assert Notification.objects.count() == 0


@pytest.mark.django_db
def test_reply_to_post_author_comment_creates_single_notification(
    api_client,
    create_user,
    board,
):
    post_author = create_user()
    replier = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)
    parent = Comment.objects.create(post=post, author=post_author, body="楼主评论")
    authenticate(api_client, replier)

    api_client.post(
        f"/api/posts/{post.id}/comments/",
        {"body": "回复楼主", "parent": parent.id},
    )

    assert Notification.objects.count() == 1
    notice = Notification.objects.get()
    assert notice.recipient == post_author
    assert notice.type == Notification.TYPE_REPLY


@pytest.mark.django_db
def test_cancel_like_does_not_create_extra_notification(api_client, create_user, board):
    author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    authenticate(api_client, liker)
    payload = {"target_type": "post", "target_id": post.id}

    api_client.post("/api/interactions/like/", payload)
    api_client.post("/api/interactions/like/", payload)

    assert Notification.objects.filter(recipient=author, type="like").count() == 1


@pytest.mark.django_db
def test_unfollow_does_not_create_extra_notification(api_client, create_user):
    target = create_user()
    follower = create_user()
    authenticate(api_client, follower)

    api_client.post("/api/interactions/follow/", {"user_id": target.id})
    api_client.post("/api/interactions/follow/", {"user_id": target.id})

    assert Notification.objects.filter(recipient=target, type="follow").count() == 1
