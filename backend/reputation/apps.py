from contextlib import suppress

from django.apps import AppConfig


class ReputationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "reputation"

    def ready(self):
        # Register signals
        with suppress(Exception):
            from . import signals  # noqa: F401
