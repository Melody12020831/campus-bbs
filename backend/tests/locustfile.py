"""
Locust 负载测试脚本 — Campus BBS

使用方式:
  cd backend
  pip install locust
  python manage.py migrate && python manage.py seed_boards && python manage.py runserver
  locust -f tests/locustfile.py --host=http://localhost:8000

生成 CSV 报告:
  locust -f tests/locustfile.py --host=http://localhost:8000 --csv=reports/performance/report --headless -u 50 -r 10 -t 60s
"""

import random
from locust import HttpUser, task, between


class BbsUser(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self):
        resp = self.client.post("/api/auth/login/", json={
            "username": "2024001", "password": "test123456",
        })
        self.token = resp.json().get("data", {}).get("access", "")
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

    @task(5)
    def list_posts(self):
        self.client.get("/api/posts/", headers=self.headers)

    @task(3)
    def list_boards(self):
        self.client.get("/api/posts/boards/")

    @task(3)
    def view_hot(self):
        self.client.get("/api/discovery/hot/")

    @task(2)
    def search_posts(self):
        self.client.get("/api/discovery/search/", params={"q": "测试"}, headers=self.headers)

    @task(2)
    def view_notifications(self):
        self.client.get("/api/interactions/notifications/", headers=self.headers)

    @task(1)
    def view_leaderboard(self):
        self.client.get("/api/reputation/leaderboard/")
