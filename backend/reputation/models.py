from django.conf import settings
from django.db import models


class PointRule(models.Model):
    """可由管理员在后台调整的积分规则"""

    action = models.CharField(max_length=64, unique=True)
    points = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    enabled = models.BooleanField(default=True)

    class Meta:
        """积分规则模型元数据"""
        db_table = "reputation_point_rules"
        verbose_name = "积分规则"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回积分规则的字符串表示"""
        return f"{self.action}: {self.points}"


class PointTransaction(models.Model):
    """积分流水记录"""

    REASON_POST = "post"
    REASON_COMMENT = "comment"
    REASON_LIKE = "liked"
    REASON_FEATURED = "featured"
    REASON_DAILY = "daily_login"
    REASON_FAVORITE = "favorite"

    REASON_CHOICES = [
        (REASON_POST, "发帖"),
        (REASON_COMMENT, "回帖"),
        (REASON_LIKE, "被点赞"),
        (REASON_FEATURED, "被加精"),
        (REASON_DAILY, "每日登录"),
        (REASON_FAVORITE, "帖子被收藏"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="point_transactions",
        verbose_name="用户",
    )
    amount = models.IntegerField(verbose_name="变更数")
    reason = models.CharField(max_length=32, choices=REASON_CHOICES, verbose_name="原因")
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="point_transactions",
        verbose_name="关联帖子",
    )
    comment = models.ForeignKey(
        "posts.Comment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="point_transactions",
        verbose_name="关联评论",
    )
    metadata = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        """积分流水模型元数据"""
        db_table = "reputation_point_transactions"
        ordering = ["-created_at"]
        verbose_name = "积分流水"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回积分流水的摘要"""
        return f"{self.user_id}: {self.amount} ({self.reason}) @ {self.created_at}"


class UserLevel(models.Model):
    """用户等级定义"""
    name = models.CharField(max_length=64, unique=True)
    min_points = models.IntegerField(default=0)
    title = models.CharField(max_length=128, blank=True)
    privileges = models.TextField(blank=True)

    class Meta:
        """用户等级模型元数据"""
        db_table = "reputation_user_levels"
        ordering = ["-min_points"]
        verbose_name = "用户等级"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回用户等级名称和积分门槛"""
        return f"{self.name} ({self.min_points})"
