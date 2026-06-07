"""
moderation mixin 单元测试。

验证 log_audit 函数在各种参数下的行为。
"""

import json
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory

from moderation.mixins import log_audit
from moderation.models import AuditLog

User = get_user_model()


def _make_request(user=None):
    factory = APIRequestFactory()
    request = factory.post("/")
    request.user = user
    return request


@pytest.mark.django_db
class TestLogAudit:
    """测试 log_audit 函数"""

    def test_create_audit_log_with_authenticated_user(self, create_user):
        admin = create_user(student_id="ADM_LOG1", username="log_admin", is_staff=True)
        request = _make_request(admin)
        log = log_audit(request, action="ban_user", target_type="user", target_id=1)
        assert log.operator == admin
        assert log.action == "ban_user"
        assert log.target_type == "user"
        assert log.target_id == 1
        assert log.detail == ""

    def test_create_audit_log_with_anonymous_user(self):
        from django.contrib.auth.models import AnonymousUser
        request = _make_request(AnonymousUser())
        log = log_audit(request, action="system_cleanup", target_type="post", target_id=5)
        assert log.operator is None
        assert log.action == "system_cleanup"
        assert log.target_type == "post"
        assert log.target_id == 5

    def test_detail_dict_auto_json(self, create_user):
        admin = create_user(student_id="ADM_LOG2", username="log_admin2", is_staff=True)
        request = _make_request(admin)
        detail = {"reason": "违规发言", "severity": "high"}
        log = log_audit(request, action="ban_user", target_type="user", target_id=3, detail=detail)
        parsed = json.loads(log.detail)
        assert parsed["reason"] == "违规发言"
        assert parsed["severity"] == "high"

    def test_detail_str_preserved(self, create_user):
        admin = create_user(student_id="ADM_LOG3", username="log_admin3", is_staff=True)
        request = _make_request(admin)
        log = log_audit(request, action="test", target_type="board", target_id=10, detail="直接文本")
        assert log.detail == "直接文本"

    def test_detail_none_becomes_empty(self, create_user):
        admin = create_user(student_id="ADM_LOG4", username="log_admin4", is_staff=True)
        request = _make_request(admin)
        log = log_audit(request, action="test", target_type="board", target_id=11, detail=None)
        assert log.detail == ""
