from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import BanRecord, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户后台管理"""
    list_display = ("student_id", "username", "department", "enrollment_year", "is_staff")
    search_fields = ("student_id", "username", "department")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Campus Info", {"fields": ("student_id", "department", "enrollment_year")}),
    )


@admin.register(BanRecord)
class BanRecordAdmin(admin.ModelAdmin):
    """封禁记录后台管理"""

    list_display = ("user", "moderator", "reason", "expires_at", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("user__username", "moderator__username", "reason")
    readonly_fields = ("created_at",)
