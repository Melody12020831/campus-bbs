from django.urls import path

from .views import BoardViewSet, CommentViewSet, ImageUploadView, PostViewSet


board_list = BoardViewSet.as_view({"get": "list", "post": "create"})
board_detail = BoardViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    },
)
post_list = PostViewSet.as_view({"get": "list", "post": "create"})
post_detail = PostViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    },
)
post_comments = CommentViewSet.as_view({"get": "list", "post": "create"})
comment_list = CommentViewSet.as_view({"get": "list", "post": "create"})
comment_detail = CommentViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    },
)

urlpatterns = [
    path("boards/", board_list, name="board-list"),
    path("boards/<slug:slug>/", board_detail, name="board-detail"),
    path("upload/", ImageUploadView.as_view(), name="image-upload"),
    path("comments/", comment_list, name="comment-list"),
    path("comments/<int:pk>/", comment_detail, name="comment-detail"),
    path("<int:post_pk>/comments/", post_comments, name="post-comments"),
    path("", post_list, name="post-list"),
    path("<int:pk>/", post_detail, name="post-detail"),
]
