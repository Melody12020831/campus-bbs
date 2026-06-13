from interactions.models import Notification
from posts.models import Post


class TestLikeNotificationSignals:
    def test_like_post_creates_notification(self, api_client, create_user, board):
        author = create_user()
        liker = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=liker)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})
        notif = Notification.objects.get(recipient=author)
        assert notif.type == "like"
        assert notif.sender == liker
        assert notif.post == p

    def test_like_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=author)
        api_client.post("/api/interactions/like/", {"target_type": "post", "target_id": p.id})
        assert Notification.objects.count() == 0


class TestCommentNotificationSignals:
    def test_comment_creates_notification(self, api_client, create_user, board):
        author = create_user()
        commenter = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=commenter)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "good post"})
        notif = Notification.objects.get(recipient=author)
        assert notif.type == "comment"
        assert notif.sender == commenter

    def test_reply_creates_notification_for_parent_author(self, api_client, create_user, board):
        post_author = create_user()
        commenter = create_user()
        replier = create_user()
        p = Post.objects.create(title="t", body="b", author=post_author, board=board)
        api_client.force_authenticate(user=commenter)
        resp = api_client.post(f"/api/posts/{p.id}/comments/", {"body": "comment"})
        comment_id = resp.json()["data"]["id"]
        Notification.objects.all().delete()
        api_client.force_authenticate(user=replier)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "reply", "parent": comment_id})
        types = set(Notification.objects.values_list("type", flat=True))
        assert "reply" in types
        reply_notif = Notification.objects.get(type="reply")
        assert reply_notif.recipient == commenter
        assert reply_notif.sender == replier

    def test_comment_on_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=author)
        api_client.post(f"/api/posts/{p.id}/comments/", {"body": "self comment"})
        assert Notification.objects.count() == 0


class TestFavoriteNotificationSignals:
    def test_favorite_creates_notification(self, api_client, create_user, board):
        author = create_user()
        collector = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=collector)
        api_client.post("/api/interactions/favorites/", {"post": p.id})
        notif = Notification.objects.get(recipient=author)
        assert notif.type == "favorite"
        assert notif.sender == collector
        assert notif.post == p

    def test_favorite_own_post_no_notification(self, api_client, create_user, board):
        author = create_user()
        p = Post.objects.create(title="t", body="b", author=author, board=board)
        api_client.force_authenticate(user=author)
        api_client.post("/api/interactions/favorites/", {"post": p.id})
        assert Notification.objects.count() == 0


class TestFollowNotificationSignal:
    def test_follow_creates_notification(self, api_client, create_user):
        target = create_user()
        follower = create_user()
        api_client.force_authenticate(user=follower)
        api_client.post("/api/interactions/follow/", {"user_id": target.id})
        notif = Notification.objects.get(recipient=target)
        assert notif.type == "follow"
        assert notif.sender == follower
