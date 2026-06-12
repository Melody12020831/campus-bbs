from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.CustomTokenObtainPairView.as_view(), name="login"),
    path("refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", views.ProfileView.as_view(), name="profile"),
    path("users/<int:user_id>/", views.UserDetailView.as_view(), name="user-detail"),
    path("change-password/", views.ChangePasswordView.as_view(), name="change_password"),
    path("ban/<int:user_id>/", views.BanUserView.as_view(), name="ban_user"),
    path("ban-records/<int:pk>/", views.BanRecordDetailView.as_view(), name="ban-record-detail"),
    path("<int:user_id>/", views.UserDetailView.as_view(), name="user-detail"),
    path("<int:user_id>/posts/", views.UserPostsView.as_view(), name="user-posts"),
]
