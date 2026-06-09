"""
moderation 路由配置。

管理后台 API 路由，统一挂载在 /api/admin/ 下。
"""

from django.urls import path

from . import views

urlpatterns = [
    # 用户管理
    path("users/", views.AdminUserListView.as_view(), name="admin-user-list"),
    path("users/<int:user_id>/", views.AdminUserDetailView.as_view(), name="admin-user-detail"),
    path("users/<int:user_id>/role/", views.ChangeRoleView.as_view(), name="admin-user-role"),
    path(
        "users/<int:user_id>/ban-history/",
        views.UserBanHistoryView.as_view(),
        name="admin-user-ban-history",
    ),
    path("users/<int:user_id>/ban/", views.AdminBanUserView.as_view(), name="admin-user-ban"),
    path(
        "ban-records/<int:record_id>/unban/",
        views.AdminUnbanView.as_view(),
        name="admin-ban-record-unban",
    ),
    # 内容管理
    path("posts/", views.AdminPostListView.as_view(), name="admin-post-list"),
    path("posts/<int:post_id>/", views.AdminPostDeleteView.as_view(), name="admin-post-delete"),
    path("posts/<int:post_id>/pin/", views.AdminPostPinView.as_view(), name="admin-post-pin"),
    path(
        "posts/<int:post_id>/feature/",
        views.AdminPostFeatureView.as_view(),
        name="admin-post-feature",
    ),
    path("comments/", views.AdminCommentListView.as_view(), name="admin-comment-list"),
    path(
        "comments/<int:comment_id>/",
        views.AdminCommentDeleteView.as_view(),
        name="admin-comment-delete",
    ),
    # 板块管理
    path("boards/", views.AdminBoardListView.as_view(), name="admin-board-list"),
    path("boards/<slug:slug>/", views.AdminBoardDetailView.as_view(), name="admin-board-detail"),
    path(
        "boards/<slug:slug>/moderator/",
        views.AdminAssignModeratorView.as_view(),
        name="admin-board-moderator",
    ),
    # 审计日志
    path("audit-logs/", views.AdminAuditLogListView.as_view(), name="admin-audit-log-list"),
    # 数据统计
    path("stats/overview/", views.StatsOverviewView.as_view(), name="admin-stats-overview"),
    path("stats/daily/", views.DailyStatsView.as_view(), name="admin-stats-daily"),
    path("stats/active-users/", views.ActiveUsersView.as_view(), name="admin-stats-active-users"),
    # 举报队列
    path("reports/", views.AdminReportListView.as_view(), name="admin-report-list"),
    path(
        "reports/<int:report_id>/",
        views.AdminReportUpdateView.as_view(),
        name="admin-report-update",
    ),
]
