from django.apps import AppConfig


class ModerationConfig(AppConfig):
    """审核应用配置"""
    default_auto_field = "django.db.models.BigAutoField"
    name = "moderation"
