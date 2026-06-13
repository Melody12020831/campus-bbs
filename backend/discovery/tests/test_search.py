from types import SimpleNamespace

import pytest
from django.apps import apps
from django.urls import reverse
from rest_framework.test import APIClient

from discovery.utils import field_matches, post_matches, search_score


def has_post_model():
    try:
        apps.get_model("posts", "Post")
    except LookupError:
        return False
    return True


def test_empty_q_returns_400():
    response = APIClient().get(reverse("discovery-search"))

    assert response.status_code == 400
    assert "q" in response.data["detail"]


def test_search_dependency_missing_returns_clear_503():
    if has_post_model():
        pytest.skip("posts.Post exists; dependency-missing behavior is not applicable.")

    response = APIClient().get(reverse("discovery-search"), {"q": "campus"})

    assert response.status_code == 503
    assert "posts.Post" in response.data["detail"]


def test_field_matches_reports_field_offsets_and_escaped_snippet():
    matches = field_matches("Hello <script>alert(1)</script> Campus", "campus", "body")

    assert matches == [
        {
            "field": "body",
            "start": 32,
            "end": 38,
            "snippet": "Hello &lt;script&gt;alert(1)&lt;/script&gt; Campus",
        }
    ]


def test_post_matches_and_sqlite_style_score_find_title_and_body_hits():
    post = SimpleNamespace(title="Campus news", body="More campus updates for students")

    matches = post_matches(post, "campus")

    assert {match["field"] for match in matches} == {"title", "body"}
    assert search_score(post, "campus") == 3.0


@pytest.mark.skipif(not has_post_model(), reason="M2 posts.Post is not implemented in this workspace.")
def test_search_sqlite_fallback_title_body_no_results_and_filters():
    pytest.skip("Requires concrete M1/M2 factories once accounts.User and posts.Post/Board are implemented.")


@pytest.mark.django_db
@pytest.mark.skipif(not has_post_model(), reason="M2 posts.Post is not implemented in this workspace.")
def test_search_result_comment_count_matches_post_comments(create_user):
    from posts.models import Board, Comment, Post

    author = create_user(student_id="SEARCH001", username="search_author")
    board = Board.objects.create(name="搜索板块", slug="search-board")
    post = Post.objects.create(
        title="QA final search target",
        body="search body",
        author=author,
        board=board,
    )
    Comment.objects.create(post=post, author=author, body="第一条评论")

    response = APIClient().get(reverse("discovery-search"), {"q": "QA final"})

    assert response.status_code == 200
    results = response.data["results"] if "results" in response.data else response.data
    target = next(item for item in results if item["id"] == post.id)
    assert target["comment_count"] == 1
