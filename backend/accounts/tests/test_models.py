import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user_with_student_id(self):
        user = User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
            department="Computer Science",
            enrollment_year=2024,
        )
        assert user.student_id == "2024001"
        assert user.department == "Computer Science"
        assert user.enrollment_year == 2024
        assert user.check_password("testpass123")

    def test_student_id_is_unique(self):
        User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
        )
        with pytest.raises(Exception):
            User.objects.create_user(
                username="2024001_dup",
                student_id="2024001",
                password="testpass123",
            )

    def test_str_representation(self):
        user = User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
            department="CS",
        )
        assert str(user) == "2024001 (CS)"

    def test_create_user_minimal_fields(self):
        user = User.objects.create_user(
            username="minimal",
            student_id="2024002",
            password="testpass123",
        )
        assert user.student_id == "2024002"
        assert user.department == ""
        assert user.enrollment_year is None
        assert user.nickname == ""
        assert user.role == User.ROLE_USER

    def test_user_role_defaults_to_user(self):
        user = User.objects.create_user(
            username="role_test",
            student_id="2024003",
            password="testpass123",
        )
        assert user.role == "user"

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            username="super",
            student_id="SUPER001",
            password="testpass123",
            email="super@test.com",
        )
        assert user.is_superuser is True
        assert user.is_staff is True


@pytest.mark.django_db
class TestBanRecordModel:
    def test_create_ban_record(self):
        from accounts.models import BanRecord

        user = User.objects.create_user(username="u1", student_id="B001", password="p")
        admin = User.objects.create_user(
            username="admin", student_id="A001", password="p", is_staff=True
        )
        record = BanRecord.objects.create(
            user=user,
            moderator=admin,
            reason="违规发言",
            expires_at="2026-12-31T23:59:59Z",
        )
        assert record.user == user
        assert record.moderator == admin
        assert record.reason == "违规发言"
        assert record.is_active is True
        assert record.created_at is not None

    def test_ban_record_default_is_active(self):
        from accounts.models import BanRecord

        user = User.objects.create_user(username="u2", student_id="B002", password="p")
        admin = User.objects.create_user(
            username="admin2", student_id="A002", password="p", is_staff=True
        )
        record = BanRecord.objects.create(
            user=user,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T23:59:59Z",
        )
        assert record.is_active is True

    def test_ban_record_moderator_nullable(self):
        from accounts.models import BanRecord

        user = User.objects.create_user(username="u3", student_id="B003", password="p")
        record = BanRecord.objects.create(
            user=user,
            moderator=None,
            reason="system",
            expires_at="2026-12-31T23:59:59Z",
        )
        assert record.moderator is None

    def test_multiple_ban_records_for_user(self):
        from accounts.models import BanRecord

        user = User.objects.create_user(username="u4", student_id="B004", password="p")
        admin = User.objects.create_user(
            username="admin3", student_id="A003", password="p", is_staff=True
        )
        BanRecord.objects.create(
            user=user, moderator=admin, reason="r1", expires_at="2026-12-31T23:59:59Z"
        )
        BanRecord.objects.create(
            user=user, moderator=admin, reason="r2", expires_at="2026-12-31T23:59:59Z"
        )
        assert user.ban_records.count() == 2

    def test_user_delete_cascades_ban_records(self):
        from accounts.models import BanRecord

        user = User.objects.create_user(username="u5", student_id="B005", password="p")
        admin = User.objects.create_user(
            username="admin4", student_id="A004", password="p", is_staff=True
        )
        BanRecord.objects.create(
            user=user, moderator=admin, reason="r", expires_at="2026-12-31T23:59:59Z"
        )
        uid = user.id
        user.delete()
        assert BanRecord.objects.filter(user_id=uid).count() == 0
