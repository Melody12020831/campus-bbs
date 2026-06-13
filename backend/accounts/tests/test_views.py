import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from posts.models import Board, Post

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
        assert response.data["code"] == 0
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
        assert response.data["code"] == 1001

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
        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "2024001",
                "password": "testpass123",
            },
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert "access" in response.data["data"]
        assert "refresh" in response.data["data"]

    def test_login_accepts_student_id_when_username_differs(self, api_client, create_user):
        create_user(username="alice", student_id="2024002", password="testpass123")

        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "2024002",
                "password": "testpass123",
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert "access" in response.data["data"]

    def test_login_wrong_password(self, api_client, create_user):
        create_user(student_id="2024001", password="testpass123")
        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "2024001",
                "password": "wrong",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["code"] == 2001


@pytest.mark.django_db
class TestProfile:
    def test_get_profile_authenticated(self, authenticated_client):
        client, user = authenticated_client
        response = client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert response.data["data"]["student_id"] == user.student_id

    def test_get_profile_unauthenticated(self, api_client):
        response = api_client.get("/api/auth/me/")
        # DRF 默认的未认证拦截，暂未自定义统一异常处理，因此只测状态码
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestAccountExtras:
    def test_update_profile(self, authenticated_client):
        client, user = authenticated_client
        response = client.put("/api/auth/me/", {"nickname": "NewName", "signature": "Hello World"})
        assert response.status_code == 200
        assert response.data["data"]["nickname"] == "NewName"

    def test_change_password_success(self, authenticated_client):
        client, user = authenticated_client
        response = client.post(
            "/api/auth/change-password/",
            {"old_password": "testpass123", "new_password": "newsecurepass123"},
        )
        assert response.status_code == 200
        assert response.data["message"] == "密码修改成功"

    def test_change_password_wrong_old_password_returns_400(self, authenticated_client):
        client, _user = authenticated_client
        response = client.post("/api/auth/change-password/", {
            "old_password": "badpass123",
            "new_password": "newsecurepass123"
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["code"] == 2002
        assert response.data["message"] == "旧密码错误"

    def test_ban_user_as_admin(self, api_client, create_user):
        admin = create_user(username="admin_user", student_id="ADMIN001", is_staff=True)
        target = create_user(username="bad_user", student_id="BAD001")
        api_client.force_authenticate(user=admin)

        # 确保使用 pk 并且 URL 拼接正确
        response = api_client.post(
            f"/api/auth/ban/{target.pk}/",
            {"reason": "违规发言", "expires_at": "2026-12-31T23:59:59Z"},
        )

        # 如果这里失败了，说明 status 不是 200，你会看到具体的错误响应
        assert response.status_code == 200, (
            f"Expected 200 but got {response.status_code}. Response: {response.data}"
        )

        from accounts.models import BanRecord

        # 检查记录是否真的存在
        assert BanRecord.objects.filter(user=target, is_active=True).exists()

    def test_upload_avatar(self, authenticated_client):
        from django.core.files.uploadedfile import SimpleUploadedFile

        client, user = authenticated_client

        # 构造一个极小的测试图片
        small_gif = b"\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
        uploaded_file = SimpleUploadedFile("small.gif", small_gif, content_type="image/gif")

        response = client.put("/api/auth/me/", {"avatar": uploaded_file}, format="multipart")
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.avatar is not None

    @pytest.mark.django_db
    def test_unban_user_via_put(self, api_client, create_user):
        admin = create_user(username="admin", student_id="ADMIN01", is_staff=True)
        target = create_user(username="user", student_id="USER01")
        # 先创建一条封禁记录
        from accounts.models import BanRecord

        record = BanRecord.objects.create(
            user=target,
            moderator=admin,
            reason="test",
            expires_at="2026-12-31T00:00:00Z",
            is_active=True,
        )

        api_client.force_authenticate(user=admin)
        # 发送 PATCH 请求修改 is_active 为 False
        response = api_client.patch(f"/api/auth/ban-records/{record.id}/", {"is_active": False})

        assert response.status_code == 200
        assert response.data["data"]["is_active"] is False
        # 验证数据库确实更新了
        record.refresh_from_db()
        assert record.is_active is False


@pytest.mark.django_db
class TestRegisterEdgeCases:
    def test_register_missing_username(self, api_client):
        data = {
            "student_id": "2024003",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_invalid_enrollment_year(self, api_client):
        data = {
            "student_id": "2024004",
            "username": "2024004",
            "password": "securepass123",
            "password_confirm": "securepass123",
            "enrollment_year": -1,
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLoginEdgeCases:
    def test_login_nonexistent_user(self, api_client):
        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "nonexistent",
                "password": "testpass123",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_empty_username(self, api_client):
        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "",
                "password": "testpass123",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestTokenRefresh:
    def test_refresh_token_success(self, api_client):
        from django.contrib.auth import get_user_model
        from rest_framework_simplejwt.tokens import RefreshToken

        user = get_user_model().objects.create_user(
            username="refresh_user",
            student_id="RF001",
            password="testpass123",
        )
        refresh = RefreshToken.for_user(user)
        response = api_client.post("/api/auth/refresh/", {"refresh": str(refresh)})
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data

    def test_refresh_token_invalid(self, api_client):
        response = api_client.post("/api/auth/refresh/", {"refresh": "invalid_token"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestChangePasswordEdgeCases:
    def test_wrong_old_password(self, authenticated_client):
        client, user = authenticated_client
        response = client.post(
            "/api/auth/change-password/",
            {
                "old_password": "wrongpass",
                "new_password": "newsecurepass123",
            },
        )
        assert response.data["code"] == 2002

    def test_new_password_too_short(self, authenticated_client):
        client, user = authenticated_client
        response = client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "ab",
            },
        )
        # 密码长度小于 8，序列化器应拒绝（统一响应格式，status 为 200，code 为 1001）
        assert response.data["code"] == 1001, f"Got {response.data}"
        assert "new_password" in response.data["data"]

    def test_change_password_unauthenticated(self, api_client):
        response = api_client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "newsecurepass123",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserDetailView:
    """测试 APIView 版 UserDetailView (views.py:141)"""

    def test_get_own_detail(self, authenticated_client):
        client, user = authenticated_client
        response = client.get(f"/api/auth/{user.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["student_id"] == user.student_id

    def test_get_other_user_detail(self, authenticated_client, create_user):
        client, user = authenticated_client
        other = create_user(student_id="OTHER01", username="other")
        response = client.get(f"/api/auth/{other.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["student_id"] == "OTHER01"
        assert "created_at" in response.data["data"]
        assert "post_count" in response.data["data"]

    def test_get_nonexistent_user(self, authenticated_client):
        client, user = authenticated_client
        response = client.get("/api/auth/99999/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_view_detail(self, api_client, create_user):
        other = create_user(student_id="OTHER02", username="other2")
        response = api_client.get(f"/api/auth/{other.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserPostsView:
    def test_get_user_posts(self, authenticated_client, create_user):
        client, user = authenticated_client
        other = create_user(student_id="P001", username="post_user")
        response = client.get(f"/api/auth/{other.id}/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data["data"], list)

    def test_get_nonexistent_user_posts(self, authenticated_client):
        client, user = authenticated_client
        response = client.get("/api/auth/99999/posts/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_view_posts(self, api_client, create_user):
        other = create_user(student_id="P002", username="post_user2")
        response = api_client.get(f"/api/auth/{other.id}/posts/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestBanEdgeCases:
    def test_ban_user_nonexistent(self, api_client, create_user):
        admin = create_user(username="admin_ban", student_id="ADMIN_BAN", is_staff=True)
        api_client.force_authenticate(user=admin)
        response = api_client.post(
            "/api/auth/ban/99999/",
            {
                "reason": "test",
                "expires_at": "2026-12-31T23:59:59Z",
            },
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_ban_requires_admin(self, api_client, create_user):
        normal = create_user(username="normal", student_id="NORMAL01")
        target = create_user(username="target", student_id="TARGET01")
        api_client.force_authenticate(user=normal)
        response = api_client.post(
            f"/api/auth/ban/{target.id}/",
            {
                "reason": "test",
                "expires_at": "2026-12-31T23:59:59Z",
            },
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
