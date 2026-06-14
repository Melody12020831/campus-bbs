"""
moderation 数据统计 API 测试。

验证概览统计、每日统计、活跃用户统计等接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from posts.models import Board, Post

User = get_user_model()


@pytest.fixture
def board(db):
    """创建一个测试板块。"""
    return Board.objects.create(
        name="统计测试板块",
        slug="stats-board",
        description="统计测试板块描述",
    )


@pytest.fixture
def admin_user(db, create_user):
    """创建管理员用户。"""
    return create_user(
        student_id="ADMIN_ST",
        username="stats_admin",
        role="admin",
        is_staff=True,
    )


@pytest.mark.django_db
class TestStatsOverview:
    """测试概览统计"""

    def test_admin_can_view_overview(self, api_client, admin_user):
        """
        验证：管理员可以查看数据概览。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/overview/")
        assert response.status_code == status.HTTP_200_OK
        data = response.data["data"]
        assert "total_users" in data
        assert "total_posts" in data
        assert "total_comments" in data
        assert "total_boards" in data
        assert data["total_users"] >= 1

    def test_unauthenticated_cannot_view(self, api_client):
        """
        验证：未登录用户无法查看统计。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/stats/overview/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_view(self, api_client, create_user):
        """
        验证：普通用户无法查看统计。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_ST1", username="normal_st1", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/stats/overview/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestDailyStats:
    """测试每日统计"""

    def test_admin_can_view_daily_stats(self, api_client, admin_user):
        """
        验证：管理员可以查看每日统计。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/daily/")
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data["data"], list)

    def test_daily_stats_days_param(self, api_client, admin_user):
        """
        验证：支持 days 参数控制返回天数。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/daily/?days=3")
        assert len(response.data["data"]) == 3

    def test_daily_stats_invalid_days(self, api_client, admin_user):
        """
        验证：无效的 days 参数默认返回 7 天。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/daily/?days=abc")
        assert len(response.data["data"]) == 7

    def test_unauthenticated_cannot_view_daily(self, api_client):
        """
        验证：未登录用户无法查看每日统计。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/stats/daily/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_view_daily(self, api_client, create_user):
        """
        验证：普通用户无法查看每日统计。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_ST2", username="normal_st2", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/stats/daily/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestActiveUsers:
    """测试活跃用户统计"""

    def test_admin_can_view_active_users(self, api_client, admin_user):
        """
        验证：管理员可以查看活跃用户统计。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/active-users/")
        assert response.status_code == status.HTTP_200_OK
        assert "dau" in response.data["data"]
        assert "wau" in response.data["data"]

    def test_active_users_with_recent_activity(self, api_client, admin_user, create_user, board):
        """
        验证：有发帖行为时活跃用户数正确。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            create_user: 创建用户夹具
            board: 板块夹具
        """
        author = create_user(student_id="ACT_USR", username="active_user")
        Post.objects.create(title="今日帖", body="...", author=author, board=board)
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/stats/active-users/")
        assert response.data["data"]["dau"] >= 1
        assert response.data["data"]["wau"] >= 1

    def test_unauthenticated_cannot_view_active(self, api_client):
        """
        验证：未登录用户无法查看活跃统计。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/stats/active-users/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_view_active(self, api_client, create_user):
        """
        验证：普通用户无法查看活跃统计。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_ST3", username="normal_st3", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/stats/active-users/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestModeratorStats:
    """测试版主无法查看统计"""

    @pytest.fixture
    def moderator(self, db, create_user):
        return create_user(
            student_id="MOD_ST",
            username="mod_stats",
            role="moderator",
        )

    def test_moderator_cannot_view_overview(self, api_client, moderator):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/stats/overview/")
        assert response.status_code == 403

    def test_moderator_cannot_view_daily(self, api_client, moderator):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/stats/daily/")
        assert response.status_code == 403

    def test_moderator_cannot_view_active_users(self, api_client, moderator):
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/stats/active-users/")
        assert response.status_code == 403
