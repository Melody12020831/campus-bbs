from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response

from .models import PointTransaction, UserLevel
from .serializers import LeaderboardSerializer, PointTransactionSerializer, UserLevelSerializer

User = get_user_model()


class PointHistoryView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PointTransactionSerializer

    def get_queryset(self):
        return PointTransaction.objects.filter(user=self.request.user).select_related(
            "post", "comment"
        )


class LeaderboardView(generics.ListAPIView):
    permission_classes = []

    def list(self, request, *args, **kwargs):
        period = request.query_params.get("period", "all")
        limit = int(request.query_params.get("limit", 50))
        qs = PointTransaction.objects.all()
        now = timezone.now()
        if period == "week":
            qs = qs.filter(created_at__gte=now - timedelta(days=7))
        elif period == "month":
            qs = qs.filter(created_at__gte=now - timedelta(days=30))

        agg = qs.values("user").annotate(points=Sum("amount")).order_by("-points")[:limit]

        users = User.objects.in_bulk([a["user"] for a in agg])
        data = []
        for row in agg:
            u = users.get(row["user"])
            data.append(
                {
                    "user_id": row["user"],
                    "username": getattr(u, "username", ""),
                    "points": row["points"],
                }
            )

        serializer = LeaderboardSerializer(data, many=True)
        return Response(serializer.data)


class UserLevelView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserLevelSerializer

    def get_object(self):
        # compute current user's total points and return highest level <= points
        total = (
            PointTransaction.objects.filter(user=self.request.user).aggregate(total=Sum("amount"))[
                "total"
            ]
            or 0
        )
        level = UserLevel.objects.filter(min_points__lte=total).order_by("-min_points").first()
        return level
