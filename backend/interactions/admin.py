from django.contrib import admin

from .models import Favorite, Follow, Like, Notification, Report


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    """点赞后台管理"""
    list_display = ("user", "content_type", "object_id", "created_at")
    list_filter = ("content_type", "created_at")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """收藏后台管理"""
    list_display = ("user", "post", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "post__title")
    readonly_fields = ("created_at",)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    """关注后台管理"""
    list_display = ("follower", "following", "created_at")
    list_filter = ("created_at",)
    search_fields = ("follower__username", "following__username")
    readonly_fields = ("created_at",)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """通知后台管理"""
    list_display = ("recipient", "sender", "type", "post", "is_read", "created_at")
    list_filter = ("type", "is_read", "created_at")
    search_fields = ("recipient__username", "sender__username")
    readonly_fields = ("created_at",)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """举报后台管理"""
    list_display = ("reporter", "post", "comment", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("reporter__username", "reason")
    readonly_fields = ("created_at",)
