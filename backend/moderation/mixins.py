"""
moderation mixin 定义。

提供自动记录审计日志的工具函数和混入类。
"""

import json

from .models import AuditLog


def log_audit(request, action, target_type, target_id, detail=None):
    """
    记录一条审计日志。

    用于管理后台的关键操作（封禁、删帖、改角色等）自动留痕。

    参数:
        request: HTTP 请求对象（从中获取操作人）
        action: 操作类型，如 "ban_user"、"delete_post"、"change_role"
        target_type: 操作对象类型，如 "user"、"post"、"comment"、"board"
        target_id: 操作对象的数据库 ID
        detail: 操作详情，可为 dict 或 str；为 dict 时会自动转 JSON
    返回:
        AuditLog: 创建的审计日志对象
    """
    if detail is not None and not isinstance(detail, str):
        detail = json.dumps(detail, ensure_ascii=False)

    return AuditLog.objects.create(
        operator=request.user if request.user.is_authenticated else None,
        action=action,
        target_type=target_type,
        target_id=target_id,
        detail=detail or "",
    )
