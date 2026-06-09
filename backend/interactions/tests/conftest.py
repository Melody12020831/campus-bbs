import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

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
