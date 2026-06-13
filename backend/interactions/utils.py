import hashlib

from django.conf import settings


def generate_anonymous_id(user_id: int, post_id: int) -> str:
    """
    为同一用户在同一帖子下生成一致的匿名 ID。
    同一用户 + 同一帖子 → 永远返回相同的匿名标识。
    不同用户或不同帖子 → 返回不同的匿名标识。
    """
    salt = getattr(settings, "SECRET_KEY", "")
    raw = f"{salt}:{user_id}:{post_id}"
    digest = hashlib.sha256(raw.encode()).hexdigest()[:8]
    return f"匿名{digest}"
