import pytest
from django.contrib.auth import get_user_model

from accounts.serializers import (
    BanRecordSerializer,
    ChangePasswordSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


@pytest.mark.django_db
class TestRegisterSerializer:
    def test_valid_data(self):
        data = {
            "username": "newuser",
            "student_id": "2024001",
            "password": "securepass123",
            "password_confirm": "securepass123",
            "department": "CS",
            "enrollment_year": 2024,
        }
        serializer = RegisterSerializer(data=data)
        assert serializer.is_valid() is True

    def test_password_mismatch(self):
        data = {
            "username": "newuser",
            "student_id": "2024001",
            "password": "securepass123",
            "password_confirm": "different",
        }
        serializer = RegisterSerializer(data=data)
        assert serializer.is_valid() is False
        assert "non_field_errors" in serializer.errors

    def test_missing_required_fields(self):
        serializer = RegisterSerializer(data={})
        assert serializer.is_valid() is False
        assert "username" in serializer.errors
        assert "student_id" in serializer.errors
        assert "password" in serializer.errors
        assert "password_confirm" in serializer.errors

    def test_create_user(self):
        data = {
            "username": "create_test",
            "student_id": "2024002",
            "password": "securepass123",
            "password_confirm": "securepass123",
            "department": "Math",
            "enrollment_year": 2023,
        }
        serializer = RegisterSerializer(data=data)
        assert serializer.is_valid()
        user = serializer.save()
        assert user.username == "create_test"
        assert user.student_id == "2024002"
        assert user.check_password("securepass123")
        assert user.department == "Math"
        assert user.enrollment_year == 2023


@pytest.mark.django_db
class TestUserSerializer:
    def test_read_only_fields(self, create_user):
        user = create_user(student_id="S001", username="ser_test")
        serializer = UserSerializer(user)
        # id and role should be read-only
        assert "id" in serializer.data
        assert "role" in serializer.data
        # can't change role via serializer
        serializer2 = UserSerializer(user, data={"role": "admin"}, partial=True)
        assert serializer2.is_valid()
        serializer2.save()
        user.refresh_from_db()
        assert user.role != "admin"  # role is read-only

    def test_fields_present(self, create_user):
        user = create_user(
            student_id="S002", username="ser_test2", nickname="Test", signature="Hello"
        )
        serializer = UserSerializer(user)
        for field in (
            "id",
            "username",
            "student_id",
            "email",
            "nickname",
            "avatar",
            "signature",
            "department",
            "enrollment_year",
            "role",
        ):
            assert field in serializer.data


class TestChangePasswordSerializer:
    def test_valid_data(self):
        serializer = ChangePasswordSerializer(
            data={
                "old_password": "old123",
                "new_password": "newlongenough",
            }
        )
        assert serializer.is_valid()

    def test_old_password_required(self):
        serializer = ChangePasswordSerializer(data={"new_password": "new12345678"})
        assert serializer.is_valid() is False
        assert "old_password" in serializer.errors

    def test_new_password_min_length(self):
        serializer = ChangePasswordSerializer(
            data={
                "old_password": "old123",
                "new_password": "short",
            }
        )
        assert serializer.is_valid() is False
        assert "new_password" in serializer.errors


@pytest.mark.django_db
class TestBanRecordSerializer:
    def test_read_only_fields(self, create_user):
        from accounts.models import BanRecord

        user = create_user(student_id="U001", username="ban_user")
        admin = create_user(student_id="A001", username="ban_admin", is_staff=True)
        record = BanRecord.objects.create(
            user=user,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
        )
        serializer = BanRecordSerializer(record)
        data = serializer.data
        assert "id" in data
        assert "user" in data
        assert "moderator" in data
        assert "created_at" in data
