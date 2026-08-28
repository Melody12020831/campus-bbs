from django.apps import AppConfig


class InteractionsConfig(AppConfig):
    """互动应用配置"""
    default_auto_field = "django.db.models.BigAutoField"
    name = "interactions"

    def ready(self):
        """应用就绪时导入信号"""
        import interactions.signals  # noqa: F401
