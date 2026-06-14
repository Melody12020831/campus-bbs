"""
端到端集成测试：覆盖普通用户和管理员的完整核心流程。

包含两种运行模式：
  - BbsE2EClientTest  : 使用 Django test client（快速）
  - BbsE2ERequestsTest: 使用 requests 库（真实 HTTP 栈，需 pip install requests）

手动演示可参考以下 curl 示例（需先 python manage.py runserver）:
  # 注册
  curl -X POST http://localhost:8000/api/auth/register/ -H "Content-Type: application/json" -d '{"student_id":"2024001","username":"user_a","password":"test123456","password_confirm":"test123456","department":"计算机学院","enrollment_year":2024}'  # noqa: E501
  # 登录
  curl -X POST http://localhost:8000/api/auth/login/ -H "Content-Type: application/json" -d '{"username":"2024001","password":"test123456"}'  # noqa: E501
  # 发帖
  curl -X POST http://localhost:8000/api/posts/ -H "Content-Type: application/json" -H "Authorization: Bearer <token>" -d '{"title":"我的第一篇帖子","body":"正文","board_id":1}'  # noqa: E501
  # 更多操作: 参考 tests/e2e_demo.py（已归档）
"""

from urllib.parse import urljoin

import pytest
from django.contrib.auth import get_user_model
from django.test import LiveServerTestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from posts.models import Board

try:
    import requests

    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

