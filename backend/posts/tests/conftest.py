import pytest

from posts.models import Board, Post


@pytest.fixture
def board(db, create_user):
    moderator = create_user(student_id="MOD001", username="moderator")
    return Board.objects.create(
        name="校园生活",
        slug="campus-life",
        description="校园生活讨论区",
        rules="友善讨论",
        moderator=moderator,
    )


@pytest.fixture
def post(db, board, create_user):
    author = create_user(student_id="POST001", username="post_author")
    return Post.objects.create(
        title="第一篇帖子",
        body="这里是帖子正文",
        author=author,
        board=board,
    )
