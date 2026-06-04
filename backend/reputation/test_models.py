import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone

from posts.models import Board, Comment, Post
from reputation.models import PointRule, PointTransaction, UserLevel
from reputation.services import get_points_for

User = get_user_model()


@pytest.fixture
def create_user(db):
    counter = {"value": 0}

    def factory(**kwargs):
        counter["value"] += 1
        value = counter["value"]
        defaults = {
            "username": f"m6_model_user_{value}",
            "student_id": f"m6model{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


@pytest.fixture
def board(db):
    return Board.objects.create(name="积分模型板块", slug="m6-model-board")


@pytest.mark.django_db
def test_point_rule_action_is_unique():
    PointRule.objects.create(action="post", points=5)

    with pytest.raises(IntegrityError), transaction.atomic():
        PointRule.objects.create(action="post", points=10)


@pytest.mark.django_db
def test_get_points_for_only_reads_enabled_rule():
    PointRule.objects.create(action="post", points=5, enabled=False)

    assert get_points_for("post") == 0

    PointRule.objects.filter(action="post").update(enabled=True, points=8)
    assert get_points_for("post") == 8


@pytest.mark.django_db
def test_point_transaction_tracks_related_objects(create_user, board):
    user = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=user, board=board)
    comment = Comment.objects.create(post=post, author=user, body="评论")

    transaction_row = PointTransaction.objects.create(
        user=user,
        amount=2,
        reason=PointTransaction.REASON_COMMENT,
        post=post,
        comment=comment,
        metadata={"source": "test"},
    )

    assert transaction_row.user == user
    assert transaction_row.amount == 2
    assert transaction_row.reason == PointTransaction.REASON_COMMENT
    assert transaction_row.post == post
    assert transaction_row.comment == comment
    assert transaction_row.metadata == {"source": "test"}


@pytest.mark.django_db
def test_point_transaction_orders_newest_first(create_user):
    user = create_user()
    old_row = PointTransaction.objects.create(user=user, amount=1, reason="post")
    new_row = PointTransaction.objects.create(user=user, amount=2, reason="comment")
    PointTransaction.objects.filter(pk=old_row.pk).update(
        created_at=timezone.now() - timezone.timedelta(days=1),
    )

    rows = list(PointTransaction.objects.filter(user=user))

    assert rows[0].id == new_row.id
    assert rows[1].id == old_row.id


@pytest.mark.django_db
def test_user_level_orders_by_min_points_descending():
    beginner = UserLevel.objects.create(name="新手", min_points=0)
    expert = UserLevel.objects.create(name="专家", min_points=100)

    levels = list(UserLevel.objects.all())

    assert levels[0] == expert
    assert levels[1] == beginner


def test_reputation_models_are_registered_in_admin():
    assert PointRule in admin.site._registry
    assert PointTransaction in admin.site._registry
    assert UserLevel in admin.site._registry