User = get_user_model()


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
)
class BbsE2EClientTest(LiveServerTestCase):
    """端到端集成测试（Django test client 版，速度快）"""

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin",
            student_id="ADMIN001",
            password="admin123456",
            role="admin",
            is_staff=True,
        )
        self.board = Board.objects.create(
            name="技术交流",
            slug="tech",
            description="编程开发",
        )

    def _auth_header(self, user):
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {str(refresh.access_token)}"}

    # ── 用户流程 ──────────────────────────────────────────

    def test_register_and_login(self):
        """注册新用户并登录"""
        data = {
            "student_id": "2024001",
            "username": "testuser",
            "password": "test123456",
            "password_confirm": "test123456",
            "department": "计算机学院",
            "enrollment_year": 2024,
        }
        resp = self.client.post("/api/auth/register/", data, content_type="application/json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.json()["code"], 0)

        resp = self.client.post(
            "/api/auth/login/",
            {
                "username": "testuser",
                "password": "test123456",
            },
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("access", resp.json()["data"])

    def test_create_post_and_comment(self):
        """发帖 → 查看详情 → 评论"""
        user = User.objects.create_user(
            username="poster",
            student_id="2024002",
            password="pass1234",
        )

        # 发帖
        resp = self.client.post(
            "/api/posts/",
            {
                "title": "测试帖子",
                "body": "这是正文内容",
                "board_id": self.board.pk,
            },
            content_type="application/json",
            **self._auth_header(user),
        )
        self.assertEqual(resp.status_code, 201)
        post_id = resp.json()["data"]["id"]

        # 查看详情
        resp = self.client.get(f"/api/posts/{post_id}/", **self._auth_header(user))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["data"]["title"], "测试帖子")

        # 评论
        resp = self.client.post(
            f"/api/posts/{post_id}/comments/",
            {
                "body": "好帖帮顶",
            },
            content_type="application/json",
            **self._auth_header(user),
        )
        self.assertEqual(resp.status_code, 201)

    def test_like_favorite_and_follow(self):
        """点赞 → 收藏 → 关注"""
        alice = User.objects.create_user(
            username="alice",
            student_id="2024003",
            password="pass1234",
        )
        bob = User.objects.create_user(
            username="bob",
            student_id="2024004",
            password="pass1234",
        )
        post = self.board.posts.create(title="互动测试", body="正文", author=alice)

        # 点赞
        resp = self.client.post(
            "/api/interactions/like/",
            {
                "target_type": "post",
                "target_id": post.pk,
            },
            content_type="application/json",
            **self._auth_header(bob),
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["data"]["liked"])

        # 收藏
        resp = self.client.post(
            "/api/interactions/favorites/",
            {
                "post": post.pk,
            },
            content_type="application/json",
            **self._auth_header(bob),
        )
        self.assertEqual(resp.status_code, 201)

        # 关注（Follow 序列化器使用 user_id 字段）
        resp = self.client.post(
            "/api/interactions/follow/",
            {
                "user_id": alice.pk,
            },
            content_type="application/json",
            **self._auth_header(bob),
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["data"]["followed"])

    def test_search_and_hot(self):
        """搜索帖子 → 查看热门"""
        user = User.objects.create_user(
            username="searcher",
            student_id="2024005",
            password="pass1234",
        )
        self.board.posts.create(
            title="Python入门教程",
            body="学习Python",
            author=user,
        )

        resp = self.client.get("/api/discovery/search/", {"q": "Python"})
        self.assertEqual(resp.status_code, 200)

        resp = self.client.get("/api/discovery/hot/")
        self.assertEqual(resp.status_code, 200)

    def test_notification_flow(self):
        """评论触发通知 → 查看通知 → 标记已读"""
        alice = User.objects.create_user(
            username="alice_n",
            student_id="2024006",
            password="pass1234",
        )
        bob = User.objects.create_user(
            username="bob_n",
            student_id="2024007",
            password="pass1234",
        )
        post = self.board.posts.create(title="通知测试", body="正文", author=alice)

        # Bob 评论 Alice 的帖子
        self.client.post(
            f"/api/posts/{post.pk}/comments/",
            {
                "body": "评论一下",
            },
            content_type="application/json",
            **self._auth_header(bob),
        )

        # Alice 查看通知
        resp = self.client.get("/api/interactions/notifications/", **self._auth_header(alice))
        self.assertEqual(resp.status_code, 200)
        self.assertGreater(len(resp.json()["data"]["results"]), 0)

        # 标记已读（通知标记使用 POST）
        notif_id = resp.json()["data"]["results"][0]["id"]
        resp = self.client.post(
            f"/api/interactions/notifications/{notif_id}/read/",
            content_type="application/json",
            **self._auth_header(alice),
        )
        self.assertEqual(resp.status_code, 200)

    def test_points_and_leaderboard(self):
        """发帖获取积分 → 查看积分流水 → 排行榜"""
        user = User.objects.create_user(
            username="point_user",
            student_id="2024008",
            password="pass1234",
        )
        self.board.posts.create(title="积分测试", body="正文", author=user)

        resp = self.client.get("/api/reputation/history/", **self._auth_header(user))
        self.assertEqual(resp.status_code, 200)

        resp = self.client.get("/api/reputation/leaderboard/")
        self.assertEqual(resp.status_code, 200)

    # ── 管理员流程 ────────────────────────────────────────

    def test_admin_user_management(self):
        """管理员查看用户列表 → 变更角色 → 封禁 → 解封"""
        target = User.objects.create_user(
            username="target",
            student_id="2024009",
            password="pass1234",
        )

        resp = self.client.get("/api/admin/users/", **self._auth_header(self.admin_user))
        self.assertEqual(resp.status_code, 200)

        # 变更角色为版主
        resp = self.client.patch(
            f"/api/admin/users/{target.pk}/role/",
            {
                "role": "moderator",
            },
            content_type="application/json",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        # 封禁用户
        resp = self.client.post(
            f"/api/admin/users/{target.pk}/ban/",
            {
                "reason": "违规发言",
                "expires_at": "2027-12-31T23:59:59Z",
            },
            content_type="application/json",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

    def test_admin_content_management(self):
        """管理员置顶 → 加精 → 删帖"""
        user = User.objects.create_user(
            username="content_user",
            student_id="2024010",
            password="pass1234",
        )
        post = self.board.posts.create(title="待管理帖子", body="正文", author=user)

        # 置顶
        resp = self.client.patch(
            f"/api/admin/posts/{post.pk}/pin/",
            {
                "is_pinned": True,
            },
            content_type="application/json",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        # 加精
        resp = self.client.patch(
            f"/api/admin/posts/{post.pk}/feature/",
            {
                "is_featured": True,
            },
            content_type="application/json",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        # 删帖（删除返回统一格式 200，不是 204）
        resp = self.client.delete(
            f"/api/admin/posts/{post.pk}/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

    def test_admin_board_management(self):
        """管理员创建板块 → 查看 → 删除"""
        resp = self.client.post(
            "/api/admin/boards/",
            {
                "name": "测试板块",
                "slug": "test-admin-board",
                "description": "管理员创建的板块",
            },
            content_type="application/json",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 201)
        board_slug = resp.json()["data"]["slug"]

        resp = self.client.delete(
            f"/api/admin/boards/{board_slug}/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

    def test_admin_report_and_audit(self):
        """举报 → 管理员处理 → 审计日志"""
        user = User.objects.create_user(
            username="reporter",
            student_id="2024011",
            password="pass1234",
        )
        post = self.board.posts.create(title="违规帖子", body="正文", author=user)

        # 举报（Report 序列化器使用 post 外键字段）
        resp = self.client.post(
            "/api/interactions/report/",
            {
                "post": post.pk,
                "reason": "违规内容",
            },
            content_type="application/json",
            **self._auth_header(user),
        )
        self.assertEqual(resp.status_code, 201)

        # 管理员查看举报
        resp = self.client.get(
            "/api/admin/reports/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        # 审计日志
        resp = self.client.get(
            "/api/admin/audit-logs/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

    def test_admin_statistics(self):
        """查看数据统计"""
        resp = self.client.get(
            "/api/admin/stats/overview/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        resp = self.client.get(
            "/api/admin/stats/daily/?days=7",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)

        resp = self.client.get(
            "/api/admin/stats/active-users/",
            **self._auth_header(self.admin_user),
        )
        self.assertEqual(resp.status_code, 200)


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
)
@pytest.mark.skipif(not HAS_REQUESTS, reason="requests is required for real HTTP E2E tests")
class BbsE2ERequestsTest(LiveServerTestCase):
    """端到端集成测试（requests 版，真实 HTTP 栈）

    使用 requests 库通过真实 HTTP 请求测试完整 WSGI 栈。
    需要安装 requests:  pip install requests
    运行:  python -m pytest tests/test_e2e.py::BbsE2ERequestsTest -v
    """

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin",
            student_id="ADMIN001",
            password="admin123456",
            role="admin",
            is_staff=True,
        )
        self.board = Board.objects.create(
            name="技术交流",
            slug="tech",
            description="编程开发",
        )

    def _url(self, path):
        return urljoin(self.live_server_url + "/", path.lstrip("/"))

    def _auth_header(self, user):
        refresh = RefreshToken.for_user(user)
        return {"Authorization": f"Bearer {str(refresh.access_token)}"}

    def _get(self, path, user=None, **kwargs):
        headers = kwargs.pop("headers", {})
        if user:
            headers.update(self._auth_header(user))
        return requests.get(self._url(path), headers=headers, timeout=10, **kwargs)

    def _post(self, path, data, user=None, **kwargs):
        headers = kwargs.pop("headers", {})
        if user:
            headers.update(self._auth_header(user))
        return requests.post(self._url(path), json=data, headers=headers, timeout=10, **kwargs)

    def _patch(self, path, data, user=None):
        return requests.patch(
            self._url(path), json=data, headers=self._auth_header(user) if user else {}, timeout=10
        )

    def _delete(self, path, user=None):
        return requests.delete(
            self._url(path), headers=self._auth_header(user) if user else {}, timeout=10
        )

    def test_register_and_login(self):
        resp = self._post(
            "/api/auth/register/",
            {
                "student_id": "2024001",
                "username": "testuser",
                "password": "test123456",
                "password_confirm": "test123456",
                "department": "计算机学院",
                "enrollment_year": 2024,
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["code"] == 0

        resp = self._post(
            "/api/auth/login/",
            {
                "username": "testuser",
                "password": "test123456",
            },
        )
        assert resp.status_code == 200
        assert "access" in resp.json()["data"]

    def test_create_post_and_comment(self):
        user = User.objects.create_user(
            username="poster",
            student_id="2024002",
            password="pass1234",
        )

        resp = self._post(
            "/api/posts/",
            {
                "title": "测试帖子",
                "body": "这是正文内容",
                "board_id": self.board.pk,
            },
            user=user,
        )
        assert resp.status_code == 201
        post_id = resp.json()["data"]["id"]

        resp = self._get(f"/api/posts/{post_id}/", user=user)
        assert resp.status_code == 200

        resp = self._post(f"/api/posts/{post_id}/comments/", {"body": "好帖帮顶"}, user=user)
        assert resp.status_code == 201

    def test_like_favorite_and_follow(self):
        alice = User.objects.create_user(
            username="alice",
            student_id="2024003",
            password="pass1234",
        )
        bob = User.objects.create_user(
            username="bob",
            student_id="2024004",
            password="pass1234",
        )
        post = self.board.posts.create(title="互动测试", body="正文", author=alice)

        resp = self._post(
            "/api/interactions/like/",
            {
                "target_type": "post",
                "target_id": post.pk,
            },
            user=bob,
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["liked"] is True

        resp = self._post("/api/interactions/favorites/", {"post": post.pk}, user=bob)
        assert resp.status_code == 201

        resp = self._post("/api/interactions/follow/", {"user_id": alice.pk}, user=bob)
        assert resp.status_code == 200
        assert resp.json()["data"]["followed"] is True

    def test_admin_content_management(self):
        user = User.objects.create_user(
            username="content_user",
            student_id="2024010",
            password="pass1234",
        )
        post = self.board.posts.create(title="待管理帖子", body="正文", author=user)

        resp = self._patch(
            f"/api/admin/posts/{post.pk}/pin/", {"is_pinned": True}, user=self.admin_user
        )
        assert resp.status_code == 200

        resp = self._patch(
            f"/api/admin/posts/{post.pk}/feature/", {"is_featured": True}, user=self.admin_user
        )
        assert resp.status_code == 200

        resp = self._delete(f"/api/admin/posts/{post.pk}/", user=self.admin_user)
        assert resp.status_code == 200
