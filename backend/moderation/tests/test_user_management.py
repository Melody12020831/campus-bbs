"""
moderation 用户管理 API 测试。

验证用户列表、搜索、详情、角色变更、封禁/解禁、封禁历史等接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestAdminUserList:
    """测试管理员获取用户列表"""

    def _create_admin(self, create_user):
        """创建管理员用户辅助方法"""
        return create_user(
            student_id="ADMIN01",
            username="admin",
            role="admin",
            is_staff=True,
        )

    def _create_moderator(self, create_user, student_id="MOD001"):
        """创建版主用户辅助方法"""
        return create_user(
            student_id=student_id,
            username=f"mod_{student_id}",
            role="moderator",
        )

    def test_admin_can_list_users(self, api_client, create_user):
        """
        验证：管理员可以获取用户列表，返回分页格式。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = self._create_admin(create_user)
        # 额外创建几个普通用户
        create_user(student_id="U001", username="user1")
        create_user(student_id="U002", username="user2")
        api_client.force_authenticate(user=admin)
        response = api_client.get("/api/admin/users/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert response.data["data"]["count"] >= 3

    def test_unauthenticated_user_cannot_list(self, api_client):
        """
        验证：未登录用户无法访问用户列表。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/users/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_list(self, api_client, create_user):
        """
        验证：普通用户无法访问用户列表。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal_user = create_user(student_id="NORMAL", username="normal", role="user")
        api_client.force_authenticate(user=normal_user)
        response = api_client.get("/api/admin/users/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_moderator_can_list_users(self, api_client, create_user):
        """
        验证：版主也可以获取用户列表。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        mod = self._create_moderator(create_user)
        api_client.force_authenticate(user=mod)
        response = api_client.get("/api/admin/users/")
        assert response.status_code == status.HTTP_200_OK

    def test_search_by_student_id(self, api_client, create_user):
        """
        验证：支持按学号搜索用户。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = self._create_admin(create_user)
        create_user(student_id="2024001", username="alice")
        create_user(student_id="2024002", username="bob")
        api_client.force_authenticate(user=admin)
        response = api_client.get("/api/admin/users/?search=2024001")
        assert response.status_code == 200
        results = response.data["data"]["results"]
        assert len(results) == 1
        assert results[0]["student_id"] == "2024001"

    def test_search_by_nickname(self, api_client, create_user):
        """
        验证：支持按昵称搜索用户。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = self._create_admin(create_user)
        create_user(student_id="S001", username="user_a", nickname="小明")
        create_user(student_id="S002", username="user_b", nickname="小红")
        api_client.force_authenticate(user=admin)
        response = api_client.get("/api/admin/users/?search=小明")
        assert response.status_code == 200
        results = response.data["data"]["results"]
        assert len(results) == 1
        assert results[0]["nickname"] == "小明"


@pytest.mark.django_db
class TestAdminUserDetail:
    """测试管理员查看用户详情"""

    def test_admin_can_view_user_detail(self, api_client, create_user):
        """
        验证：管理员可以查看指定用户的详情。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(student_id="ADM01", username="admin", role="admin", is_staff=True)
        target = create_user(student_id="T001", username="target_user")
        api_client.force_authenticate(user=admin)
        response = api_client.get(f"/api/admin/users/{target.id}/")
        assert response.status_code == 200
        assert response.data["data"]["student_id"] == "T001"

    def test_view_nonexistent_user_returns_404(self, api_client, create_user):
        """
        验证：查看不存在的用户返回 404。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(student_id="ADM02", username="admin2", role="admin", is_staff=True)
        api_client.force_authenticate(user=admin)
        response = api_client.get("/api/admin/users/99999/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_view_detail(self, api_client, create_user):
        """
        验证：未登录用户无法查看用户详情。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        target = create_user(student_id="T004", username="target4")
        response = api_client.get(f"/api/admin/users/{target.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_view_detail(self, api_client, create_user):
        """
        验证：普通用户无法查看用户详情。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM01", username="normal", role="user")
        target = create_user(student_id="T005", username="target5")
        api_client.force_authenticate(user=normal)
        response = api_client.get(f"/api/admin/users/{target.id}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestChangeRole:
    """测试角色变更"""

    def test_admin_can_change_role(self, api_client, create_user):
        """
        验证：管理员可以变更用户角色。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(student_id="ADM10", username="superadmin", role="admin", is_staff=True)
        target = create_user(student_id="T002", username="to_mod", role="user")
        api_client.force_authenticate(user=admin)
        response = api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "moderator"},
            format="json",
        )
        assert response.status_code == 200
        target.refresh_from_db()
        assert target.role == "moderator"

    def test_change_role_invalid_choice(self, api_client, create_user):
        """
        验证：使用无效的角色值会返回 400。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(student_id="ADM11", username="superadmin2", role="admin", is_staff=True)
        target = create_user(student_id="T003", username="to_change")
        api_client.force_authenticate(user=admin)
        response = api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "invalid_role"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_cannot_change_role(self, api_client, create_user):
        """
        验证：未登录用户无法变更角色。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        target = create_user(student_id="T006", username="target6")
        response = api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "moderator"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_change_role(self, api_client, create_user):
        """
        验证：普通用户无法变更角色。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM02", username="normal2", role="user")
        target = create_user(student_id="T007", username="target7")
        api_client.force_authenticate(user=normal)
        response = api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "moderator"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestUserBanHistory:
    """测试封禁历史查询"""

    def test_admin_can_view_ban_history(self, api_client, create_user):
        from accounts.models import BanRecord

        admin = create_user(
            student_id="ADM30", username="history_admin", role="admin", is_staff=True
        )
        target = create_user(student_id="B003", username="history_user")
        BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="违规1",
            expires_at="2026-12-31T23:59:59Z",
        )
        BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="违规2",
            expires_at="2026-12-31T23:59:59Z",
        )
        api_client.force_authenticate(user=admin)
        response = api_client.get(f"/api/admin/users/{target.id}/ban-history/")
        assert response.status_code == 200
        assert response.data["data"]["count"] == 2

    def test_unauthenticated_cannot_view_ban_history(self, api_client, create_user):
        """
        验证：未登录用户无法查看封禁历史。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        target = create_user(student_id="T008", username="target8")
        response = api_client.get(f"/api/admin/users/{target.id}/ban-history/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_view_ban_history(self, api_client, create_user):
        """
        验证：普通用户无法查看封禁历史。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM03", username="normal3", role="user")
        target = create_user(student_id="T009", username="target9")
        api_client.force_authenticate(user=normal)
        response = api_client.get(f"/api/admin/users/{target.id}/ban-history/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_ban_history_nonexistent_user(self, api_client, create_user):
        """
        验证：查看不存在的用户的封禁历史返回 404。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(
            student_id="ADM31", username="history_admin2", role="admin", is_staff=True
        )
        api_client.force_authenticate(user=admin)
        response = api_client.get("/api/admin/users/99999/ban-history/")
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestAdminBan:
    """测试封禁与解禁"""

    def test_admin_can_ban_user(self, api_client, create_user):
        """
        验证：管理员可以封禁用户，生成封禁记录。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        from accounts.models import BanRecord

        admin = create_user(student_id="ADM20", username="ban_admin", role="admin", is_staff=True)
        target = create_user(student_id="B001", username="bad_user")
        api_client.force_authenticate(user=admin)
        response = api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"reason": "违规发言", "expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert response.status_code == 200
        assert BanRecord.objects.filter(user=target, is_active=True).exists()

    def test_unauthenticated_cannot_ban(self, api_client, create_user):
        """
        验证：未登录用户无法封禁用户。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        target = create_user(student_id="B004", username="target_ban")
        response = api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"reason": "违规", "expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_ban(self, api_client, create_user):
        """
        验证：普通用户无法封禁用户。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM04", username="normal4", role="user")
        target = create_user(student_id="B005", username="target_ban2")
        api_client.force_authenticate(user=normal)
        response = api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"reason": "违规", "expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_ban_missing_reason(self, api_client, create_user):
        """
        验证：封禁时缺少 reason 参数返回 400。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(student_id="ADM22", username="ban_admin2", role="admin", is_staff=True)
        target = create_user(student_id="B006", username="target_ban3")
        api_client.force_authenticate(user=admin)
        response = api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_admin_can_unban(self, api_client, create_user):
        """
        验证：管理员可以解禁用户。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        from accounts.models import BanRecord

        admin = create_user(student_id="ADM21", username="unban_admin", role="admin", is_staff=True)
        target = create_user(student_id="B002", username="banned_user")
        record = BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
            is_active=True,
        )
        api_client.force_authenticate(user=admin)
        response = api_client.patch(f"/api/admin/ban-records/{record.id}/unban/")
        assert response.status_code == 200
        record.refresh_from_db()
        assert record.is_active is False

    def test_unauthenticated_cannot_unban(self, api_client, create_user):
        """
        验证：未登录用户无法解禁。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        from accounts.models import BanRecord

        admin = create_user(
            student_id="ADM23", username="unban_admin2", role="admin", is_staff=True
        )
        target = create_user(student_id="B007", username="target_unban")
        record = BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
            is_active=True,
        )
        response = api_client.patch(f"/api/admin/ban-records/{record.id}/unban/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_unban(self, api_client, create_user):
        """
        验证：普通用户无法解禁。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        from accounts.models import BanRecord

        admin = create_user(
            student_id="ADM24", username="unban_admin3", role="admin", is_staff=True
        )
        normal = create_user(student_id="NORM05", username="normal5", role="user")
        target = create_user(student_id="B008", username="target_unban2")
        record = BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
            is_active=True,
        )
        api_client.force_authenticate(user=normal)
        response = api_client.patch(f"/api/admin/ban-records/{record.id}/unban/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unban_nonexistent_record(self, api_client, create_user):
        """
        验证：解禁不存在的封禁记录返回 404。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        admin = create_user(
            student_id="ADM25", username="unban_admin4", role="admin", is_staff=True
        )
        api_client.force_authenticate(user=admin)
        response = api_client.patch("/api/admin/ban-records/99999/unban/")
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestModeratorUserManagement:
    """测试版主的用户管理权限"""

    def _create_moderator(self, create_user):
        return create_user(
            student_id="MOD_MGMT",
            username="mod_mgmt",
            role="moderator",
        )

    def test_moderator_can_view_user_detail(self, api_client, create_user):
        mod = self._create_moderator(create_user)
        target = create_user(student_id="T_MOD01", username="target_mod1")
        api_client.force_authenticate(user=mod)
        response = api_client.get(f"/api/admin/users/{target.id}/")
        assert response.status_code == 200

    def test_moderator_can_change_role(self, api_client, create_user):
        mod = self._create_moderator(create_user)
        target = create_user(student_id="T_MOD02", username="target_mod2", role="user")
        api_client.force_authenticate(user=mod)
        response = api_client.patch(
            f"/api/admin/users/{target.id}/role/",
            {"role": "moderator"},
            format="json",
        )
        assert response.status_code == 200
        target.refresh_from_db()
        assert target.role == "moderator"

    def test_moderator_can_ban_user(self, api_client, create_user):
        from accounts.models import BanRecord

        mod = self._create_moderator(create_user)
        target = create_user(student_id="T_MOD03", username="target_mod3")
        api_client.force_authenticate(user=mod)
        response = api_client.post(
            f"/api/admin/users/{target.id}/ban/",
            {"reason": "违规", "expires_at": "2026-12-31T23:59:59Z"},
            format="json",
        )
        assert response.status_code == 200
        assert BanRecord.objects.filter(user=target, is_active=True).exists()

    def test_moderator_can_unban(self, api_client, create_user):
        from accounts.models import BanRecord

        mod = self._create_moderator(create_user)
        target = create_user(student_id="T_MOD04", username="target_mod4")
        record = BanRecord.objects.create(
            user=target,
            moderator=mod,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
            is_active=True,
        )
        api_client.force_authenticate(user=mod)
        response = api_client.patch(f"/api/admin/ban-records/{record.id}/unban/")
        assert response.status_code == 200
        record.refresh_from_db()
        assert record.is_active is False

    def test_moderator_can_view_ban_history(self, api_client, create_user):
        from accounts.models import BanRecord

        mod = self._create_moderator(create_user)
        target = create_user(student_id="T_MOD05", username="target_mod5")
        BanRecord.objects.create(
            user=target,
            moderator=mod,
            reason="r1",
            expires_at="2026-12-31T23:59:59Z",
        )
        api_client.force_authenticate(user=mod)
        response = api_client.get(f"/api/admin/users/{target.id}/ban-history/")
        assert response.status_code == 200
