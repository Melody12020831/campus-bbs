from interactions.models import Follow


class TestFollow:
    endpoint = "/api/interactions/follow/"

    def test_follow_user(self, authenticated_client, create_user):
        target = create_user()
        resp = authenticated_client.post(self.endpoint, {"user_id": target.id})
        assert resp.status_code == 200
        assert resp.json()["data"]["followed"] is True
        assert Follow.objects.count() == 1

    def test_unfollow_user(self, authenticated_client, create_user):
        target = create_user()
        authenticated_client.post(self.endpoint, {"user_id": target.id})
        resp = authenticated_client.post(self.endpoint, {"user_id": target.id})
        assert resp.json()["data"]["followed"] is False
        assert Follow.objects.count() == 0

    def test_cannot_follow_self(self, authenticated_client, user):
        resp = authenticated_client.post(self.endpoint, {"user_id": user.id})
        assert resp.status_code == 400

    def test_follow_nonexistent_user(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"user_id": 99999})
        assert resp.status_code == 400

    def test_follow_requires_auth(self, api_client, user):
        resp = api_client.post(self.endpoint, {"user_id": user.id})
        assert resp.status_code == 401

    def test_following_list(self, authenticated_client, create_user):
        target_a = create_user()
        target_b = create_user()
        authenticated_client.post(self.endpoint, {"user_id": target_a.id})
        authenticated_client.post(self.endpoint, {"user_id": target_b.id})
        resp = authenticated_client.get("/api/interactions/following/")
        assert resp.status_code == 200
        assert len(resp.json()["data"]) == 2

    def test_follower_list(self, api_client, create_user):
        target = create_user()
        follower_a = create_user()
        follower_b = create_user()
        api_client.force_authenticate(user=follower_a)
        api_client.post(self.endpoint, {"user_id": target.id})
        api_client.force_authenticate(user=follower_b)
        api_client.post(self.endpoint, {"user_id": target.id})
        api_client.force_authenticate(user=target)
        resp = api_client.get("/api/interactions/followers/")
        assert resp.status_code == 200
        assert len(resp.json()["data"]) == 2
