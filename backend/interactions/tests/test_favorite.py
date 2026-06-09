from interactions.models import Favorite
from posts.models import Post


class TestFavorite:
    endpoint = "/api/interactions/favorites/"

    def test_add_favorite(self, authenticated_client, post):
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 201
        assert resp.json()["data"]["post"] == post.id
        assert resp.json()["data"]["post_title"] == post.title

    def test_duplicate_favorite(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.json()["code"] == 1001
        assert Favorite.objects.filter(post=post).count() == 1

    def test_list_favorites(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        resp = authenticated_client.get(self.endpoint)
        assert resp.status_code == 200
        assert resp.json()["data"]["count"] == 1
        assert len(resp.json()["data"]["results"]) == 1

    def test_remove_favorite(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id})
        fav = Favorite.objects.get(post=post)
        resp = authenticated_client.delete(f"{self.endpoint}{fav.id}/")
        assert resp.status_code == 200
        assert Favorite.objects.count() == 0

    def test_favorite_requires_auth(self, api_client, post):
        resp = api_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 401

    def test_cannot_favorite_draft(self, authenticated_client, user, board):
        draft = Post.objects.create(
            title="草稿", body="内容", author=user, board=board, is_draft=True
        )
        resp = authenticated_client.post(self.endpoint, {"post": draft.id})
        assert resp.status_code == 400

    def test_only_see_own_favorites(self, api_client, create_user, post):
        user_a = create_user()
        user_b = create_user()
        api_client.force_authenticate(user=user_a)
        api_client.post(self.endpoint, {"post": post.id})
        api_client.force_authenticate(user=user_b)
        resp = api_client.get(self.endpoint)
        assert resp.json()["data"]["count"] == 0
