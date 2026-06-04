import pytest
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType

from interactions.models import Like
from posts.models import Board, Comment, Post
from reputation.models import PointRule, PointTransaction

User = get_user_model()


@pytest.fixture
def create_user(db):
    counter = {"value": 0}

    def factory(**kwargs):
        counter["value"] += 1
        value = counter["value"]
        defaults = {
            "username": f"m6_signal_user_{value}",
            "student_id": f"m6signal{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


@pytest.fixture
def board(db):
    return Board.objects.create(name="积分信号板块", slug="m6-signal-board")


def create_rule(action, points, enabled=True):
    return PointRule.objects.create(action=action, points=points, enabled=enabled)


@pytest.mark.django_db
def test_post_created_awards_configured_points(create_user, board):
    create_rule("post", 5)
    author = create_user()

    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)

    row = PointTransaction.objects.get(user=author, reason=PointTransaction.REASON_POST)
    assert row.amount == 5
    assert row.post == post


@pytest.mark.django_db
def test_post_update_does_not_award_post_points_again(create_user, board):
    create_rule("post", 5)
    author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)

    post.title = "更新后的帖子"
    post.save()

    assert PointTransaction.objects.filter(
        user=author,
        reason=PointTransaction.REASON_POST,
    ).count() == 1


@pytest.mark.django_db
def test_comment_created_awards_configured_points(create_user, board):
    create_rule("comment", 2)
    post_author = create_user()
    comment_author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)

    comment = Comment.objects.create(post=post, author=comment_author, body="评论")

    row = PointTransaction.objects.get(
        user=comment_author,
        reason=PointTransaction.REASON_COMMENT,
    )
    assert row.amount == 2
    assert row.post == post
    assert row.comment == comment


@pytest.mark.django_db
def test_comment_update_does_not_award_comment_points_again(create_user, board):
    create_rule("comment", 2)
    post_author = create_user()
    comment_author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)
    comment = Comment.objects.create(post=post, author=comment_author, body="评论")

    comment.body = "更新后的评论"
    comment.save()

    assert PointTransaction.objects.filter(
        user=comment_author,
        reason=PointTransaction.REASON_COMMENT,
    ).count() == 1


@pytest.mark.django_db
def test_post_like_awards_points_to_target_author(create_user, board):
    create_rule("liked", 1)
    author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    content_type = ContentType.objects.get_for_model(Post)

    Like.objects.create(user=liker, content_type=content_type, object_id=post.id)

    row = PointTransaction.objects.get(user=author, reason=PointTransaction.REASON_LIKE)
    assert row.amount == 1
    assert row.post == post
    assert row.comment is None


@pytest.mark.django_db
def test_comment_like_awards_points_to_comment_author(create_user, board):
    create_rule("liked", 1)
    post_author = create_user()
    comment_author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)
    comment = Comment.objects.create(post=post, author=comment_author, body="评论")
    content_type = ContentType.objects.get_for_model(Comment)

    Like.objects.create(user=liker, content_type=content_type, object_id=comment.id)

    row = PointTransaction.objects.get(
        user=comment_author,
        reason=PointTransaction.REASON_LIKE,
    )
    assert row.amount == 1
    assert row.post == post
    assert row.comment == comment


@pytest.mark.django_db
def test_self_like_does_not_award_points(create_user, board):
    create_rule("liked", 1)
    author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    content_type = ContentType.objects.get_for_model(Post)

    Like.objects.create(user=author, content_type=content_type, object_id=post.id)

    assert PointTransaction.objects.filter(reason=PointTransaction.REASON_LIKE).count() == 0


@pytest.mark.django_db
def test_deleting_like_does_not_create_negative_transaction(create_user, board):
    create_rule("liked", 1)
    author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    content_type = ContentType.objects.get_for_model(Post)
    like = Like.objects.create(user=liker, content_type=content_type, object_id=post.id)

    like.delete()

    assert PointTransaction.objects.filter(reason=PointTransaction.REASON_LIKE).count() == 1
    assert PointTransaction.objects.filter(amount__lt=0).count() == 0


@pytest.mark.django_db
def test_featured_post_awards_points_once(create_user, board):
    create_rule("featured", 10)
    author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)

    post.is_featured = True
    post.save()
    post.title = "再次保存"
    post.save()

    rows = PointTransaction.objects.filter(
        user=author,
        reason=PointTransaction.REASON_FEATURED,
    )
    assert rows.count() == 1
    assert rows.get().amount == 10


@pytest.mark.django_db
def test_disabled_rule_does_not_award_points(create_user, board):
    create_rule("post", 5, enabled=False)
    author = create_user()

    Post.objects.create(title="帖子", body="内容", author=author, board=board)

    assert PointTransaction.objects.count() == 0


@pytest.mark.django_db
def test_comment_without_rule_does_not_award_points(create_user, board):
    post_author = create_user()
    comment_author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=post_author, board=board)

    Comment.objects.create(post=post, author=comment_author, body="评论")

    assert PointTransaction.objects.count() == 0


@pytest.mark.django_db
def test_like_without_rule_does_not_award_points(create_user, board):
    author = create_user()
    liker = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)
    content_type = ContentType.objects.get_for_model(Post)

    Like.objects.create(user=liker, content_type=content_type, object_id=post.id)

    assert PointTransaction.objects.count() == 0


@pytest.mark.django_db
def test_like_with_missing_target_does_not_award_points(create_user):
    liker = create_user()
    content_type = ContentType.objects.get_for_model(Post)

    Like.objects.create(user=liker, content_type=content_type, object_id=999999)

    assert PointTransaction.objects.count() == 0


@pytest.mark.django_db
def test_featured_without_rule_does_not_award_points(create_user, board):
    author = create_user()
    post = Post.objects.create(title="帖子", body="内容", author=author, board=board)

    post.is_featured = True
    post.save()

    assert PointTransaction.objects.count() == 0
