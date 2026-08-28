from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Object-level permission for post and comment APIs.

    Safe methods are public. Mutating methods are limited to the object author
    so clients cannot edit or delete content owned by other users.
    """

    def has_object_permission(self, request, view, obj):
        """检查用户是否为对象作者，安全方法允许任意访问"""
        if request.method in permissions.SAFE_METHODS:
            return True
        return getattr(obj, "author_id", None) == getattr(request.user, "id", None)
