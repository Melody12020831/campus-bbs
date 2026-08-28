import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestRegister:
    """注册功能测试"""

    def test_register_success(self, api_client):
        """测试注册成功场景"""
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
        """测试注册时两次密码不一致"""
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
        """测试注册时学号重复"""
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
    """登录功能测试"""

    def test_login_returns_tokens(self, api_client, create_user):
        """测试登录成功返回 token"""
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

    def test_login_rejects_student_id_when_username_differs(self, api_client, create_user):
        """测试登录时用户名需匹配 username 字段而非 student_id"""
        create_user(username="alice", student_id="2024002", password="testpass123")

        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "2024002",
                "password": "testpass123",
            },
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_wrong_password(self, api_client, create_user):
        """测试登录时密码错误"""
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
    """个人资料功能测试"""

    def test_get_profile_authenticated(self, authenticated_client):
        """测试已认证用户获取个人资料"""
        client, user = authenticated_client
        response = client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert response.data["data"]["student_id"] == user.student_id

    def test_get_profile_unauthenticated(self, api_client):
        """测试未认证用户无法访问"""
        response = api_client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestAccountExtras:
    """账户扩展功能测试"""

    def test_update_profile(self, authenticated_client):
        """测试更新个人资料"""
        client, user = authenticated_client
        response = client.put("/api/auth/me/", {"nickname": "NewName", "signature": "Hello World"})
        assert response.status_code == 200
        assert response.data["data"]["nickname"] == "NewName"

    def test_change_password_success(self, authenticated_client):
        """测试修改密码成功"""
        client, user = authenticated_client
        response = client.post(
            "/api/auth/change-password/",
            {"old_password": "testpass123", "new_password": "newsecurepass123"},
        )
        assert response.status_code == 200
        assert response.data["message"] == "密码修改成功"

    def test_change_password_wrong_old_password_returns_400(self, authenticated_client):
        """测试旧密码错误时修改失败"""
        client, _user = authenticated_client
        response = client.post("/api/auth/change-password/", {
            "old_password": "badpass123",
            "new_password": "newsecurepass123"
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["code"] == 2002
        assert response.data["message"] == "旧密码错误"

    def test_upload_avatar(self, authenticated_client):
        """测试上传头像"""
        from django.core.files.uploadedfile import SimpleUploadedFile

        client, user = authenticated_client

        small_gif = b"\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
        uploaded_file = SimpleUploadedFile("small.gif", small_gif, content_type="image/gif")

        response = client.put("/api/auth/me/", {"avatar": uploaded_file}, format="multipart")
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.avatar is not None

@pytest.mark.django_db
class TestRegisterEdgeCases:
    """注册边界情况测试"""

    def test_register_missing_username(self, api_client):
        """测试注册时缺少用户名"""
        data = {
            "student_id": "2024003",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_invalid_enrollment_year(self, api_client):
        """测试注册时入学年份无效"""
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
    """登录边界情况测试"""

    def test_login_nonexistent_user(self, api_client):
        """测试登录不存在的用户"""
        response = api_client.post(
            "/api/auth/login/",
            {
                "username": "nonexistent",
                "password": "testpass123",
            },
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_empty_username(self, api_client):
        """测试登录时用户名为空"""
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
    """Token 刷新功能测试"""

    def test_refresh_token_success(self, api_client):
        """测试刷新 token 成功"""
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
        """测试使用无效 refresh token"""
        response = api_client.post("/api/auth/refresh/", {"refresh": "invalid_token"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestChangePasswordEdgeCases:
    """修改密码边界情况测试"""

    def test_wrong_old_password(self, authenticated_client):
        """测试旧密码错误"""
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
        """测试新密码长度不足"""
        client, user = authenticated_client
        response = client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "ab",
            },
        )
        assert response.data["code"] == 1001, f"Got {response.data}"
        assert "new_password" in response.data["data"]

    def test_change_password_unauthenticated(self, api_client):
        """测试未认证用户无法修改密码"""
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
    """用户详情视图测试"""

    def test_get_own_detail(self, authenticated_client):
        """测试获取自己的详细信息"""
        client, user = authenticated_client
        response = client.get(f"/api/auth/{user.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["student_id"] == user.student_id

    def test_get_other_user_detail(self, authenticated_client, create_user):
        """测试获取其他用户的详细信息"""
        client, user = authenticated_client
        other = create_user(student_id="OTHER01", username="other")
        response = client.get(f"/api/auth/{other.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["student_id"] == "OTHER01"
        assert "created_at" in response.data["data"]
        assert "post_count" in response.data["data"]

    def test_get_nonexistent_user(self, authenticated_client):
        """测试获取不存在的用户"""
        client, user = authenticated_client
        response = client.get("/api/auth/99999/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_view_detail(self, api_client, create_user):
        """测试未认证用户无法查看用户详情"""
        other = create_user(student_id="OTHER02", username="other2")
        response = api_client.get(f"/api/auth/{other.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserPostsView:
    """用户帖子列表视图测试"""

    def test_get_user_posts(self, authenticated_client, create_user):
        """测试获取用户帖子列表"""
        client, user = authenticated_client
        other = create_user(student_id="P001", username="post_user")
        response = client.get(f"/api/auth/{other.id}/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data["data"], list)

    def test_get_nonexistent_user_posts(self, authenticated_client):
        """测试获取不存在用户的帖子列表"""
        client, user = authenticated_client
        response = client.get("/api/auth/99999/posts/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_view_posts(self, api_client, create_user):
        """测试未认证用户无法查看帖子列表"""
        other = create_user(student_id="P002", username="post_user2")
        response = api_client.get(f"/api/auth/{other.id}/posts/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
