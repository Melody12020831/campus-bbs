import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework.test import APIClient

from interactions.models import Favorite, Like, Notification, Report
from interactions.utils import generate_anonymous_id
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
            "username": f"m3_api_user_{value}",
            "student_id": f"m3api{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


@pytest.fixture
def board(db):
    return Board.objects.create(name="互动接口板块", slug="m3-api-board")


@pytest.fixture
def post(create_user, board):
    return Post.objects.create(
        title="接口测试帖子",
        body="帖子内容",
        author=create_user(),
        board=board,
    )


@pytest.fixture
def comment(create_user, post):
    return Comment.objects.create(post=post, author=create_user(), body="评论内容")


def authenticate(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


def response_data(response):
    return response.json()["data"]


@pytest.mark.django_db
def test_like_post_and_comment_counts_are_isolated(api_client, create_user, post, comment):
    user = create_user()
    authenticate(api_client, user)

    post_response = api_client.post(
        "/api/interactions/like/",
        {"target_type": "post", "target_id": post.id},
    )
    comment_response = api_client.post(
        "/api/interactions/like/",
        {"target_type": "comment", "target_id": comment.id},
    )

    post_type = ContentType.objects.get_for_model(Post)
    comment_type = ContentType.objects.get_for_model(Comment)
    assert response_data(post_response)["like_count"] == 1
    assert response_data(comment_response)["like_count"] == 1
    assert Like.objects.filter(content_type=post_type, object_id=post.id).count() == 1
    assert Like.objects.filter(content_type=comment_type, object_id=comment.id).count() == 1


@pytest.mark.django_db
def test_user_cannot_delete_another_users_favorite(api_client, create_user, post):
    owner = create_user()
    other_user = create_user()
    favorite = Favorite.objects.create(user=owner, post=post)
    authenticate(api_client, other_user)

    response = api_client.delete(f"/api/interactions/favorites/{favorite.id}/")

    assert response.status_code == 404
    assert Favorite.objects.filter(pk=favorite.pk).exists()


@pytest.mark.django_db
def test_favorite_list_is_paginated(api_client, create_user, board):
    user = create_user()
    authenticate(api_client, user)
    posts = [
        Post.objects.create(
            title=f"收藏分页帖子 {index}",
            body="内容",
            author=create_user(),
            board=board,
        )
        for index in range(25)
    ]
    Favorite.objects.bulk_create([Favorite(user=user, post=item) for item in posts])

    response = api_client.get("/api/interactions/favorites/")
    payload = response_data(response)

    assert payload["count"] == 25
    assert payload["next"] is not None
    assert len(payload["results"]) == 20


@pytest.mark.django_db
def test_resolved_report_allows_new_pending_report(api_client, create_user, post):
    reporter = create_user()
    authenticate(api_client, reporter)
    api_client.post("/api/interactions/report/", {"post": post.id, "reason": "第一次"})
    Report.objects.update(status=Report.STATUS_RESOLVED)

    response = api_client.post(
        "/api/interactions/report/",
        {"post": post.id, "reason": "再次举报"},
    )

    assert response.status_code == 201
    assert Report.objects.filter(reporter=reporter, post=post).count() == 2
    assert Report.objects.filter(status=Report.STATUS_PENDING).count() == 1


@pytest.mark.django_db
def test_report_status_from_user_input_is_ignored(api_client, create_user, post):
    reporter = create_user()
    authenticate(api_client, reporter)

    response = api_client.post(
        "/api/interactions/report/",
        {"post": post.id, "reason": "违规", "status": Report.STATUS_RESOLVED},
    )

    assert response.status_code == 201
    assert Report.objects.get().status == Report.STATUS_PENDING


@pytest.mark.django_db
def test_notification_type_filter(api_client, create_user):
    recipient = create_user()
    sender = create_user()
    Notification.objects.create(recipient=recipient, sender=sender, type="like")
    Notification.objects.create(recipient=recipient, sender=sender, type="follow")
    authenticate(api_client, recipient)

    response = api_client.get("/api/interactions/notifications/?type=like")
    payload = response_data(response)

    assert payload["count"] == 1
    assert payload["results"][0]["type"] == "like"


@pytest.mark.django_db
def test_invalid_notification_type_filter_returns_empty_page(api_client, create_user):
    recipient = create_user()
    sender = create_user()
    Notification.objects.create(recipient=recipient, sender=sender, type="like")
    authenticate(api_client, recipient)

    response = api_client.get("/api/interactions/notifications/?type=invalid")
    payload = response_data(response)

    assert response.status_code == 200
    assert payload["count"] == 0
    assert payload["results"] == []


@pytest.mark.django_db
def test_marking_nonexistent_notification_returns_business_error(api_client, create_user):
    recipient = create_user()
    authenticate(api_client, recipient)

    response = api_client.post("/api/interactions/notifications/999999/read/")

    assert response.status_code == 200
    assert response.json()["code"] == 1003


@pytest.mark.django_db
def test_marking_another_users_notification_does_not_change_it(api_client, create_user):
    owner = create_user()
    other_user = create_user()
    notice = Notification.objects.create(recipient=owner, type="system")
    authenticate(api_client, other_user)

    response = api_client.post(f"/api/interactions/notifications/{notice.id}/read/")

    notice.refresh_from_db()
    assert response.json()["code"] == 1003
    assert notice.is_read is False


@pytest.mark.django_db
def test_repeating_mark_read_returns_business_error(api_client, create_user):
    recipient = create_user()
    notice = Notification.objects.create(recipient=recipient, type="system")
    authenticate(api_client, recipient)

    first_response = api_client.post(f"/api/interactions/notifications/{notice.id}/read/")
    second_response = api_client.post(f"/api/interactions/notifications/{notice.id}/read/")

    assert first_response.status_code == 200
    assert second_response.json()["code"] == 1003


@pytest.mark.django_db
def test_mark_all_read_only_affects_current_user(api_client, create_user):
    user = create_user()
    other_user = create_user()
    Notification.objects.create(recipient=user, type="system")
    Notification.objects.create(recipient=other_user, type="system")
    authenticate(api_client, user)

    response = api_client.post("/api/interactions/notifications/read-all/")

    assert response_data(response)["marked_count"] == 1
    assert Notification.objects.filter(recipient=user, is_read=False).count() == 0
    assert Notification.objects.filter(recipient=other_user, is_read=False).count() == 1


@pytest.mark.django_db
def test_anonymous_id_has_stable_prefix_and_length():
    anonymous_id = generate_anonymous_id(1, 1)

    assert anonymous_id.startswith("匿名")
    assert len(anonymous_id) == 10
