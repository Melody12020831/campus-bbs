from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.utils import timezone

from .models import PointRule, PointTransaction, UserLevel


def get_points_for(action):
    """
    Return the enabled point value for an action.
    """
    rule = PointRule.objects.filter(action=action, enabled=True).first()
    if rule is None:
        return 0
    return rule.points


def get_total_points(user):
    """
    Return the user's current total point balance.
    """
    return (
        PointTransaction.objects.filter(user=user).aggregate(total=Sum("amount"))["total"]
        or 0
    )


def award_daily_login(user):
    """
    Award daily login points at most once per local calendar day.
    """
    points = get_points_for(PointTransaction.REASON_DAILY)
    if not points:
        return None

    today = timezone.localdate()
    try:
        with transaction.atomic():
            transaction_row, created = PointTransaction.objects.get_or_create(
                user=user,
                reason=PointTransaction.REASON_DAILY,
                business_date=today,
                defaults={
                    "amount": points,
                    "metadata": {"date": today.isoformat()},
                },
            )
    except IntegrityError:
        return None

    if not created:
        return None
    return transaction_row


def build_level_progress(user):
    """
    Build current-level and next-level progress data for a user.
    """
    total_points = get_total_points(user)
    current_level = (
        UserLevel.objects.filter(min_points__lte=total_points)
        .order_by("-min_points")
        .first()
    )
    next_level = (
        UserLevel.objects.filter(min_points__gt=total_points)
        .order_by("min_points")
        .first()
    )
    points_to_next = None
    if next_level is not None:
        points_to_next = max(0, next_level.min_points - total_points)

    return {
        "total_points": total_points,
        "current_level": current_level,
        "next_level": next_level,
        "points_to_next": points_to_next,
    }
