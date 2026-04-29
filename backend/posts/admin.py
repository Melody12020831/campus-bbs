from django.contrib import admin
from .models import Post, Category, Like

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "is_anonymous", "view_count", "created_at")
    list_filter = ("is_anonymous", "category", "created_at")
    search_fields = ("title", "body")

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
