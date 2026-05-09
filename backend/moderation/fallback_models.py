"""
moderation fallback 模型。

当 P3（interactions）的 Report 模型尚未就绪时，使用此 fallback 模型
使 M5 的举报队列 API 可以正常开发和运行。

TODO(P3 完成 Report 模型后移除):
    1. 删除此文件
    2. 删除 moderation/migrations/ 中此模型对应的迁移
    3. 将 moderation/views.py 中的 import 改为:
       from interactions.models import Report
"""

from django.conf import settings
from django.db import models


class Report(models.Model):
    """
    举报记录（fallback 版本，字段与分工文档完全一致）。

    P3 需在 interactions/models.py 中定义同名同字段的 Report 模型。
    """

    class Status(models.TextChoices):
        PENDING = "pending", "待处理"
        RESOLVED = "resolved", "已处理"
        DISMISSED = "dismissed", "已驳回"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="举报人",
    )
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="被举报帖子",
    )
    comment = models.ForeignKey(
        "posts.Comment",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="被举报回帖",
    )
    reason = models.TextField(verbose_name="举报原因")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
        verbose_name="处理状态",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        db_table = "reports"
        ordering = ["-created_at"]
        verbose_name = "举报记录"
        verbose_name_plural = "举报记录"

    def __str__(self):
        if self.post:
            target = f"帖子 #{self.post_id}"
        elif self.comment:
            target = f"回帖 #{self.comment_id}"
        else:
            target = "未知"
        return f"举报 {target} - {self.get_status_display()}"
