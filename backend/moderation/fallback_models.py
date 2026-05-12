"""
moderation fallback 模型。

当前 P3（interactions）的 Report 模型已实现，此文件为精确副本，
用于在本地开发时确保 M5 的举报队列 API 可正常测试。

TODO(P3 分支合入 dev 后移除):
    1. 删除此文件
    2. 从 moderation/models.py 移除 import
    3. 从 moderation/migrations/ 删除 0002_report.py
    4. 在 moderation/views.py 中改为:
       from interactions.models import Report
    5. 在 moderation/serializers.py 中改为:
       from interactions.models import Report
"""

from django.conf import settings
from django.db import models


class Report(models.Model):
    """举报"""

    STATUS_PENDING = "pending"
    STATUS_RESOLVED = "resolved"
    STATUS_DISMISSED = "dismissed"

    STATUS_CHOICES = [
        (STATUS_PENDING, "待处理"),
        (STATUS_RESOLVED, "已处理"),
        (STATUS_DISMISSED, "已驳回"),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="举报人",
    )
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        related_name="reports",
        null=True,
        blank=True,
        verbose_name="被举报帖子",
    )
    comment = models.ForeignKey(
        "posts.Comment",
        on_delete=models.CASCADE,
        related_name="reports",
        null=True,
        blank=True,
        verbose_name="被举报评论",
    )
    reason = models.TextField(verbose_name="举报原因")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="状态",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="举报时间")

    class Meta:
        db_table = "reports"
        ordering = ["-created_at"]
        verbose_name = "举报"
        verbose_name_plural = verbose_name

    def __str__(self):
        target = f"post:{self.post_id}" if self.post_id else f"comment:{self.comment_id}"
        return f"{self.reporter_id} -> {target}"
