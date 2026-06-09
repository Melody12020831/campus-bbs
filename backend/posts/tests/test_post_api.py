from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework import status

from posts.models import Comment, Post


@pytest.mark.django_db
class TestPostApi:
    def test_unauthenticated_user_cannot_create_post(self, api_client, board):
        response = api_client.post(
            "/api/posts/",
            {"title": "未登录发帖", "body": "这条不应该创建", "board_id": board.id},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert not Post.objects.filter(title="未登录发帖").exists()

    def test_create_post_uses_authenticated_user(self, authenticated_client, board):
        client, user = authenticated_client
        response = client.post(
            "/api/posts/",
            {"title": "新的帖子", "body": "帖子内容", "board_id": board.id},
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["code"] == 0
        created_post = Post.objects.get(title="新的帖子")
        assert created_post.author == user

    def test_create_post_accepts_draft_and_anonymous_flags(self, authenticated_client, board):
        client, user = authenticated_client
        response = client.post(
            "/api/posts/",
            {
                "title": "草稿匿名帖",
                "body": "草稿内容",
                "board_id": board.id,
                "is_anonymous": True,
                "is_draft": True,
            },
        )
        assert response.status_code == status.HTTP_201_CREATED
        created_post = Post.objects.get(title="草稿匿名帖")
        assert created_post.author == user
        assert created_post.is_anonymous is True
        assert created_post.is_draft is True

    def test_list_posts_returns_summary(self, api_client, post):
        Comment.objects.create(post=post, author=post.author, body="列表回复")
        response = api_client.get("/api/posts/")
        assert response.status_code == status.HTTP_200_OK
        result = response.data["data"]["results"][0]
        assert result["title"] == post.title
        assert "excerpt" in result
        assert "body" not in result
        assert result["board"]["slug"] == post.board.slug
        assert result["comment_count"] == 1

    def test_anonymous_post_hides_author(self, api_client, board, create_user):
        author = create_user(student_id="ANON001", username="anonymous_user")
        Post.objects.create(
            title="匿名帖", body="匿名内容", author=author, board=board, is_anonymous=True
        )
        response = api_client.get("/api/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["results"][0]["author"] is None

    def test_board_filter_limits_post_list(self, api_client, board, create_user):
        from posts.models import Board

        author = create_user(student_id="FILTER001", username="filter_author")
        other_board = Board.objects.create(name="失物招领", slug="lost-found")
        Post.objects.create(title="校园生活帖", body="A", author=author, board=board)
        Post.objects.create(title="失物招领帖", body="B", author=author, board=other_board)

        response = api_client.get(f"/api/posts/?board={board.slug}")
        titles = [item["title"] for item in response.data["data"]["results"]]
        assert response.status_code == status.HTTP_200_OK
        assert titles == ["校园生活帖"]

    def test_public_post_list_excludes_drafts_for_everyone(self, api_client, board, create_user):
        author = create_user(student_id="DRAFT001", username="draft_author")
        other_user = create_user(student_id="DRAFT002", username="draft_reader")
        draft = Post.objects.create(
            title="作者草稿", body="草稿内容", author=author, board=board, is_draft=True
        )

        anonymous_response = api_client.get("/api/posts/")
        assert draft.title not in [
            item["title"] for item in anonymous_response.data["data"]["results"]
        ]

        api_client.force_authenticate(user=other_user)
        other_response = api_client.get("/api/posts/")
        assert draft.title not in [item["title"] for item in other_response.data["data"]["results"]]

        api_client.force_authenticate(user=author)
        author_response = api_client.get("/api/posts/")
        assert draft.title not in [
            item["title"] for item in author_response.data["data"]["results"]
        ]

    def test_author_can_fetch_own_drafts_with_explicit_filter(self, api_client, board, create_user):
        author = create_user(student_id="DRAFT003", username="draft_author_2")
        other_user = create_user(student_id="DRAFT004", username="draft_reader_2")
        draft = Post.objects.create(
            title="显式草稿", body="草稿内容", author=author, board=board, is_draft=True
        )

        api_client.force_authenticate(user=author)
        author_response = api_client.get(f"/api/posts/?author={author.id}&is_draft=true")
        assert draft.title in [item["title"] for item in author_response.data["data"]["results"]]

        api_client.force_authenticate(user=other_user)
        other_response = api_client.get(f"/api/posts/?author={author.id}&is_draft=true")
        assert draft.title not in [item["title"] for item in other_response.data["data"]["results"]]

    def test_pagination_uses_twenty_items_by_default(self, api_client, board, create_user):
        author = create_user(student_id="PAGE001", username="page_author")
        for index in range(25):
            Post.objects.create(
                title=f"分页帖子 {index:02d}", body="分页内容", author=author, board=board
            )
        response = api_client.get("/api/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["count"] == 25
        assert len(response.data["data"]["results"]) == 20
        assert response.data["data"]["next"] is not None

    def test_page_size_query_param_can_reduce_page_size(self, api_client, board, create_user):
        author = create_user(student_id="PAGES001", username="page_size_author")
        for index in range(6):
            Post.objects.create(
                title=f"自定义分页 {index}", body="分页内容", author=author, board=board
            )
        response = api_client.get("/api/posts/?page_size=3")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["count"] == 6
        assert len(response.data["data"]["results"]) == 3

    def test_sort_by_reply_count(self, api_client, board, create_user):
        author = create_user(student_id="REPLY001", username="reply_author")
        post_without_reply = Post.objects.create(
            title="无回复", body="A", author=author, board=board
        )
        post_with_reply = Post.objects.create(title="多回复", body="B", author=author, board=board)
        Comment.objects.create(post=post_with_reply, author=author, body="回复 1")
        Comment.objects.create(post=post_with_reply, author=author, body="回复 2")

        response = api_client.get("/api/posts/?ordering=replies")
        titles = [item["title"] for item in response.data["data"]["results"]]
        assert response.status_code == status.HTTP_200_OK
        assert titles.index(post_with_reply.title) < titles.index(post_without_reply.title)

    def test_sort_by_hot_score(self, api_client, board, create_user):
        author = create_user(student_id="HOT001", username="hot_author")
        quiet_post = Post.objects.create(
            title="冷门帖", body="A", author=author, board=board, view_count=1
        )
        hot_post = Post.objects.create(
            title="热门帖", body="B", author=author, board=board, view_count=20
        )

        response = api_client.get("/api/posts/?ordering=hot")
        titles = [item["title"] for item in response.data["data"]["results"]]
        assert response.status_code == status.HTTP_200_OK
        assert titles.index(hot_post.title) < titles.index(quiet_post.title)

    def test_pinned_post_stays_first_when_sorting(self, api_client, board, create_user):
        author = create_user(student_id="PIN001", username="pin_author")
        Post.objects.create(
            title="普通高热帖", body="A", author=author, board=board, view_count=100
        )
        pinned_post = Post.objects.create(
            title="置顶帖", body="B", author=author, board=board, is_pinned=True
        )

        response = api_client.get("/api/posts/?ordering=hot")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["results"][0]["title"] == pinned_post.title

    def test_detail_increments_view_count(self, api_client, post):
        response = api_client.get(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        post.refresh_from_db()
        assert post.view_count == 1
        assert response.data["data"]["body"] == post.body

    def test_author_can_update_post(self, api_client, post):
        api_client.force_authenticate(user=post.author)
        response = api_client.patch(f"/api/posts/{post.id}/", {"title": "更新后的标题"})
        assert response.status_code == status.HTTP_200_OK
        post.refresh_from_db()
        assert post.title == "更新后的标题"

    def test_author_can_delete_post(self, api_client, post):
        api_client.force_authenticate(user=post.author)
        response = api_client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert not Post.objects.filter(pk=post.pk).exists()

    def test_other_user_cannot_update_post(self, api_client, post, create_user):
        other_user = create_user(student_id="OTHER001", username="other_user")
        api_client.force_authenticate(user=other_user)
        response = api_client.patch(f"/api/posts/{post.id}/", {"title": "越权更新"})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_old_post_cannot_be_edited(self, api_client, post):
        Post.objects.filter(pk=post.pk).update(created_at=timezone.now() - timedelta(hours=1))
        api_client.force_authenticate(user=post.author)
        response = api_client.patch(f"/api/posts/{post.id}/", {"title": "超时更新"})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_old_post_can_still_be_deleted_by_author(self, api_client, post):
        Post.objects.filter(pk=post.pk).update(created_at=timezone.now() - timedelta(hours=1))
        api_client.force_authenticate(user=post.author)
        response = api_client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert not Post.objects.filter(pk=post.pk).exists()
