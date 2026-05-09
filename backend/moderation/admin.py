"""
moderation 后台管理注册。

将 AuditLog（审计日志）注册到 Django Admin。
"""

from django.contrib import admin

from .models import AuditLog, Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """
    举报记录后台管理。

    列表显示字段：
        reporter: 举报人
        post: 被举报帖子
        comment: 被举报回帖
        status: 处理状态
        created_at: 创建时间
    """
    list_display = ("reporter", "post", "comment", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("reporter__username", "reporter__student_id", "reason")
    readonly_fields = ("created_at",)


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
