import os
import random
import sys
from pathlib import Path

from locust import HttpUser, between, task

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campus_bbs.settings")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.db import connections
from rest_framework_simplejwt.tokens import RefreshToken

from posts.models import Post

PERF_PASSWORD = os.getenv("PERF_PASSWORD", "PerfTest12345")
USER_COUNT = int(os.getenv("PERF_USER_COUNT", "120"))
POST_ID_MAX = int(os.getenv("PERF_POST_ID_MAX", "800"))
PERF_ENABLE_WRITES = os.getenv("PERF_ENABLE_WRITES", "0") == "1"
PERF_INCLUDE_DETAIL = os.getenv("PERF_INCLUDE_DETAIL", "0") == "1"
BOARD_SLUGS = [
    "perf-campus-life",
    "perf-academic",
    "perf-secondhand",
    "perf-jobs",
    "perf-water",
    "perf-tech",
    "perf-love",
    "perf-food",
]

User = get_user_model()
PERF_POST_IDS = list(
    Post.objects.filter(title__startswith="性能测试帖子")
    .values_list("id", flat=True)[:5000],
)
PERF_USER_TOKENS = {
    user.username: str(RefreshToken.for_user(user).access_token)
    for user in User.objects.filter(username__startswith="perf_user_")[:USER_COUNT]
}
PERF_ADMIN_TOKEN = ""
perf_admin = User.objects.filter(username="perf_admin").first()
if perf_admin is not None:
    PERF_ADMIN_TOKEN = str(RefreshToken.for_user(perf_admin).access_token)
connections.close_all()


class ApiUser(HttpUser):
    abstract = True
    wait_time = between(0.5, 2.0)

    def auth_headers(self):
        if not getattr(self, "access_token", ""):
            return {}
        return {"Authorization": f"Bearer {self.access_token}"}

    def use_token_for(self, username):
        # 压测业务接口时绕过登录限流，避免 5/min 登录限流把后续请求都变成 401。
        self.access_token = PERF_USER_TOKENS.get(username, "")

    def random_post_id(self):
        if PERF_POST_IDS:
            return random.choice(PERF_POST_IDS)
        return random.randint(1, POST_ID_MAX)


class AnonymousBrowseUser(ApiUser):
    weight = 2

    @task(20)
    def browse_posts(self):
        self.client.get(
            "/api/posts/",
            params={"page": 1, "ordering": "-created_at"},
            name="/api/posts/",
        )

    @task(15)
    def view_post_detail(self):
        if not PERF_INCLUDE_DETAIL:
            self.browse_posts()
            return
        self.client.get(
            f"/api/posts/{self.random_post_id()}/",
            name="/api/posts/{id}/",
        )

    @task(10)
    def browse_boards(self):
        self.client.get("/api/posts/boards/", name="/api/posts/boards/")

    @task(10)
    def search_posts(self):
        keyword = random.choice(["性能", "测试", "帖子", "评论"])
        self.client.get(
            "/api/discovery/search/",
            params={"q": keyword},
            name="/api/discovery/search/",
        )

    @task(8)
    def hot_posts(self):
        self.client.get(
            "/api/discovery/hot/",
            params={"period": "week"},
            name="/api/discovery/hot/",
        )


class AuthenticatedUser(ApiUser):
    weight = 8

    def on_start(self):
        user_index = random.randint(1, USER_COUNT)
        self.use_token_for(f"perf_user_{user_index:04d}")

    @task(20)
    def browse_posts(self):
        self.client.get(
            "/api/posts/",
            headers=self.auth_headers(),
            params={"page": 1, "ordering": "-created_at"},
            name="/api/posts/",
        )

    @task(20)
    def view_post_detail(self):
        if not PERF_INCLUDE_DETAIL:
            self.browse_posts()
            return
        self.client.get(
            f"/api/posts/{self.random_post_id()}/",
            headers=self.auth_headers(),
            name="/api/posts/{id}/",
        )

    @task(8)
    def browse_board_posts(self):
        self.client.get(
            "/api/posts/",
            headers=self.auth_headers(),
            params={"board": random.choice(BOARD_SLUGS)},
            name="/api/posts/?board=",
        )

    @task(10)
    def toggle_like(self):
        if not PERF_ENABLE_WRITES:
            self.notifications()
            return
        self.client.post(
            "/api/interactions/like/",
            headers=self.auth_headers(),
            json={"target_type": "post", "target_id": self.random_post_id()},
            name="/api/interactions/like/",
        )

    @task(5)
    def add_favorite(self):
        if not PERF_ENABLE_WRITES:
            self.point_history()
            return
        self.client.post(
            "/api/interactions/favorites/",
            headers=self.auth_headers(),
            json={"post": self.random_post_id()},
            name="/api/interactions/favorites/",
        )

    @task(5)
    def create_comment(self):
        if not PERF_ENABLE_WRITES:
            self.leaderboard()
            return
        self.client.post(
            f"/api/posts/{self.random_post_id()}/comments/",
            headers=self.auth_headers(),
            json={"body": "Locust 性能测试评论"},
            name="/api/posts/{id}/comments/",
        )

    @task(5)
    def notifications(self):
        self.client.get(
            "/api/interactions/notifications/",
            headers=self.auth_headers(),
            name="/api/interactions/notifications/",
        )

    @task(3)
    def leaderboard(self):
        self.client.get(
            "/api/reputation/leaderboard/",
            params={"period": "week", "limit": 50},
            name="/api/reputation/leaderboard/",
        )

    @task(3)
    def point_history(self):
        self.client.get(
            "/api/reputation/history/",
            headers=self.auth_headers(),
            name="/api/reputation/history/",
        )


class AdminUser(ApiUser):
    weight = 1

    def on_start(self):
        self.access_token = PERF_ADMIN_TOKEN

    @task(6)
    def admin_stats(self):
        self.client.get(
            "/api/admin/stats/overview/",
            headers=self.auth_headers(),
            name="/api/admin/stats/overview/",
        )

    @task(4)
    def admin_reports(self):
        self.client.get(
            "/api/admin/reports/",
            headers=self.auth_headers(),
            name="/api/admin/reports/",
        )

    @task(4)
    def admin_posts(self):
        self.client.get(
            "/api/admin/posts/",
            headers=self.auth_headers(),
            name="/api/admin/posts/",
        )
