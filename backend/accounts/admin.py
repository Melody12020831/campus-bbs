# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import BanRecord, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("student_id", "username", "department", "enrollment_year", "is_staff")
    search_fields = ("student_id", "username", "department")
    # 在后台编辑页追加自定义字段
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Campus Info", {"fields": ("student_id", "department", "enrollment_year")}),
    )


@admin.register(BanRecord)
class BanRecordAdmin(admin.ModelAdmin):
    """
    封禁记录后台管理
    """

    # 列表页显示的字段
    list_display = ("user", "moderator", "reason", "expires_at", "is_active", "created_at")
    # 过滤器：支持按是否生效、封禁时间筛选
    list_filter = ("is_active", "created_at")
    # 搜索框：支持按被封禁人用户名、执行人用户名搜索
    search_fields = ("user__username", "moderator__username", "reason")
    # 设置只读字段，防止手动篡改创建时间
    readonly_fields = ("created_at",)
