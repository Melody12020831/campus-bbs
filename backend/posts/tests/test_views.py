import pytest
from rest_framework import status
from posts.models import Post, Category


@pytest.mark.django_db
class TestPostList:
    def test_list_posts(self, authenticated_client):
        client, user = authenticated_client
        Post.objects.create(title="Post 1", body="body", author=user)
        Post.objects.create(title="Post 2", body="body", author=user)
        response = client.get("/api/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2

    def test_create_post(self, authenticated_client):
        client, user = authenticated_client
        data = {"title": "New Post", "body": "Hello world"}
        response = client.post("/api/posts/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Post.objects.filter(title="New Post", author=user).exists()

    def test_create_post_unauthenticated(self, api_client):
        response = api_client.post("/api/posts/", {"title": "X", "body": "Y"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestPostDetail:
    def test_get_post(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Test", body="body", author=user)
        response = client.get(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Test"

    def test_anonymous_post_hides_author(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Anon", body="secret", author=user, is_anonymous=True)
        response = client.get(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["author"] is None

    def test_delete_own_post(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Mine", body="body", author=user)
        response = client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_cannot_delete_others_post(self, authenticated_client, create_user):
        client, _ = authenticated_client
        other = create_user(student_id="2024999")
        post = Post.objects.create(title="Theirs", body="body", author=other)
        response = client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestLike:
    def test_toggle_like(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Likeable", body="body", author=user)
        response = client.post(f"/api/posts/{post.id}/like/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["liked"] is True
        response = client.post(f"/api/posts/{post.id}/like/")
        assert response.data["liked"] is False
