from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.views import APIView

from campus_bbs.utils import format_response

from .models import PointTransaction
from .serializers import (
    LeaderboardSerializer,
    PointTransactionSerializer,
    UserLevelSerializer,
)
from .services import build_level_progress

User = get_user_model()


class PointHistoryView(generics.ListAPIView):
    """
    Return the current user's point transaction history.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PointTransactionSerializer

    def get_queryset(self):
        return PointTransaction.objects.filter(user=self.request.user).select_related(
            "post",
            "comment",
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return format_response(
                data={
                    "count": self.paginator.page.paginator.count,
                    "next": self.paginator.get_next_link(),
                    "previous": self.paginator.get_previous_link(),
                    "results": serializer.data,
                },
            )

        serializer = self.get_serializer(queryset, many=True)
        return format_response(data=serializer.data)


class LeaderboardView(APIView):
    """
    Return a point leaderboard for week, month, or all time.
    """

    permission_classes = [permissions.AllowAny]
    max_limit = 100

    def get(self, request):
        limit = self._parse_limit(request)
        if limit is None:
            return format_response(
                code=1001,
                message="limit 必须是正整数",
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = self._filter_by_period(
            PointTransaction.objects.all(),
            request.query_params.get("period", "all"),
        )
        rows = (
            queryset.values("user")
            .annotate(points=Sum("amount"))
            .order_by("-points")[:limit]
        )
        users = User.objects.in_bulk([row["user"] for row in rows])
        data = []
        for row in rows:
            user = users.get(row["user"])
            data.append(
                {
                    "user_id": row["user"],
                    "username": getattr(user, "username", ""),
                    "points": row["points"] or 0,
                },
            )

        serializer = LeaderboardSerializer(data, many=True)
        return format_response(data=serializer.data)

    def _parse_limit(self, request):
        raw_limit = request.query_params.get("limit", 50)
        try:
            limit = int(raw_limit)
        except (TypeError, ValueError):
            return None
        if limit < 1:
            return None
        return min(limit, self.max_limit)

    def _filter_by_period(self, queryset, period):
        now = timezone.now()
        if period == "week":
            return queryset.filter(created_at__gte=now - timedelta(days=7))
        if period == "month":
            return queryset.filter(created_at__gte=now - timedelta(days=30))
        return queryset


class UserLevelView(APIView):
    """
    Return current level and distance to the next level for the current user.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        progress = build_level_progress(request.user)
        current_level = progress["current_level"]
        next_level = progress["next_level"]

        current_data = (
            UserLevelSerializer(current_level).data if current_level is not None else None
        )
        next_data = UserLevelSerializer(next_level).data if next_level is not None else None
        data = {
            "total_points": progress["total_points"],
            "current_level": current_data,
            "next_level": next_data,
            "points_to_next": progress["points_to_next"],
        }

        if current_data is not None:
            data.update(current_data)

        return format_response(data=data)
