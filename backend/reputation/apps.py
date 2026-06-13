from django.apps import AppConfig


class ReputationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reputation'

    def ready(self):
        # Register signals
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass

        # Ensure PointRule records exist for all actions
        try:
            from .models import PointRule, UserLevel

            default_rules = [
                {"action": "post", "points": 5, "description": "发帖"},
                {"action": "comment", "points": 2, "description": "回帖"},
                {"action": "liked", "points": 1, "description": "被赞"},
                {"action": "featured", "points": 10, "description": "被加精"},
                {"action": "daily_login", "points": 1, "description": "每日登录"},
                {"action": "favorite", "points": 1, "description": "帖子被收藏"},
            ]
            existing_actions = set(PointRule.objects.values_list("action", flat=True))
            for rule_data in default_rules:
                if rule_data["action"] not in existing_actions:
                    PointRule.objects.create(**rule_data, enabled=True)

            default_levels = [
                {"name": "Bronze", "min_points": 0, "title": "新手", "privileges": "基础发言"},
                {"name": "Silver", "min_points": 10, "title": "活跃用户", "privileges": "更多发言权限"},
                {"name": "Gold", "min_points": 15, "title": "资深用户", "privileges": "优先推荐"},
            ]
            existing_levels = set(UserLevel.objects.values_list("name", flat=True))
            for level_data in default_levels:
                if level_data["name"] not in existing_levels:
                    UserLevel.objects.create(**level_data)
        except Exception:
            pass
