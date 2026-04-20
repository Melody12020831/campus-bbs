import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestRegister:
    def test_register_success(self, api_client):
        data = {
            "student_id": "2024001",
            "username": "2024001",
            "password": "securepass123",
            "password_confirm": "securepass123",
            "department": "Computer Science",
            "enrollment_year": 2024,
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(student_id="2024001").exists()

    def test_register_password_mismatch(self, api_client):
        data = {
            "student_id": "2024001",
            "username": "2024001",
            "password": "securepass123",
            "password_confirm": "different",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_duplicate_student_id(self, api_client, create_user):
        create_user(student_id="2024001")
        data = {
            "student_id": "2024001",
            "username": "2024001_new",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_login_returns_tokens(self, api_client, create_user):
        create_user(student_id="2024001", password="testpass123")
        response = api_client.post("/api/auth/login/", {
            "username": "2024001",
            "password": "testpass123",
        })
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_wrong_password(self, api_client, create_user):
        create_user(student_id="2024001", password="testpass123")
        response = api_client.post("/api/auth/login/", {
            "username": "2024001",
            "password": "wrong",
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestProfile:
    def test_get_profile_authenticated(self, authenticated_client):
        client, user = authenticated_client
        response = client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["student_id"] == user.student_id

    def test_get_profile_unauthenticated(self, api_client):
        response = api_client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
