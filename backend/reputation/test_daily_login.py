from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APIClient

from reputation.models import PointRule, PointTransaction
from reputation.services import award_daily_login

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="daily_login_user",
        student_id="dailylogin001",
        password="testpass123",
    )


def login(api_client, user):
    return api_client.post(
        "/api/auth/login/",
        {
            "username": user.student_id,
            "password": "testpass123",
        },
    )


@pytest.mark.django_db
def test_successful_login_awards_daily_login_points_once_per_day(api_client, user):
    PointRule.objects.create(action="daily_login", points=1, enabled=True)

    first_response = login(api_client, user)
    second_response = login(api_client, user)

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    rows = PointTransaction.objects.filter(
        user=user,
        reason=PointTransaction.REASON_DAILY,
    )
    assert rows.count() == 1
    row = rows.get()
    assert row.amount == 1
    assert row.business_date == timezone.localdate()


@pytest.mark.django_db
def test_successful_login_awards_again_on_next_day(api_client, user):
    PointRule.objects.create(action="daily_login", points=1, enabled=True)
    login(api_client, user)
    PointTransaction.objects.filter(
        user=user,
        reason=PointTransaction.REASON_DAILY,
    ).update(
        business_date=timezone.localdate() - timedelta(days=1),
        created_at=timezone.now() - timedelta(days=1),
    )

    response = login(api_client, user)

    assert response.status_code == 200
    assert PointTransaction.objects.filter(
        user=user,
        reason=PointTransaction.REASON_DAILY,
    ).count() == 2


@pytest.mark.django_db
def test_daily_login_duplicate_award_date_returns_existing_award(user):
    PointRule.objects.create(action="daily_login", points=1, enabled=True)
    today = timezone.localdate()
    PointTransaction.objects.create(
        user=user,
        amount=1,
        reason=PointTransaction.REASON_DAILY,
        business_date=today,
        metadata={"date": today.isoformat()},
    )

    assert award_daily_login(user) is None
    assert PointTransaction.objects.filter(
        user=user,
        reason=PointTransaction.REASON_DAILY,
        business_date=today,
    ).count() == 1


@pytest.mark.django_db
def test_daily_login_unique_constraint_blocks_duplicate_award_date(user):
    today = timezone.localdate()
    PointTransaction.objects.create(
        user=user,
        amount=1,
        reason=PointTransaction.REASON_DAILY,
        business_date=today,
    )

    with pytest.raises(IntegrityError), transaction.atomic():
        PointTransaction.objects.create(
            user=user,
            amount=1,
            reason=PointTransaction.REASON_DAILY,
            business_date=today,
        )


@pytest.mark.django_db
def test_disabled_daily_login_rule_does_not_award_points(api_client, user):
    PointRule.objects.create(action="daily_login", points=1, enabled=False)

    response = login(api_client, user)

    assert response.status_code == 200
    assert PointTransaction.objects.filter(
        user=user,
        reason=PointTransaction.REASON_DAILY,
    ).count() == 0
