from django.contrib import admin

from .models import PointRule, PointTransaction, UserLevel


@admin.register(PointTransaction)
class PointTransactionAdmin(admin.ModelAdmin):
    """积分流水后台管理"""
    list_display = ("user", "amount", "reason", "post", "comment", "created_at")
    list_filter = ("reason", "created_at")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)


@admin.register(PointRule)
class PointRuleAdmin(admin.ModelAdmin):
    """积分规则后台管理"""
    list_display = ("action", "points", "enabled")
    list_editable = ("points", "enabled")
    search_fields = ("action",)


@admin.register(UserLevel)
class UserLevelAdmin(admin.ModelAdmin):
    """用户等级后台管理"""
    list_display = ("name", "min_points", "title")
    ordering = ("-min_points",)
