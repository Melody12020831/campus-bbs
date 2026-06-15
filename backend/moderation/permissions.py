"""
moderation 权限定义。

提供管理后台专用的权限控制类。
"""

from rest_framework import permissions


class IsAdminOrModerator(permissions.BasePermission):
    """
    仅允许管理员（role=admin）和版主（role=moderator）访问。
    """

    def has_permission(self, request, view):
        """检查用户是否为管理员或版主"""
        return request.user.is_authenticated and (
            request.user.role in ("admin", "moderator") or request.user.is_staff
        )


class IsAdmin(permissions.BasePermission):
    """
    仅允许管理员（role=admin）访问。
    """

    def has_permission(self, request, view):
        """检查用户是否为管理员"""
        return request.user.is_authenticated and (
            request.user.role == "admin" or request.user.is_superuser
        )
