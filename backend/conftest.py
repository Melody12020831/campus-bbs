import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture(autouse=True)
def isolated_media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture
def create_user(db):
    def _create_user(student_id="2024001", password="testpass123", **kwargs):
        defaults = {
            "username": student_id,
            "student_id": student_id,
            "department": "Computer Science",
            "enrollment_year": 2024,
        }
        defaults.update(kwargs)
        return User.objects.create_user(password=password, **defaults)

    return _create_user


@pytest.fixture
def authenticated_client(api_client, create_user):
    user = create_user()
    api_client.force_authenticate(user=user)
    return api_client, user
