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
