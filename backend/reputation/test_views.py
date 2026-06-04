from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from reputation.models import PointTransaction, UserLevel

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    counter = {"value": 0}

    def factory(**kwargs):
        counter["value"] += 1
        value = counter["value"]
        defaults = {
            "username": f"m6_view_user_{value}",
            "student_id": f"m6view{value:04d}",
            "password": "testpass123",
        }
        defaults.update(kwargs)
        password = defaults.pop("password")
        return User.objects.create_user(password=password, **defaults)

    return factory


def authenticate(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


def response_data(response):
    payload = response.json()
    return payload["data"] if "data" in payload else payload


def create_transaction(user, amount, reason="post", days_ago=0):
    row = PointTransaction.objects.create(user=user, amount=amount, reason=reason)
    if days_ago:
        PointTransaction.objects.filter(pk=row.pk).update(
            created_at=timezone.now() - timedelta(days=days_ago),
        )
        row.refresh_from_db()
    return row


@pytest.mark.django_db
def test_history_requires_auth(api_client):
    response = api_client.get("/api/reputation/history/")

    assert response.status_code == 401


@pytest.mark.django_db
def test_history_only_returns_current_user_transactions(api_client, create_user):
    user = create_user()
    other_user = create_user()
    create_transaction(user, 5, reason="post")
    create_transaction(other_user, 99, reason="comment")
    authenticate(api_client, user)

    response = api_client.get("/api/reputation/history/")
    payload = response_data(response)

    assert payload["count"] == 1
    assert payload["results"][0]["amount"] == 5


@pytest.mark.django_db
def test_history_orders_newest_first(api_client, create_user):
    user = create_user()
    create_transaction(user, 1, reason="post", days_ago=1)
    create_transaction(user, 2, reason="comment")
    authenticate(api_client, user)

    response = api_client.get("/api/reputation/history/")
    results = response_data(response)["results"]

    assert [item["amount"] for item in results] == [2, 1]


@pytest.mark.django_db
def test_leaderboard_all_time_orders_by_points(api_client, create_user):
    user_a = create_user(username="leader_a")
    user_b = create_user(username="leader_b")
    create_transaction(user_a, 5)
    create_transaction(user_b, 12)

    response = api_client.get("/api/reputation/leaderboard/?period=all")
    data = response_data(response)

    assert [item["username"] for item in data] == ["leader_b", "leader_a"]
    assert [item["points"] for item in data] == [12, 5]


@pytest.mark.django_db
def test_leaderboard_week_and_month_filter_by_created_at(api_client, create_user):
    weekly_user = create_user(username="weekly")
    monthly_user = create_user(username="monthly")
    old_user = create_user(username="old")
    create_transaction(weekly_user, 7, days_ago=1)
    create_transaction(monthly_user, 30, days_ago=20)
    create_transaction(old_user, 99, days_ago=40)

    week_data = response_data(api_client.get("/api/reputation/leaderboard/?period=week"))
    month_data = response_data(api_client.get("/api/reputation/leaderboard/?period=month"))

    assert {item["username"] for item in week_data} == {"weekly"}
    assert {item["username"] for item in month_data} == {"weekly", "monthly"}


@pytest.mark.django_db
def test_leaderboard_limit_and_invalid_limit(api_client, create_user):
    for index in range(3):
        user = create_user(username=f"limit_user_{index}")
        create_transaction(user, index + 1)

    limited_response = api_client.get("/api/reputation/leaderboard/?limit=2")
    invalid_response = api_client.get("/api/reputation/leaderboard/?limit=abc")

    assert len(response_data(limited_response)) == 2
    assert invalid_response.status_code == 400


@pytest.mark.django_db
def test_level_requires_auth(api_client):
    response = api_client.get("/api/reputation/level/")

    assert response.status_code == 401


@pytest.mark.django_db
def test_level_returns_current_level_and_points_to_next(api_client, create_user):
    user = create_user()
    UserLevel.objects.create(name="新手", min_points=0, title="Lv1")
    UserLevel.objects.create(name="熟练", min_points=50, title="Lv2")
    UserLevel.objects.create(name="专家", min_points=100, title="Lv3")
    create_transaction(user, 60)
    authenticate(api_client, user)

    response = api_client.get("/api/reputation/level/")
    data = response_data(response)

    assert data["name"] == "熟练"
    assert data["current_level"]["name"] == "熟练"
    assert data["next_level"]["name"] == "专家"
    assert data["points_to_next"] == 40
    assert data["total_points"] == 60


@pytest.mark.django_db
def test_level_handles_user_with_no_points_or_no_levels(api_client, create_user):
    user = create_user()
    authenticate(api_client, user)

    no_level_data = response_data(api_client.get("/api/reputation/level/"))
    UserLevel.objects.create(name="新手", min_points=0)
    base_level_data = response_data(api_client.get("/api/reputation/level/"))

    assert no_level_data["current_level"] is None
    assert no_level_data["points_to_next"] is None
    assert base_level_data["name"] == "新手"
    assert base_level_data["points_to_next"] is None
