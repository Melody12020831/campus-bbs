from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("favorites", views.FavoriteViewSet, basename="favorite")
router.register("notifications", views.NotificationViewSet, basename="notification")

urlpatterns = [
    path("like/", views.LikeToggleView.as_view(), name="like-toggle"),
    path("follow/", views.FollowToggleView.as_view(), name="follow-toggle"),
    path("following/", views.FollowingListView.as_view(), name="following-list"),
    path("followers/", views.FollowerListView.as_view(), name="follower-list"),
    path("report/", views.ReportCreateView.as_view(), name="report-create"),
    path(
        "notifications/<int:pk>/read/",
        views.MarkNotificationReadView.as_view(),
        name="notification-read",
    ),
    path(
        "notifications/read-all/",
        views.MarkAllNotificationsReadView.as_view(),
        name="notification-read-all",
    ),
] + router.urls
