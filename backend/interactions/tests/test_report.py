from interactions.models import Report


class TestReport:
    endpoint = "/api/interactions/report/"

    def test_report_post(self, authenticated_client, post):
        resp = authenticated_client.post(self.endpoint, {"post": post.id, "reason": "违规内容"})
        assert resp.status_code == 201
        assert Report.objects.count() == 1
        assert Report.objects.first().status == "pending"

    def test_report_comment(self, authenticated_client, comment):
        resp = authenticated_client.post(
            self.endpoint, {"comment": comment.id, "reason": "恶意攻击"}
        )
        assert resp.status_code == 201

    def test_report_requires_reason(self, authenticated_client, post):
        resp = authenticated_client.post(self.endpoint, {"post": post.id})
        assert resp.status_code == 400

    def test_report_must_specify_target(self, authenticated_client):
        resp = authenticated_client.post(self.endpoint, {"reason": "违规"})
        assert resp.status_code == 400

    def test_cannot_report_both_post_and_comment(self, authenticated_client, post, comment):
        resp = authenticated_client.post(
            self.endpoint,
            {"post": post.id, "comment": comment.id, "reason": "违规"},
        )
        assert resp.status_code == 400

    def test_duplicate_pending_report(self, authenticated_client, post):
        authenticated_client.post(self.endpoint, {"post": post.id, "reason": "违规内容"})
        resp = authenticated_client.post(self.endpoint, {"post": post.id, "reason": "再次举报"})
        assert resp.json()["code"] == 1002
        assert Report.objects.count() == 1

    def test_report_requires_auth(self, api_client, post):
        resp = api_client.post(self.endpoint, {"post": post.id, "reason": "违规"})
        assert resp.status_code == 401
