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
    """积分历史记录 API"""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PointTransactionSerializer

    def get_queryset(self):
        """获取当前用户的积分流水"""
        return PointTransaction.objects.filter(user=self.request.user).select_related(
            "post", "comment"
        )


class LeaderboardView(generics.ListAPIView):
    """积分排行榜 API"""

    permission_classes = []

    def list(self, request, *args, **kwargs):
        """返回指定周期的积分排行榜"""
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
    """用户等级查询 API"""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserLevelSerializer

    def get_object(self):
        """根据当前用户积分计算对应的等级"""
        total = (
            PointTransaction.objects.filter(user=self.request.user).aggregate(total=Sum("amount"))[
                "total"
            ]
            or 0
        )
        level = UserLevel.objects.filter(min_points__lte=total).order_by("-min_points").first()
        return level
