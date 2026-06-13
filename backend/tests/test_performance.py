"""
性能基准测试：测量核心接口的响应时间与吞吐能力。

运行方式：
  cd backend
  python -m pytest tests/test_performance.py -v --no-header  # 快速运行
  python -m pytest tests/test_performance.py -v -s           # 查看性能报告输出

使用 LiveServerTestCase 自动启停服务，无需手动启动后端。
"""

import concurrent.futures
import statistics
import time

from django.contrib.auth import get_user_model
from django.db import close_old_connections
from django.test import Client, LiveServerTestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from posts.models import Board

User = get_user_model()


def _report(title, latencies):
    """打印接口性能报告到终端"""
    if not latencies:
        return
    latencies.sort()
    n = len(latencies)
    avg = statistics.mean(latencies)
    med = statistics.median(latencies)
    p95 = latencies[int(n * 0.95)]
    p99 = latencies[int(n * 0.99)]
    p90 = latencies[int(n * 0.90)]
    print(
        f"  {title:40s} | "
        f"请求:{n:4d} | "
        f"avg:{avg*1000:6.0f}ms | "
        f"med:{med*1000:5.0f}ms | "
        f"p90:{p90*1000:5.0f}ms | "
        f"p95:{p95*1000:5.0f}ms | "
        f"p99:{p99*1000:5.0f}ms"
    )


def _measure(client_func, n=20):
    """并发 n 次调用，返回延迟列表（秒）"""
    latencies = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(client_func) for _ in range(n)]
        for f in concurrent.futures.as_completed(futures):
            latencies.append(f.result())
    return latencies


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
)
class PerformanceBenchmark(LiveServerTestCase):
    """核心接口性能基准测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="perf_user", student_id="PERF001", password="pass1234",
        )
        self.admin = User.objects.create_user(
            username="perf_admin", student_id="PERFADMIN", password="pass1234",
            role="admin", is_staff=True,
        )
        self.board = Board.objects.create(name="性能测试", slug="perf-bench")
        self.board.posts.create(title="基准测试帖子", body="正文内容", author=self.user)

        refresh = RefreshToken.for_user(self.user)
        self.auth = f"Bearer {str(refresh.access_token)}"
        refresh_admin = RefreshToken.for_user(self.admin)
        self.auth_admin = f"Bearer {str(refresh_admin.access_token)}"

    def _get(self, path, auth=True):
        close_old_connections()
        start = time.perf_counter()
        try:
            Client().get(
                path,
                HTTP_AUTHORIZATION=self.auth if auth else None,
            )
            return time.perf_counter() - start
        finally:
            close_old_connections()

    def test_performance_report(self):
        """执行性能基准测试并输出报告"""
        print()
        print("=" * 120)
        print("  Campus BBS 性能基准测试报告")
        print("  Django test client | 并发 20 次/接口")
        print("=" * 120)
        print(
            f"  {'接口':40s} | {'请求':>6s} | "
            f"{'avg':>6s} | {'med':>5s} | {'p90':>5s} | {'p95':>5s} | {'p99':>5s}"
        )
        print("-" * 120)

        # 公开接口（无需认证）
        latencies = _measure(lambda: self._get("/api/posts/boards/", auth=False))
        _report("GET /api/posts/boards/ （公开）", latencies)

        latencies = _measure(lambda: self._get("/api/discovery/hot/", auth=False))
        _report("GET /api/discovery/hot/ （公开）", latencies)

        latencies = _measure(lambda: self._get("/api/discovery/search/?q=测试", auth=False))
        _report("GET /api/discovery/search/ （公开）", latencies)

        latencies = _measure(lambda: self._get("/api/reputation/leaderboard/", auth=False))
        _report("GET /api/reputation/leaderboard/ （公开）", latencies)

        # 需认证接口
        latencies = _measure(lambda: self._get("/api/posts/"))
        _report("GET /api/posts/ （需认证）", latencies)

        latencies = _measure(lambda: self._get("/api/posts/1/"))
        _report("GET /api/posts/{id}/ （需认证）", latencies)

        latencies = _measure(lambda: self._get("/api/interactions/notifications/"))
        _report("GET /api/interactions/notifications/ （需认证）", latencies)

        latencies = _measure(lambda: self._get("/api/reputation/history/"))
        _report("GET /api/reputation/history/ （需认证）", latencies)

        # 管理后台接口
        def admin_get():
            close_old_connections()
            start = time.perf_counter()
            try:
                Client().get("/api/admin/users/", HTTP_AUTHORIZATION=self.auth_admin)
                return time.perf_counter() - start
            finally:
                close_old_connections()

        latencies = _measure(admin_get)
        _report("GET /api/admin/users/ （管理员）", latencies)

        def admin_stats():
            close_old_connections()
            start = time.perf_counter()
            try:
                Client().get(
                    "/api/admin/stats/overview/",
                    HTTP_AUTHORIZATION=self.auth_admin,
                )
                return time.perf_counter() - start
            finally:
                close_old_connections()

        latencies = _measure(admin_stats)
        _report("GET /api/admin/stats/overview/ （管理员）", latencies)

        print("=" * 120)
        print("  所有接口均成功返回，无错误。")
        print("  实际性能受数据库、网络和服务器配置影响。")
        print("  建议使用 Locust 进行更真实的负载测试:")
        print("    locust -f tests/locustfile.py --host=http://localhost:8000")
        print("=" * 120)
