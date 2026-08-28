from copy import deepcopy

from django.conf import settings
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
from django.db import connections
from django.db.models import Sum
from rest_framework.test import APIRequestFactory, force_authenticate

from accounts.models import User
from interactions.models import Like, Notification
from posts.models import Board, Comment, Post
from reputation.models import PointRule, PointTransaction, UserLevel
from reputation.views import LeaderboardView, PointHistoryView, UserLevelView


class Command(BaseCommand):
    """积分场景测试命令，在内存数据库中验证积分逻辑"""

    help = "Run a realistic reputation scenario against an isolated in-memory database."
    requires_system_checks = []
    requires_migrations_checks = False

    def add_arguments(self, parser):
        """添加命令行参数"""
        parser.add_argument(
            "--silent",
            action="store_true",
            help="Only raise on failure and suppress the success summary.",
        )

    def handle(self, *args, **options):
        """执行测试场景的主逻辑"""
        original_databases = deepcopy(settings.DATABASES)
        try:
            self._configure_memory_database()
            self._create_schema()
            summary = self._run_scenario()
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        finally:
            settings.DATABASES = original_databases
            connections.close_all()

        if not options["silent"]:
            self.stdout.write(self.style.SUCCESS("Reputation scenario passed."))
            for line in summary:
                self.stdout.write(line)

    def _configure_memory_database(self):
        """配置使用内存数据库"""
        settings.DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        }
        connections.close_all()

    def _create_schema(self):
        """在内存数据库中创建所有必要的表"""
        models_to_create = [
            ContentType,
            Permission,
            Group,
            User,
            Board,
            Post,
            Comment,
            Notification,
            PointRule,
            PointTransaction,
            UserLevel,
            Like,
        ]
        with connections["default"].schema_editor() as schema_editor:
            for model in models_to_create:
                schema_editor.create_model(model)

    def _run_scenario(self):
        """运行完整的积分测试场景并返回结果"""
        PointRule.objects.bulk_create(
            [
                PointRule(action="post", points=5, description="发帖", enabled=True),
                PointRule(action="comment", points=2, description="回帖", enabled=True),
                PointRule(action="liked", points=1, description="被赞", enabled=True),
                PointRule(action="featured", points=10, description="被加精", enabled=True),
            ]
        )
        UserLevel.objects.bulk_create(
            [
                UserLevel(name="Bronze", min_points=0, title="新手", privileges="基础发言"),
                UserLevel(
                    name="Silver", min_points=10, title="活跃用户", privileges="更多发言权限"
                ),
                UserLevel(name="Gold", min_points=15, title="资深用户", privileges="优先推荐"),
            ]
        )

        alice = User.objects.create_user(
            username="alice",
            student_id="20260001",
            email="alice@example.com",
            password="pwd12345",
        )
        bob = User.objects.create_user(
            username="bob",
            student_id="20260002",
            email="bob@example.com",
            password="pwd12345",
        )

        board = Board.objects.create(name="技术交流", slug="tech", description="技术与学习讨论")

        post = Post.objects.create(
            title="期末复习经验",
            body="分享一下高效复习方法。",
            author=alice,
            board=board,
        )
        post.is_featured = True
        post.save(update_fields=["is_featured", "updated_at"])

        comment = Comment.objects.create(
            post=post,
            author=bob,
            body="这个思路很实用，我也试试。",
        )

        like = Like.objects.create(
            user=bob,
            content_type=ContentType.objects.get_for_model(Post),
            object_id=post.pk,
        )

        alice_total = (
            PointTransaction.objects.filter(user=alice).aggregate(total=Sum("amount"))["total"] or 0
        )
        bob_total = (
            PointTransaction.objects.filter(user=bob).aggregate(total=Sum("amount"))["total"] or 0
        )
        alice_history_count = PointTransaction.objects.filter(user=alice).count()
        bob_history_count = PointTransaction.objects.filter(user=bob).count()
        notification_count = Notification.objects.count()

        expected_alice_total = 16
        expected_bob_total = 2
        expected_alice_history_count = 3
        expected_bob_history_count = 1
        expected_notification_count = 2

        if alice_total != expected_alice_total:
            raise CommandError(
                f"alice total points mismatch: {alice_total} != {expected_alice_total}"
            )
        if bob_total != expected_bob_total:
            raise CommandError(f"bob total points mismatch: {bob_total} != {expected_bob_total}")
        if alice_history_count != expected_alice_history_count:
            raise CommandError(
                f"alice transaction count mismatch: {alice_history_count} != {expected_alice_history_count}"
            )
        if bob_history_count != expected_bob_history_count:
            raise CommandError(
                f"bob transaction count mismatch: {bob_history_count} != {expected_bob_history_count}"
            )
        if notification_count != expected_notification_count:
            raise CommandError(
                f"notification count mismatch: {notification_count} != {expected_notification_count}"
            )

        rf = APIRequestFactory()

        history_request = rf.get("/api/reputation/history/")
        force_authenticate(history_request, user=alice)
        history_response = PointHistoryView.as_view()(history_request)
        if history_response.status_code != 200:
            raise CommandError(f"history view failed: {history_response.status_code}")
        history_payload = history_response.data
        if history_payload["count"] != expected_alice_history_count:
            raise CommandError(
                f"history payload count mismatch: {history_payload['count']} != {expected_alice_history_count}"
            )

        leaderboard_request = rf.get("/api/reputation/leaderboard/?period=all&limit=10")
        leaderboard_response = LeaderboardView.as_view()(leaderboard_request)
        if leaderboard_response.status_code != 200:
            raise CommandError(f"leaderboard view failed: {leaderboard_response.status_code}")
        if not leaderboard_response.data or leaderboard_response.data[0]["username"] != "alice":
            raise CommandError("leaderboard did not rank alice first")

        level_request = rf.get("/api/reputation/level/")
        force_authenticate(level_request, user=alice)
        level_response = UserLevelView.as_view()(level_request)
        if level_response.status_code != 200:
            raise CommandError(f"level view failed: {level_response.status_code}")
        if level_response.data["name"] != "Gold":
            raise CommandError(f"level mismatch: {level_response.data['name']} != Gold")

        return [
            f"alice total points: {alice_total}",
            f"bob total points: {bob_total}",
            f"transactions: alice={alice_history_count}, bob={bob_history_count}",
            f"notifications: {notification_count}",
            f"created objects: board={board.pk}, post={post.pk}, comment={comment.pk}, like={like.pk}",
        ]
