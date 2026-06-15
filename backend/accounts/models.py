from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """用户模型，扩展学号、昵称、院系、角色等字段"""
    ROLE_USER = "user"
    ROLE_MODERATOR = "moderator"
    ROLE_ADMIN = "admin"

    ROLE_CHOICES = [
        (ROLE_USER, "普通用户"),
        (ROLE_MODERATOR, "版主"),
        (ROLE_ADMIN, "管理员"),
    ]

    student_id = models.CharField(max_length=20, unique=True, verbose_name="学号")
    nickname = models.CharField(max_length=50, blank=True, verbose_name="昵称")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True, verbose_name="头像")
    signature = models.TextField(max_length=200, blank=True, verbose_name="个性签名")
    department = models.CharField(max_length=100, blank=True, verbose_name="院系")
    enrollment_year = models.PositiveIntegerField(null=True, blank=True, verbose_name="入学年份")
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES, default=ROLE_USER, verbose_name="角色"
    )
    REQUIRED_FIELDS = ["student_id", "email"]

    class Meta:
        """用户模型元数据"""
        db_table = "users"
        verbose_name = "用户"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回用户的学号和院系"""
        return f"{self.student_id} ({self.department})" if self.department else self.student_id


class BanRecord(models.Model):
    """封禁记录，关联用户和执行人"""
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="ban_records", verbose_name="被封禁用户"
    )
    moderator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="executed_bans",
        verbose_name="执行人",
    )
    reason = models.TextField(verbose_name="封禁原因")
    expires_at = models.DateTimeField(verbose_name="过期时间")
    is_active = models.BooleanField(default=True, verbose_name="是否生效")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        """封禁记录模型元数据"""
        db_table = "ban_records"
        verbose_name = "封禁记录"
        verbose_name_plural = verbose_name
