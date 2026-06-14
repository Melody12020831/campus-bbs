"""
moderation 权限类单元测试。

验证 IsAdminOrModerator 权限类在各种角色/认证状态下的行为。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory

from moderation.permissions import IsAdmin, IsAdminOrModerator

User = get_user_model()


class MockView:
    """模拟 DRF view"""

    pass


@pytest.mark.django_db
class TestIsAdminOrModerator:
    """测试 IsAdminOrModerator 权限类"""

    def _check_permission(self, user) -> bool:
        factory = APIRequestFactory()
        request = factory.get("/")
        request.user = user
        view = MockView()
        return IsAdminOrModerator().has_permission(request, view)

    def test_admin_role_has_permission(self, create_user):
        admin = create_user(
            student_id="ADM_PERM1",
            username="admin1",
            role="admin",
        )
        assert self._check_permission(admin) is True

    def test_moderator_role_has_permission(self, create_user):
        mod = create_user(
            student_id="MOD_PERM1",
            username="mod1",
            role="moderator",
        )
        assert self._check_permission(mod) is True

    def test_normal_user_has_no_permission(self, create_user):
        normal = create_user(
            student_id="USR_PERM1",
            username="user1",
            role="user",
        )
        assert self._check_permission(normal) is False

    def test_unauthenticated_has_no_permission(self):
        factory = APIRequestFactory()
        request = factory.get("/")
        from django.contrib.auth.models import AnonymousUser

        request.user = AnonymousUser()
        view = MockView()
        assert IsAdminOrModerator().has_permission(request, view) is False

    def test_is_staff_has_permission_even_with_user_role(self, create_user):
        staff = create_user(
            student_id="STF_PERM1",
            username="staff1",
            role="user",
            is_staff=True,
        )
        assert self._check_permission(staff) is True


@pytest.mark.django_db
class TestIsAdmin:
    """测试 IsAdmin 权限类"""

    def _check_permission(self, user) -> bool:
        factory = APIRequestFactory()
        request = factory.get("/")
        request.user = user
        view = MockView()
        return IsAdmin().has_permission(request, view)

    def test_admin_role_has_permission(self, create_user):
        admin = create_user(
            student_id="ADM_PERM2",
            username="admin2",
            role="admin",
        )
        assert self._check_permission(admin) is True

    def test_moderator_role_has_no_permission(self, create_user):
        mod = create_user(
            student_id="MOD_PERM2",
            username="mod2",
            role="moderator",
        )
        assert self._check_permission(mod) is False

    def test_normal_user_has_no_permission(self, create_user):
        normal = create_user(
            student_id="USR_PERM2",
            username="user2",
            role="user",
        )
        assert self._check_permission(normal) is False

    def test_unauthenticated_has_no_permission(self):
        factory = APIRequestFactory()
        request = factory.get("/")
        from django.contrib.auth.models import AnonymousUser

        request.user = AnonymousUser()
        view = MockView()
        assert IsAdmin().has_permission(request, view) is False

    def test_is_superuser_has_permission_even_with_user_role(self, create_user):
        superuser = create_user(
            student_id="SUP_PERM1",
            username="super1",
            role="user",
            is_superuser=True,
        )
        assert self._check_permission(superuser) is True
