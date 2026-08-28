from contextlib import suppress

from django.apps import AppConfig


class ReputationConfig(AppConfig):
    """积分应用配置"""
    default_auto_field = "django.db.models.BigAutoField"
    name = "reputation"

    def ready(self):
        """应用就绪时注册信号"""
        with suppress(Exception):
            from . import signals  # noqa: F401
