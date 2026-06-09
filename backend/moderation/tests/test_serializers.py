"""
moderation 序列化器单元测试。

验证各序列化器的字段定义、验证逻辑、自定义方法等。
"""

import pytest
from django.contrib.auth import get_user_model

from moderation.serializers import (
    AdminBanSerializer,
    AdminReportUpdateSerializer,
    AdminUserListSerializer,
    AssignModeratorSerializer,
    AuditLogListSerializer,
    ChangeRoleSerializer,
    ToggleFeatureSerializer,
    TogglePinSerializer,
)

User = get_user_model()


class TestChangeRoleSerializer:
    def test_valid_roles(self):
        for role in ("user", "moderator", "admin"):
            serializer = ChangeRoleSerializer(data={"role": role})
            assert serializer.is_valid(), f"role={role} should be valid"

    def test_invalid_role(self):
        serializer = ChangeRoleSerializer(data={"role": "invalid"})
        assert serializer.is_valid() is False
        assert "role" in serializer.errors

    def test_missing_role(self):
        serializer = ChangeRoleSerializer(data={})
        assert serializer.is_valid() is False


class TestAdminBanSerializer:
    def test_valid_data(self):
        serializer = AdminBanSerializer(
            data={
                "reason": "违规发言",
                "expires_at": "2026-12-31T23:59:59Z",
            }
        )
        assert serializer.is_valid()

    def test_missing_reason(self):
        serializer = AdminBanSerializer(
            data={
                "expires_at": "2026-12-31T23:59:59Z",
            }
        )
        assert serializer.is_valid() is False
        assert "reason" in serializer.errors

    def test_missing_expires_at(self):
        serializer = AdminBanSerializer(
            data={
                "reason": "违规",
            }
        )
        assert serializer.is_valid() is False
        assert "expires_at" in serializer.errors

    def test_invalid_expires_at_format(self):
        serializer = AdminBanSerializer(
            data={
                "reason": "违规",
                "expires_at": "not-a-date",
            }
        )
        assert serializer.is_valid() is False


class TestTogglePinSerializer:
    def test_valid_true(self):
        serializer = TogglePinSerializer(data={"is_pinned": True})
        assert serializer.is_valid()

    def test_valid_false(self):
        serializer = TogglePinSerializer(data={"is_pinned": False})
        assert serializer.is_valid()

    def test_invalid_not_bool(self):
        serializer = TogglePinSerializer(data={"is_pinned": "not_a_bool"})
        assert serializer.is_valid() is False

    def test_missing_is_pinned(self):
        serializer = TogglePinSerializer(data={})
        assert serializer.is_valid() is False


class TestToggleFeatureSerializer:
    def test_valid_true(self):
        serializer = ToggleFeatureSerializer(data={"is_featured": True})
        assert serializer.is_valid()

    def test_valid_false(self):
        serializer = ToggleFeatureSerializer(data={"is_featured": False})
        assert serializer.is_valid()

    def test_invalid_not_bool(self):
        serializer = ToggleFeatureSerializer(data={"is_featured": "not_a_bool"})
        assert serializer.is_valid() is False


class TestAssignModeratorSerializer:
    def test_with_moderator_id(self):
        serializer = AssignModeratorSerializer(data={"moderator_id": 1})
        assert serializer.is_valid()

    def test_without_moderator_id(self):
        serializer = AssignModeratorSerializer(data={})
        assert serializer.is_valid()
        assert serializer.validated_data.get("moderator_id") is None

    def test_null_moderator_id(self):
        serializer = AssignModeratorSerializer(data={"moderator_id": None})
        assert serializer.is_valid()


@pytest.mark.django_db
class TestAdminReportUpdateSerializer:
    def test_valid_resolved(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "resolved",
            }
        )
        assert serializer.is_valid()

    def test_valid_dismissed(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "dismissed",
            }
        )
        assert serializer.is_valid()

    def test_invalid_status(self):
        serializer = AdminReportUpdateSerializer(data={"status": "invalid"})
        assert serializer.is_valid() is False

    def test_dismissed_with_delete_post_rejected(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "dismissed",
                "action": "delete_post",
            }
        )
        assert serializer.is_valid() is False

    def test_dismissed_with_delete_comment_rejected(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "dismissed",
                "action": "delete_comment",
            }
        )
        assert serializer.is_valid() is False

    def test_resolved_with_delete_post_allowed(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "resolved",
                "action": "delete_post",
            }
        )
        assert serializer.is_valid()

    def test_action_defaults_to_mark_only(self):
        serializer = AdminReportUpdateSerializer(data={"status": "resolved"})
        assert serializer.is_valid()
        assert serializer.validated_data["action"] == "mark_only"

    def test_with_resolution_note(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "dismissed",
                "resolution_note": "证据不足",
            }
        )
        assert serializer.is_valid()

    def test_resolution_note_max_length(self):
        serializer = AdminReportUpdateSerializer(
            data={
                "status": "dismissed",
                "resolution_note": "x" * 501,
            }
        )
        assert serializer.is_valid() is False


@pytest.mark.django_db
class TestAdminUserListSerializer:
    def test_ban_count_zero(self, create_user):
        user = create_user(student_id="USR_SER1", username="ser_user")
        serializer = AdminUserListSerializer(user)
        assert serializer.data["ban_count"] == 0

    def test_ban_count_positive(self, create_user):
        from accounts.models import BanRecord

        user = create_user(student_id="USR_SER2", username="ser_user2")
        admin = create_user(student_id="ADM_SER1", username="ser_admin", is_staff=True)
        BanRecord.objects.create(
            user=user,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
        )
        BanRecord.objects.create(
            user=user,
            moderator=admin,
            reason="test2",
            expires_at="2026-12-31T23:59:59Z",
        )
        serializer = AdminUserListSerializer(user)
        assert serializer.data["ban_count"] == 2


@pytest.mark.django_db
class TestAuditLogListSerializer:
    def test_operator_name_with_user(self, create_user):
        from moderation.models import AuditLog

        admin = create_user(student_id="ADM_AUD1", username="audit_admin", is_staff=True)
        log = AuditLog.objects.create(
            operator=admin,
            action="test",
            target_type="user",
            target_id=1,
        )
        serializer = AuditLogListSerializer(log)
        assert serializer.data["operator_name"] == "audit_admin"

    def test_operator_name_system(self):
        from moderation.models import AuditLog

        log = AuditLog.objects.create(
            operator=None,
            action="system",
            target_type="user",
            target_id=1,
        )
        serializer = AuditLogListSerializer(log)
        assert serializer.data["operator_name"] == "系统"
