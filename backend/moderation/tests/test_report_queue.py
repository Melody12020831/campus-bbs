"""
moderation 举报队列 API 测试。

验证举报列表、处理举报等接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from interactions.models import Notification, Report
from posts.models import Board, Comment, Post

User = get_user_model()


@pytest.fixture
def board(db):
    """创建一个测试板块。"""
    return Board.objects.create(
        name="举报测试板块",
        slug="report-board",
        description="举报测试板块描述",
    )


@pytest.fixture
def post(db, board, create_user):
    """创建一个测试帖子。"""
    author = create_user(student_id="RP_POST", username="post_author")
    return Post.objects.create(
        title="被举报的帖子",
        body="帖子内容",
        author=author,
        board=board,
    )


@pytest.fixture
def admin_user(db, create_user):
    """创建管理员用户。"""
    return create_user(
        student_id="ADMIN_RP",
        username="report_admin",
        role="admin",
        is_staff=True,
    )


@pytest.fixture
def sample_report(db, create_user, post):
    """创建一个测试举报。"""
    reporter = create_user(student_id="RP_REP", username="reporter")
    return Report.objects.create(
        reporter=reporter,
        post=post,
        reason="违规内容",
    )


@pytest.mark.django_db
class TestAdminReportList:
    """测试举报列表"""

    def test_admin_can_list_reports(self, api_client, admin_user, sample_report):
        """
        验证：管理员可以查看举报列表。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_report: 测试举报夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/reports/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1

    def test_filter_by_status(self, api_client, admin_user, sample_report):
        """
        验证：支持按状态筛选举报。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_report: 测试举报夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/reports/?status=pending")
        assert all(r["status"] == "pending" for r in response.data["data"])

    def test_unauthenticated_cannot_list(self, api_client):
        """
        验证：未登录用户无法查看举报列表。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/reports/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_list(self, api_client, create_user):
        """
        验证：普通用户无法查看举报列表。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_RP1", username="normal_rp1", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/reports/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminReportUpdate:
    """测试处理举报"""

    def test_admin_can_resolve_report(self, api_client, admin_user, sample_report):
        """
        验证：管理员可以通过举报。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_report: 测试举报夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_report.refresh_from_db()
        assert sample_report.status == "resolved"
        assert Notification.objects.filter(
            recipient=sample_report.reporter,
            type=Notification.TYPE_SYSTEM,
        ).exists()

    def test_admin_can_dismiss_report(self, api_client, admin_user, sample_report):
        """
        验证：管理员可以驳回举报。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_report: 测试举报夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "dismissed"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_report.refresh_from_db()
        assert sample_report.status == "dismissed"
        assert Notification.objects.filter(
            recipient=sample_report.reporter,
            type=Notification.TYPE_SYSTEM,
        ).exists()

    def test_resolve_report_can_delete_reported_post(self, api_client, admin_user, sample_report):
        api_client.force_authenticate(user=admin_user)
        post_id = sample_report.post_id

        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved", "action": "delete_post", "resolution_note": "违规"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert not Post.objects.filter(pk=post_id).exists()
        assert Notification.objects.filter(
            recipient=sample_report.reporter,
            type=Notification.TYPE_SYSTEM,
        ).exists()

    def test_resolve_report_can_delete_reported_comment(
        self, api_client, admin_user, create_user, post
    ):
        reporter = create_user(student_id="RP_REP_C", username="reporter_comment")
        comment = Comment.objects.create(post=post, author=post.author, body="违规评论")
        report = Report.objects.create(reporter=reporter, comment=comment, reason="违规")
        api_client.force_authenticate(user=admin_user)

        response = api_client.patch(
            f"/api/admin/reports/{report.id}/",
            {"status": "resolved", "action": "delete_comment", "resolution_note": "违规"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert not Comment.objects.filter(pk=comment.pk).exists()
        assert Notification.objects.filter(
            recipient=reporter,
            type=Notification.TYPE_SYSTEM,
        ).exists()

    def test_cannot_delete_comment_for_post_report(self, api_client, admin_user, sample_report):
        api_client.force_authenticate(user=admin_user)

        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved", "action": "delete_comment"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_update_invalid_status(self, api_client, admin_user, sample_report):
        """
        验证：使用无效状态值返回 400。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_report: 测试举报夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "invalid"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_update_nonexistent_report(self, api_client, admin_user):
        """
        验证：处理不存在的举报返回 404。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            "/api/admin/reports/99999/",
            {"status": "resolved"},
            format="json",
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_update(self, api_client, sample_report):
        """
        验证：未登录用户无法处理举报。

        参数:
            api_client: API 测试客户端
            sample_report: 测试举报夹具
        """
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_update(self, api_client, create_user, sample_report):
        """
        验证：普通用户无法处理举报。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_report: 测试举报夹具
        """
        normal = create_user(student_id="NORM_RP2", username="normal_rp2", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestModeratorReports:
    """测试版主的举报管理权限"""

    @pytest.fixture
    def moderator(self, db, create_user):
        return create_user(
            student_id="MOD_RP",
            username="mod_report",
            role="moderator",
        )

    @pytest.fixture
    def board(self, db, moderator):
        return Board.objects.create(
            name="版主管辖板块",
            slug="mod-report-board",
            description="版主测试板块",
            moderator=moderator,
        )

    def test_moderator_can_list_reports(self, api_client, moderator, sample_report):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/reports/")
        assert response.status_code == 200
        assert len(response.data["data"]) >= 1

    def test_moderator_cannot_list_other_reports(self, api_client, moderator, create_user):
        other_board = Board.objects.create(name="其他板块", slug="other-board")
        other_post = Post.objects.create(
            title="其他帖子", body="...", author=create_user(student_id="RP_OTH", username="other"),
            board=other_board,
        )
        other_report = Report.objects.create(
            reporter=create_user(student_id="RP_RO", username="reporter_other"),
            post=other_post, reason="test",
        )
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/reports/")
        ids = [r["id"] for r in response.data["data"]]
        assert other_report.id not in ids

    def test_moderator_can_resolve_report(self, api_client, moderator, sample_report):
        api_client.force_authenticate(user=moderator)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "resolved"},
            format="json",
        )
        assert response.status_code == 200
        sample_report.refresh_from_db()
        assert sample_report.status == "resolved"

    def test_moderator_can_dismiss_report(self, api_client, moderator, sample_report):
        api_client.force_authenticate(user=moderator)
        response = api_client.patch(
            f"/api/admin/reports/{sample_report.id}/",
            {"status": "dismissed"},
            format="json",
        )
        assert response.status_code == 200
        sample_report.refresh_from_db()
        assert sample_report.status == "dismissed"
