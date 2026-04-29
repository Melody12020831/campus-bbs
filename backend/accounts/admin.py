from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("student_id", "username", "department", "enrollment_year", "is_staff")
    search_fields = ("student_id", "username", "department")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Campus Info", {"fields": ("student_id", "department", "enrollment_year")}),
    )
