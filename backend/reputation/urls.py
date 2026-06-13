from django.urls import path

from . import views

urlpatterns = [
    path("history/", views.PointHistoryView.as_view(), name="point-history"),
    path("leaderboard/", views.LeaderboardView.as_view(), name="leaderboard"),
    path("level/", views.UserLevelView.as_view(), name="user-level"),
]
