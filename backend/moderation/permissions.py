"""
moderation 权限定义。

提供管理后台专用的权限控制类。
"""

from rest_framework import permissions


class IsAdminOrModerator(permissions.BasePermission):
    """
    仅允许管理员（role=admin）和版主（role=moderator）访问。

    检查流程：
        1. 用户必须已登录
        2. 用户的 role 字段必须是 'admin' 或 'moderator'
        3. 兼容 Django is_staff 标记（管理员通常也是 staff）

    用法：
        permission_classes = [IsAdminOrModerator]
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role in ("admin", "moderator") or request.user.is_staff
        )


class IsAdmin(permissions.BasePermission):
    """
    仅允许管理员（role=admin）访问。

    与 IsAdminOrModerator 的区别：
        版主（role=moderator）无法通过此检查。

    检查流程：
        1. 用户必须已登录
        2. 用户的 role 字段必须是 'admin'
        3. 兼容 Django is_staff + is_superuser 标记

    用法：
        permission_classes = [IsAdmin]
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == "admin" or request.user.is_superuser
        )
