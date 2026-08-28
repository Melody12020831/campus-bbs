"""
Locust 负载测试脚本 — Campus BBS

每个虚拟用户启动时：
  1. 通过 Django ORM 创建独立账号
  2. 通过 Django ORM 直接签发 JWT token（不走 HTTP 登录，避免限流）

运行方式:
  cd backend

  # 1. 准备数据
  python manage.py migrate
  python seed.py

  # 2. 启动 Django 服务
  python manage.py runserver

  # 3. （新终端）安装 locust 并运行压测
  pip install locust
  locust -f tests/locustfile.py --host=http://localhost:8000

  # 4. 打开浏览器访问 http://localhost:8089
  #    设置 Number of users=50, Spawn rate=10, 点击 Start

CSV 报告（无头模式）:
  locust -f tests/locustfile.py --host=http://localhost:8000 \
    --csv=reports/performance/report --headless -u 50 -r 10 -t 60s
"""

import os

import django
from locust import HttpUser, between, task

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campus_bbs.settings")
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
django.setup()

from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

from posts.models import Board, Post

User = get_user_model()


class BbsUser(HttpUser):
    wait_time = between(0.5, 2)
    counter = 0

    def on_start(self):
        cls = self.__class__
        cls.counter += 1
        uid = cls.counter
        user, _ = User.objects.get_or_create(
            username=f"locust_{uid}",
            defaults={
                "student_id": f"LOC{uid:06d}",
                "password": "test123456",
            },
        )
        if not _:
            user.set_password("test123456")
            user.save(update_fields=["password"])
        refresh = RefreshToken.for_user(user)
        self.token = str(refresh.access_token)
        self.headers = {"Authorization": f"Bearer {self.token}"}

    @task(5)
    def list_posts(self):
        self.client.get("/api/posts/", headers=self.headers, name="/api/posts/")

    @task(4)
    def list_boards(self):
        self.client.get("/api/posts/boards/", name="/api/posts/boards/")

    @task(3)
    def view_hot(self):
        self.client.get("/api/discovery/hot/", name="/api/discovery/hot/")

    @task(3)
    def view_post_detail(self):
        post_id = (Post.objects.count() - 1) or 1
        self.client.get(
            f"/api/posts/{post_id}/",
            headers=self.headers,
            name="/api/posts/{id}/",
        )

    @task(3)
    def search_posts(self):
        self.client.get(
            "/api/discovery/search/",
            params={"q": "测试"},
            headers=self.headers,
            name="/api/discovery/search/",
        )

    @task(2)
    def view_notifications(self):
        self.client.get(
            "/api/interactions/notifications/",
            headers=self.headers,
            name="/api/interactions/notifications/",
        )

    @task(2)
    def like_post(self):
        post_id = (Post.objects.count() - 1) or 1
        self.client.post(
            "/api/interactions/like/",
            json={"target_type": "post", "target_id": post_id},
            headers=self.headers,
            name="/api/interactions/like/",
        )

    @task(2)
    def view_board(self):
        board = Board.objects.first()
        if board:
            self.client.get(
                f"/api/posts/boards/{board.slug}/",
                name="/api/posts/boards/{slug}/",
            )

    @task(2)
    def view_profile(self):
        self.client.get("/api/auth/me/", headers=self.headers, name="/api/auth/me/")

    @task(1)
    def view_leaderboard(self):
        self.client.get(
            "/api/reputation/leaderboard/",
            name="/api/reputation/leaderboard/",
        )

    @task(1)
    def view_reputation_history(self):
        self.client.get(
            "/api/reputation/history/",
            headers=self.headers,
            name="/api/reputation/history/",
        )

    @task(1)
    def favorite_post(self):
        post_id = (Post.objects.count() - 1) or 1
        self.client.post(
            "/api/interactions/favorites/",
            json={"post": post_id},
            headers=self.headers,
            name="/api/interactions/favorites/",
        )
