"""
moderation 审计日志 API 测试。

验证审计日志自动记录和查询接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from moderation.models import AuditLog
from posts.models import Board

User = get_user_model()


@pytest.fixture
def board(db):
    """创建一个测试板块。"""
    return Board.objects.create(
        name="测试板块",
        slug="test-board",
        description="测试板块描述",
    )


@pytest.fixture
def sample_board(db):
    """创建一个测试板块（别名，与板块管理测试保持一致）。"""
    return Board.objects.create(
        name="审计测试板块",
        slug="audit-board",
        description="审计测试板块描述",
    )


@pytest.fixture
def admin_user(db, create_user):
    """创建管理员用户。"""
    return create_user(
        student_id="ADMIN_AL",
        username="audit_admin",
        role="admin",
        is_staff=True,
    )


@pytest.mark.django_db
class TestAuditLogAutoRecording:
    """测试审计日志自动记录"""

    def test_ban_user_creates_audit_log(self, api_client, admin_user, create_user):
        """
        验证：封禁用户会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
        """
        target = create_user(student_id="AL_BAN", username="ban_test")
        api_client.force_authenticate(user=admin_user)
        api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"reason": "违规", "expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert AuditLog.objects.filter(action="ban_user", target_id=target.id).exists()

    def test_unban_creates_audit_log(self, api_client, admin_user, create_user):
        """
        验证：解禁用户会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
        """
        from accounts.models import BanRecord

        target = create_user(student_id="AL_UNBAN", username="unban_test")
        record = BanRecord.objects.create(
            user=target,
            moderator=admin_user,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
            is_active=True,
        )
        api_client.force_authenticate(user=admin_user)
        api_client.patch(f"/api/admin/ban-records/{record.id}/unban/")
        assert AuditLog.objects.filter(action="unban_user").exists()

    def test_change_role_creates_audit_log(self, api_client, admin_user, create_user):
        """
        验证：变更角色会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
        """
        target = create_user(student_id="AL_ROLE", username="role_test")
        api_client.force_authenticate(user=admin_user)
        api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "moderator"},
            format="json",
        )
        assert AuditLog.objects.filter(action="change_role", target_id=target.id).exists()

    def test_delete_post_creates_audit_log(self, api_client, admin_user, board, create_user):
        """
        验证：删除帖子会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            create_user: 创建用户夹具
        """
        from posts.models import Post

        author = create_user(student_id="AL_POST", username="post_test")
        post = Post.objects.create(title="待删帖子", body="...", author=author, board=board)
        api_client.force_authenticate(user=admin_user)
        api_client.delete(f"/api/admin/posts/{post.id}/")
        assert AuditLog.objects.filter(action="delete_post", target_id=post.id).exists()

    def test_pin_post_creates_audit_log(self, api_client, admin_user, board, create_user):
        """
        验证：置顶帖子会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            create_user: 创建用户夹具
        """
        from posts.models import Post

        author = create_user(student_id="AL_PIN", username="pin_test")
        post = Post.objects.create(title="置顶测试", body="...", author=author, board=board)
        api_client.force_authenticate(user=admin_user)
        api_client.patch(f"/api/admin/posts/{post.id}/pin/", {"is_pinned": True}, format="json")
        assert AuditLog.objects.filter(action="pin_post", target_id=post.id).exists()

    def test_delete_comment_creates_audit_log(self, api_client, admin_user, board, create_user):
        """
        验证：删除回帖会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            create_user: 创建用户夹具
        """
        from posts.models import Comment, Post

        author = create_user(student_id="AL_CMT", username="cmt_test")
        post = Post.objects.create(title="评论测试", body="...", author=author, board=board)
        comment = Comment.objects.create(post=post, author=author, body="待删回帖")
        api_client.force_authenticate(user=admin_user)
        api_client.delete(f"/api/admin/comments/{comment.id}/")
        assert AuditLog.objects.filter(action="delete_comment", target_id=comment.id).exists()

    def test_assign_moderator_creates_audit_log(
        self, api_client, admin_user, create_user, sample_board
    ):
        """
        验证：任命版主会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
            sample_board: 板块夹具
        """
        moderator = create_user(student_id="AL_MOD", username="mod_test", role="moderator")
        api_client.force_authenticate(user=admin_user)
        api_client.patch(
            f"/api/admin/boards/{sample_board.slug}/moderator/",
            {"moderator_id": moderator.id},
            format="json",
        )
        assert AuditLog.objects.filter(action="assign_moderator").exists()

    def test_delete_board_creates_audit_log(self, api_client, admin_user, sample_board):
        """
        验证：删除板块会自动创建审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_board: 板块夹具
        """
        api_client.force_authenticate(user=admin_user)
        api_client.delete(f"/api/admin/boards/{sample_board.slug}/")
        assert AuditLog.objects.filter(action="delete_board").exists()


@pytest.mark.django_db
class TestAuditLogQuery:
    """测试审计日志查询接口"""

    def test_admin_can_list_audit_logs(self, api_client, admin_user):
        """
        验证：管理员可以查看审计日志列表。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        AuditLog.objects.create(operator=admin_user, action="test", target_type="user", target_id=1)
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/audit-logs/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1

    def test_filter_by_action(self, api_client, admin_user):
        """
        验证：支持按操作类型筛选审计日志。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        AuditLog.objects.create(
            operator=admin_user, action="ban_user", target_type="user", target_id=1
        )
        AuditLog.objects.create(
            operator=admin_user, action="delete_post", target_type="post", target_id=2
        )
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/audit-logs/?action=ban_user")
        assert len(response.data["data"]) == 1
        assert response.data["data"][0]["action"] == "ban_user"

    def test_normal_user_cannot_view_logs(self, api_client, create_user):
        """
        验证：普通用户无法查看审计日志。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_AL", username="normal_al", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/audit-logs/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_cannot_view_logs(self, api_client):
        """
        验证：未登录用户无法查看审计日志。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/audit-logs/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestModeratorAuditLog:
    """测试版主查看审计日志"""

    @pytest.fixture
    def moderator(self, db, create_user):
        return create_user(
            student_id="MOD_AL",
            username="mod_audit_log",
            role="moderator",
        )

    def test_moderator_can_list_audit_logs(self, api_client, moderator):
        from moderation.models import AuditLog

        AuditLog.objects.create(operator=None, action="test", target_type="user", target_id=1)
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/audit-logs/")
        assert response.status_code == 200
        assert len(response.data["data"]) >= 1
