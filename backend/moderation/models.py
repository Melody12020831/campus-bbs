"""
moderation 模型定义。

包含管理后台所需的审计日志 (AuditLog) 模型。
"""

from django.conf import settings
from django.db import models

# 导入 fallback Report 模型（当 P3 的 interactions.Report 未就绪时使用）
# TODO(P3 完成 Report 模型后): 删除此 import，改为 from interactions.models import Report
from .fallback_models import Report


class AuditLog(models.Model):
    """
    审计日志。

    记录管理员的关键操作，用于操作追溯和安全审计。

    字段说明：
        operator: 执行操作的管理员用户 (ForeignKey → User)
        action: 操作类型，如 "ban_user"、"delete_post"、"change_role" 等
        target_type: 操作对象类型，如 "user"、"post"、"comment"、"board"
        target_id: 操作对象的数据库 ID
        detail: 操作详情，以 JSON 文本存储
        created_at: 操作时间，自动填写
    """

    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="audit_logs",
        verbose_name="操作人",
    )
    action = models.CharField(max_length=50, db_index=True, verbose_name="操作类型")
    target_type = models.CharField(max_length=50, verbose_name="对象类型")
    target_id = models.PositiveIntegerField(verbose_name="对象 ID")
    detail = models.TextField(blank=True, verbose_name="操作详情")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="操作时间")

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at"]
        verbose_name = "审计日志"
        verbose_name_plural = "审计日志"

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {self.operator} - {self.action} ({self.target_type}#{self.target_id})"
