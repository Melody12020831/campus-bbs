"""
moderation 后台管理注册。

将 AuditLog（审计日志）注册到 Django Admin。
"""

from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    审计日志后台管理。

    列表显示字段：
        operator: 操作人
        action: 操作类型
        target_type: 对象类型
        target_id: 对象 ID
        created_at: 操作时间
    """

    list_display = ("operator", "action", "target_type", "target_id", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("operator__username", "action", "detail")
    readonly_fields = ("created_at",)
