"""
moderation 板块管理 API 测试。

验证板块列表、创建、更新、删除、版主任命/撤换等接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from posts.models import Board

User = get_user_model()


@pytest.fixture
def admin_user(db, create_user):
    """创建管理员用户。"""
    return create_user(
        student_id="ADMIN_BD",
        username="board_admin",
        role="admin",
        is_staff=True,
    )


@pytest.fixture
def sample_board(db):
    """创建一个测试板块。"""
    return Board.objects.create(
        name="测试板块",
        slug="test-board",
        description="测试板块描述",
    )


@pytest.mark.django_db
class TestAdminBoardList:
    """测试板块列表和创建"""

    def test_admin_can_list_boards(self, api_client, admin_user, sample_board):
        """
        验证：管理员可以获取板块列表。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_board: 测试板块夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/boards/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1

    def test_unauthenticated_cannot_list(self, api_client):
        """
        验证：未登录用户无法访问板块列表。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/boards/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_admin_can_create_board(self, api_client, admin_user):
        """
        验证：管理员可以创建板块。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.post(
            "/api/admin/boards/",
            {"name": "新板块", "slug": "new-board", "description": "新板块描述"},
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Board.objects.filter(slug="new-board").exists()

    def test_normal_user_cannot_create_board(self, api_client, create_user):
        """
        验证：普通用户无法创建板块。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_BD1", username="normal_bd1", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.post(
            "/api/admin/boards/",
            {"name": "违规板块", "slug": "bad-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_create_board_duplicate_slug(self, api_client, admin_user, sample_board):
        """
        验证：创建重复 slug 的板块会失败。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_board: 测试板块夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.post(
            "/api/admin/boards/",
            {"name": "重复板块", "slug": "test-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAdminBoardDetail:
    """测试板块更新和删除"""

    def test_admin_can_update_board(self, api_client, admin_user, sample_board):
        """
        验证：管理员可以更新板块信息。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_board: 测试板块夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.put(
            f"/api/admin/boards/{sample_board.slug}/",
            {"name": "更新后的板块", "slug": "test-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_board.refresh_from_db()
        assert sample_board.name == "更新后的板块"

    def test_unauthenticated_cannot_update_board(self, api_client, sample_board):
        """
        验证：未登录用户无法更新板块。

        参数:
            api_client: API 测试客户端
            sample_board: 测试板块夹具
        """
        response = api_client.put(
            f"/api/admin/boards/{sample_board.slug}/",
            {"name": "新名字", "slug": "test-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_update_board(self, api_client, create_user, sample_board):
        """
        验证：普通用户无法更新板块。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_board: 测试板块夹具
        """
        normal = create_user(student_id="NORM_BD3", username="normal_bd3", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.put(
            f"/api/admin/boards/{sample_board.slug}/",
            {"name": "新名字", "slug": "test-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_can_delete_board(self, api_client, admin_user, sample_board):
        """
        验证：管理员可以删除板块。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_board: 测试板块夹具
        """
        slug = sample_board.slug
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete(f"/api/admin/boards/{slug}/")
        assert response.status_code == status.HTTP_200_OK
        assert Board.objects.filter(slug=slug).exists() is False

    def test_delete_nonexistent_board(self, api_client, admin_user):
        """
        验证：删除不存在的板块返回 404。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete("/api/admin/boards/nonexistent/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_delete_board(self, api_client, sample_board):
        """
        验证：未登录用户无法删除板块。

        参数:
            api_client: API 测试客户端
            sample_board: 测试板块夹具
        """
        response = api_client.delete(f"/api/admin/boards/{sample_board.slug}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_delete_board(self, api_client, create_user, sample_board):
        """
        验证：普通用户无法删除板块。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_board: 测试板块夹具
        """
        normal = create_user(student_id="NORM_BD2", username="normal_bd2", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.delete(f"/api/admin/boards/{sample_board.slug}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminAssignModerator:
    """测试版主任命和撤换"""

    def test_assign_moderator(self, api_client, admin_user, create_user, sample_board):
        """
        验证：管理员可以任命版主。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
            sample_board: 测试板块夹具
        """
        moderator = create_user(student_id="MOD_TEST", username="new_mod", role="moderator")
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/boards/{sample_board.slug}/moderator/",
            {"moderator_id": moderator.id},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_board.refresh_from_db()
        assert sample_board.moderator == moderator

    def test_remove_moderator(self, api_client, admin_user, create_user, sample_board):
        """
        验证：管理员可以撤换版主。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
            sample_board: 测试板块夹具
        """
        moderator = create_user(student_id="MOD_REMOVE", username="old_mod", role="moderator")
        sample_board.moderator = moderator
        sample_board.save()
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/boards/{sample_board.slug}/moderator/",
            {"moderator_id": None},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_board.refresh_from_db()
        assert sample_board.moderator is None

    def test_normal_user_cannot_assign_moderator(self, api_client, create_user, sample_board):
        """
        验证：普通用户不能任命版主。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_board: 测试板块夹具
        """
        normal = create_user(student_id="NORM_BD", username="normal_bd", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.patch(
            f"/api/admin/boards/{sample_board.slug}/moderator/",
            {"moderator_id": 1},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_cannot_assign_moderator(self, api_client, sample_board):
        """
        验证：未登录用户不能任命版主。

        参数:
            api_client: API 测试客户端
            sample_board: 测试板块夹具
        """
        response = api_client.patch(
            f"/api/admin/boards/{sample_board.slug}/moderator/",
            {"moderator_id": 1},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_assign_moderator_nonexistent_board(self, api_client, admin_user):
        """
        验证：任命不存在的板块的版主返回 404。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            "/api/admin/boards/nonexistent/moderator/",
            {"moderator_id": 1},
            format="json",
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
class TestModeratorBoardManagement:
    """测试版主的板块管理权限"""

    @pytest.fixture
    def moderator(self, db, create_user):
        return create_user(
            student_id="MOD_BD",
            username="mod_board",
            role="moderator",
        )

    @pytest.fixture
    def mod_board(self, db, moderator):
        return Board.objects.create(
            name="版主管辖板块",
            slug="mod-board",
            description="版主管辖的板块",
            moderator=moderator,
        )

    def test_moderator_can_list_boards(self, api_client, moderator, mod_board):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/boards/")
        assert response.status_code == 200
        assert len(response.data["data"]) >= 1

    def test_moderator_cannot_list_unmoderated_boards(self, api_client, moderator, sample_board):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/boards/")
        slugs = [b["slug"] for b in response.data["data"]]
        assert sample_board.slug not in slugs

    def test_moderator_can_create_board(self, api_client, moderator):
        api_client.force_authenticate(user=moderator)
        response = api_client.post(
            "/api/admin/boards/",
            {"name": "新板块", "slug": "new-board"},
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED

    def test_moderator_can_delete_own_board(self, api_client, moderator, mod_board):
        api_client.force_authenticate(user=moderator)
        response = api_client.delete(f"/api/admin/boards/{mod_board.slug}/")
        assert response.status_code == 200

    def test_moderator_cannot_delete_other_board(self, api_client, moderator, sample_board):
        api_client.force_authenticate(user=moderator)
        response = api_client.delete(f"/api/admin/boards/{sample_board.slug}/")
        assert response.status_code == 404

    def test_moderator_can_assign_moderator(self, api_client, moderator, create_user, mod_board):
        new_mod = create_user(student_id="NEW_MOD", username="new_mod", role="moderator")
        api_client.force_authenticate(user=moderator)
        response = api_client.patch(
            f"/api/admin/boards/{mod_board.slug}/moderator/",
            {"moderator_id": new_mod.id},
            format="json",
        )
        assert response.status_code == 200
        mod_board.refresh_from_db()
        assert mod_board.moderator == new_mod
