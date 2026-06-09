from interactions.models import Notification
from posts.models import Post


class TestNotificationAPI:
    endpoint = "/api/interactions/notifications/"

    def test_list_notifications(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})
        api_client.force_authenticate(user=author)
        resp = api_client.get(self.endpoint)
        assert resp.status_code == 200
        assert resp.json()["data"]["count"] == 1
        assert resp.json()["data"]["unread_count"] == 1

    def test_filter_unread(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})
        Notification.objects.create(recipient=author, sender=liker, type="system", is_read=True)
        api_client.force_authenticate(user=author)
        resp = api_client.get(f"{self.endpoint}?is_read=false")
        assert resp.json()["data"]["count"] == 1

    def test_mark_single_read(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})
        notif = Notification.objects.get(recipient=author)
        api_client.force_authenticate(user=author)
        resp = api_client.post(f"/api/interactions/notifications/{notif.id}/read/")
        assert resp.status_code == 200
        notif.refresh_from_db()
        assert notif.is_read is True

    def test_mark_all_read(self, api_client, create_user):
        author = create_user()
        for _ in range(3):
            Notification.objects.create(recipient=author, type="system", is_read=False)
        api_client.force_authenticate(user=author)
        resp = api_client.post("/api/interactions/notifications/read-all/")
        assert resp.status_code == 200
        assert resp.json()["data"]["marked_count"] == 3
        assert Notification.objects.filter(recipient=author, is_read=False).count() == 0

    def test_cannot_see_others_notifications(self, api_client, create_user):
        user_a = create_user()
        user_b = create_user()
        Notification.objects.create(recipient=user_a, type="system")
        api_client.force_authenticate(user=user_b)
        resp = api_client.get(self.endpoint)
        assert resp.json()["data"]["count"] == 0

    def test_notification_requires_auth(self, api_client):
        resp = api_client.get(self.endpoint)
        assert resp.status_code == 401
