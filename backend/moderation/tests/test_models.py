"""
moderation 模型测试。

验证 AuditLog（审计日志）的模型字段、约束、字符串表示等基础功能。
"""

import datetime

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from moderation.models import AuditLog

User = get_user_model()


@pytest.mark.django_db
class TestAuditLogModel:
    """测试 AuditLog（审计日志）模型"""

    def test_create_audit_log(self, create_user):
        """
        验证：创建审计日志，所有字段正确保存。

        参数:
            create_user: 测试夹具，创建用户
        """
        operator = create_user(student_id="ADM001", username="admin")
        log = AuditLog.objects.create(
            operator=operator,
            action="ban_user",
            target_type="user",
            target_id=123,
            detail='{"reason": "违规发言"}',
        )
        assert log.operator == operator
        assert log.action == "ban_user"
        assert log.target_type == "user"
        assert log.target_id == 123
        assert log.detail == '{"reason": "违规发言"}'
        assert log.created_at is not None

    def test_audit_log_operator_nullable(self, create_user):
        """
        验证：operator 字段可为空（系统自动操作时使用）。

        参数:
            create_user: 测试夹具，创建用户
        """
        log = AuditLog.objects.create(
            operator=None,
            action="system_cleanup",
            target_type="post",
            target_id=1,
        )
        assert log.operator is None

    def test_audit_log_str(self, create_user):
        """
        验证：__str__ 包含操作时间、操作人、操作类型和对象信息。

        参数:
            create_user: 测试夹具，创建用户
        """
        operator = create_user(student_id="ADM002", username="admin2")
        log = AuditLog.objects.create(
            operator=operator,
            action="delete_post",
            target_type="post",
            target_id=456,
        )
        result = str(log)
        assert "ADM002" in result
        assert "delete_post" in result
        assert "post#456" in result

    def test_audit_log_ordering(self, create_user):
        """
        验证：审计日志默认按创建时间倒序排列。

        参数:
            create_user: 测试夹具，创建用户
        """
        operator = create_user(student_id="ADM003", username="admin3")
        l1 = AuditLog.objects.create(
            operator=operator, action="action1", target_type="user", target_id=1
        )
        l1.created_at = timezone.make_aware(
            datetime.datetime(2024, 1, 1), timezone.get_current_timezone()
        )
        l1.save()
        l2 = AuditLog.objects.create(
            operator=operator, action="action2", target_type="user", target_id=2
        )
        logs = list(AuditLog.objects.all())
        assert logs[0] == l2
        assert logs[1] == l1

    def test_audit_log_detail_blank(self, create_user):
        """
        验证：detail 字段允许为空字符串。

        参数:
            create_user: 测试夹具，创建用户
        """
        operator = create_user(student_id="ADM004", username="admin4")
        log = AuditLog.objects.create(
            operator=operator,
            action="test",
            target_type="user",
            target_id=1,
            detail="",
        )
        assert log.detail == ""
