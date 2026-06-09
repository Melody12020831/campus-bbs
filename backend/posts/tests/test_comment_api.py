import pytest
from django.core.exceptions import ValidationError
from rest_framework import status

from posts.models import Comment, Post


@pytest.mark.django_db
class TestCommentApi:
    def test_unauthenticated_user_cannot_create_comment(self, api_client, post):
        response = api_client.post(
            f"/api/posts/{post.id}/comments/",
            {"body": "未登录回复"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert not Comment.objects.filter(body="未登录回复").exists()

    def test_create_comment_for_post(self, authenticated_client, post):
        client, user = authenticated_client
        response = client.post(
            f"/api/posts/{post.id}/comments/",
            {"body": "第一条回复"},
        )
        assert response.status_code == status.HTTP_201_CREATED
        created_comment = Comment.objects.get(body="第一条回复")
        assert created_comment.post == post
        assert created_comment.author == user

    def test_create_comment_from_flat_endpoint_with_post_id(self, authenticated_client, post):
        client, user = authenticated_client
        response = client.post(
            "/api/posts/comments/",
            {"post_id": post.id, "body": "平铺入口回复"},
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Comment.objects.filter(post=post, author=user, body="平铺入口回复").exists()

    def test_comment_list_can_be_filtered_by_post(self, api_client, post, board, create_user):
        author = create_user(student_id="CLIST001", username="comment_list_author")
        other_post = Post.objects.create(title="其他帖子", body="B", author=author, board=board)
        Comment.objects.create(post=post, author=author, body="目标评论")
        Comment.objects.create(post=other_post, author=author, body="其他评论")

        response = api_client.get(f"/api/posts/comments/?post={post.id}")
        bodies = [item["body"] for item in response.data["data"]["results"]]
        assert response.status_code == status.HTTP_200_OK
        assert bodies == ["目标评论"]

    def test_nested_comment_and_quote_render_in_post_detail(self, authenticated_client, post):
        client, user = authenticated_client
        parent = Comment.objects.create(post=post, author=user, body="父评论")
        Comment.objects.create(post=post, author=user, parent=parent, quote=parent, body="子评论")

        response = client.get(f"/api/posts/{post.id}/")
        comments = response.data["data"]["comments"]
        assert len(comments) == 1
        assert comments[0]["body"] == "父评论"
        assert comments[0]["replies"][0]["body"] == "子评论"
        assert comments[0]["replies"][0]["quote"]["excerpt"] == "父评论"

    def test_anonymous_comment_and_quote_hide_author(self, authenticated_client, post):
        client, user = authenticated_client
        parent = Comment.objects.create(
            post=post, author=user, body="匿名父评论", is_anonymous=True
        )
        Comment.objects.create(
            post=post, author=user, parent=parent, quote=parent, body="引用匿名评论"
        )

        response = client.get(f"/api/posts/{post.id}/")
        parent_data = response.data["data"]["comments"][0]
        reply_data = parent_data["replies"][0]
        assert parent_data["author"] is None
        assert reply_data["quote"]["author"] is None

    def test_comment_parent_must_belong_to_same_post(
        self, authenticated_client, post, board, create_user
    ):
        client, user = authenticated_client
        another_post = Post.objects.create(
            title="另一篇帖子", body="另一篇正文", author=user, board=board
        )
        parent = Comment.objects.create(post=another_post, author=user, body="其他帖子评论")

        response = client.post(
            f"/api/posts/{post.id}/comments/",
            {"body": "错误楼中楼", "parent": parent.id},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_comment_quote_must_belong_to_same_post(self, authenticated_client, post, board):
        client, user = authenticated_client
        another_post = Post.objects.create(
            title="引用来源帖", body="另一篇正文", author=user, board=board
        )
        quote = Comment.objects.create(post=another_post, author=user, body="其他帖子引用")

        response = client.post(
            f"/api/posts/{post.id}/comments/",
            {"body": "错误引用", "quote_id": quote.id},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_create_comment_without_post(self, authenticated_client):
        client, _user = authenticated_client
        response = client.post("/api/posts/comments/", {"body": "没有帖子"})
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_cannot_comment_other_users_draft(self, api_client, board, create_user):
        author = create_user(student_id="CDRAFT001", username="comment_draft_author")
        other_user = create_user(student_id="CDRAFT002", username="comment_draft_reader")
        draft = Post.objects.create(
            title="别人的草稿", body="草稿正文", author=author, board=board, is_draft=True
        )
        api_client.force_authenticate(user=other_user)
        response = api_client.post(
            "/api/posts/comments/",
            {"post_id": draft.id, "body": "不应允许回复"},
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_author_can_update_comment(self, api_client, post):
        comment = Comment.objects.create(post=post, author=post.author, body="原评论")
        api_client.force_authenticate(user=post.author)
        response = api_client.patch(f"/api/posts/comments/{comment.id}/", {"body": "更新评论"})
        assert response.status_code == status.HTTP_200_OK
        comment.refresh_from_db()
        assert comment.body == "更新评论"

    def test_other_user_cannot_update_comment(self, api_client, post, create_user):
        other_user = create_user(student_id="COTHER001", username="comment_other")
        comment = Comment.objects.create(post=post, author=post.author, body="原评论")
        api_client.force_authenticate(user=other_user)
        response = api_client.patch(f"/api/posts/comments/{comment.id}/", {"body": "越权更新"})
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_cannot_move_comment_to_another_post(self, api_client, post, board):
        another_post = Post.objects.create(
            title="目标帖子", body="目标正文", author=post.author, board=board
        )
        comment = Comment.objects.create(post=post, author=post.author, body="原评论")
        api_client.force_authenticate(user=post.author)
        response = api_client.patch(
            f"/api/posts/comments/{comment.id}/",
            {"post_id": another_post.id},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_comment_model_rejects_self_parent_and_self_quote(self, post):
        comment = Comment.objects.create(post=post, author=post.author, body="自引用测试")
        comment.parent = comment
        with pytest.raises(ValidationError):
            comment.clean()

        comment.parent = None
        comment.quote = comment
        with pytest.raises(ValidationError):
            comment.clean()

    def test_author_can_delete_comment(self, api_client, post):
        comment = Comment.objects.create(post=post, author=post.author, body="待删除")
        api_client.force_authenticate(user=post.author)
        response = api_client.delete(f"/api/posts/comments/{comment.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert not Comment.objects.filter(pk=comment.pk).exists()
