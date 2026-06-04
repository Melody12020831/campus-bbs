import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db import IntegrityError, transaction
from django.utils import timezone

from interactions.models import Favorite, Follow, Like, Notification, Report
from posts.models import Board, Comment, Post

User = get_user_model()


@pytest.fixture
def create_user(db):
    counter = {"value": 0}

    def factory(**kwargs):
        counter["value"] += 1
        value = counter["value"]
        defaults = {
            "username": f"m3_model_user_{value}",
            "student_id": f"m3model{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


@pytest.fixture
def board(db):
    return Board.objects.create(name="互动模型板块", slug="m3-model-board")


@pytest.fixture
def post(create_user, board):
    return Post.objects.create(
        title="模型测试帖子",
        body="帖子内容",
        author=create_user(),
        board=board,
    )


@pytest.fixture
def comment(create_user, post):
    return Comment.objects.create(post=post, author=create_user(), body="评论内容")


@pytest.mark.django_db
def test_like_generic_fk_supports_post(create_user, post):
    user = create_user()
    content_type = ContentType.objects.get_for_model(Post)

    like = Like.objects.create(user=user, content_type=content_type, object_id=post.id)

    assert like.content_object == post
    assert str(like) == f"{user.id} -> {content_type.id}:{post.id}"


@pytest.mark.django_db
def test_like_generic_fk_supports_comment(create_user, comment):
    user = create_user()
    content_type = ContentType.objects.get_for_model(Comment)

    like = Like.objects.create(user=user, content_type=content_type, object_id=comment.id)

    assert like.content_object == comment


@pytest.mark.django_db
def test_like_unique_per_user_and_target(create_user, post):
    user = create_user()
    content_type = ContentType.objects.get_for_model(Post)
    Like.objects.create(user=user, content_type=content_type, object_id=post.id)

    with pytest.raises(IntegrityError), transaction.atomic():
        Like.objects.create(user=user, content_type=content_type, object_id=post.id)


@pytest.mark.django_db
def test_favorite_unique_per_user_and_post(create_user, post):
    user = create_user()
    Favorite.objects.create(user=user, post=post)

    with pytest.raises(IntegrityError), transaction.atomic():
        Favorite.objects.create(user=user, post=post)


@pytest.mark.django_db
def test_follow_unique_per_follower_and_following(create_user):
    follower = create_user()
    following = create_user()
    Follow.objects.create(follower=follower, following=following)

    with pytest.raises(IntegrityError), transaction.atomic():
        Follow.objects.create(follower=follower, following=following)


@pytest.mark.django_db
def test_notification_defaults_unread_and_orders_newest_first(create_user):
    recipient = create_user()
    old_notice = Notification.objects.create(recipient=recipient, type="system")
    new_notice = Notification.objects.create(recipient=recipient, type="follow")
    Notification.objects.filter(pk=old_notice.pk).update(
        created_at=timezone.now() - timezone.timedelta(days=1),
    )

    notices = list(Notification.objects.filter(recipient=recipient))

    assert old_notice.is_read is False
    assert notices[0].id == new_notice.id
    assert notices[1].id == old_notice.id


@pytest.mark.django_db
def test_report_defaults_pending_and_tracks_target(create_user, post):
    reporter = create_user()

    report = Report.objects.create(reporter=reporter, post=post, reason="违规")

    assert report.status == Report.STATUS_PENDING
    assert report.post == post
    assert str(report) == f"{reporter.id} -> post:{post.id}"
