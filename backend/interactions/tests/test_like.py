class TestLikeToggle:
    endpoint = "/api/interactions/like/"

    def test_like_post(self, authenticated_client, post):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["liked"] is True
        assert data["like_count"] == 1

    def test_unlike_post(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"target_type": "post", "target_id": post.id})
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "post", "target_id": post.id}
        )
        data = resp.json()["data"]
        assert data["liked"] is False
        assert data["like_count"] == 0

    def test_like_comment(self, authenticated_client, comment):
        resp = authenticated_client.post(
            self.endpoint, {"target_type": "comment", "target_id": comment.id}
        )
        data = resp.json()["data"]
        assert data["liked"] is True
        assert data["like_count"] == 1

    def test_like_nonexistent_target(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"target_type": "post", "target_id": 99999})
        assert resp.status_code == 400

    def test_like_invalid_type(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"target_type": "invalid", "target_id": 1})
        assert resp.status_code == 400

    def test_like_requires_auth(self, api_client, post):
        resp = api_client.post(self.endpoint, {"target_type": "post", "target_id": post.id})
        assert resp.status_code == 401

    def test_multiple_users_like(self, api_client, create_user, post):
        user_a = create_user()
        user_b = create_user()
        api_client.force_authenticate(user=user_a)
        api_client.post(self.endpoint, {"target_type": "post", "target_id": post.id})
        api_client.force_authenticate(user=user_b)
        resp = api_client.post(self.endpoint, {"target_type": "post", "target_id": post.id})
        data = resp.json()["data"]
        assert data["like_count"] == 2
