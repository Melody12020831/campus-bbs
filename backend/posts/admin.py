from django.contrib import admin

from .models import Board, Comment, Post


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """板块后台管理"""
    list_display = ("name", "slug", "parent", "moderator")
    list_filter = ("parent",)
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """帖子后台管理"""
    list_display = (
        "title",
        "board",
        "author",
        "is_anonymous",
        "is_pinned",
        "is_featured",
        "is_draft",
        "view_count",
        "created_at",
    )
    list_filter = ("board", "is_pinned", "is_featured", "is_draft", "created_at")
    search_fields = ("title", "body", "author__username", "author__student_id")
    readonly_fields = ("view_count", "created_at", "updated_at")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """评论后台管理"""
    list_display = ("post", "author", "parent", "quote", "is_anonymous", "created_at")
    list_filter = ("is_anonymous", "created_at")
    search_fields = ("body", "author__username", "author__student_id", "post__title")
    readonly_fields = ("created_at",)
