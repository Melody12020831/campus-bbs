"""
moderation 内容管理 API 测试。

验证帖子列表、删除、置顶、加精、回帖列表、删除回帖等接口。
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

from interactions.models import Notification
from posts.models import Board, Comment, Post

User = get_user_model()


@pytest.fixture
def admin_user(db, create_user):
    """创建一个管理员用户。"""
    return create_user(
        student_id="ADMIN_CT",
        username="content_admin",
        role="admin",
        is_staff=True,
    )


@pytest.fixture
def board(db):
    """创建一个测试板块。"""
    return Board.objects.create(
        name="测试板块",
        slug="test-board",
        description="内容管理测试板块",
    )


@pytest.fixture
def post_author(db, create_user):
    """创建一个帖子作者。"""
    return create_user(student_id="POST_AUTH", username="post_author")


@pytest.fixture
def sample_post(db, board, post_author):
    """创建一个测试帖子。"""
    return Post.objects.create(
        title="测试帖子标题",
        body="测试帖子正文内容",
        author=post_author,
        board=board,
    )


@pytest.fixture
def sample_comment(db, sample_post, post_author):
    """创建一个测试回帖。"""
    return Comment.objects.create(
        post=sample_post,
        author=post_author,
        body="测试回帖内容",
    )


@pytest.mark.django_db
class TestAdminPostList:
    """测试管理员查看帖子列表"""

    def test_admin_can_list_posts(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以获取所有帖子列表。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["code"] == 0
        assert len(response.data["data"]) >= 1

    def test_unauthenticated_cannot_list(self, api_client):
        """
        验证：未登录用户无法查看帖子列表。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/posts/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_list(self, api_client, create_user):
        """
        验证：普通用户无法访问管理帖子列表。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        user = create_user(student_id="NORM_CT", username="normal_ct", role="user")
        api_client.force_authenticate(user=user)
        response = api_client.get("/api/admin/posts/")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_sees_drafts(self, api_client, admin_user, board, post_author):
        """
        验证：管理员可以看到草稿帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            post_author: 帖子作者夹具
        """
        Post.objects.create(
            title="草稿帖子",
            body="草稿内容",
            author=post_author,
            board=board,
            is_draft=True,
        )
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/posts/")
        titles = [p["title"] for p in response.data["data"]]
        assert "草稿帖子" in titles

    def test_search_by_title(self, api_client, admin_user, board, post_author):
        """
        验证：支持按标题搜索帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            post_author: 帖子作者夹具
        """
        Post.objects.create(
            title="Python 入门教程",
            body="...",
            author=post_author,
            board=board,
        )
        Post.objects.create(
            title="Java 入门教程",
            body="...",
            author=post_author,
            board=board,
        )
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/posts/?search=Python")
        titles = [p["title"] for p in response.data["data"]]
        assert "Python 入门教程" in titles
        assert "Java 入门教程" not in titles


@pytest.mark.django_db
class TestAdminPostDelete:
    """测试管理员删除帖子"""

    def test_admin_can_delete_post(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以强制删除帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        post_id = sample_post.id
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete(f"/api/admin/posts/{post_id}/")
        assert response.status_code == status.HTTP_200_OK
        assert Post.objects.filter(pk=post_id).exists() is False
        assert Notification.objects.filter(
            recipient=sample_post.author,
            sender=admin_user,
            type=Notification.TYPE_SYSTEM,
        ).exists()

    def test_delete_nonexistent_post(self, api_client, admin_user):
        """
        验证：删除不存在的帖子返回 404。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete("/api/admin/posts/99999/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_delete_post(self, api_client, sample_post):
        """
        验证：未登录用户无法删除帖子。

        参数:
            api_client: API 测试客户端
            sample_post: 测试帖子夹具
        """
        response = api_client.delete(f"/api/admin/posts/{sample_post.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_delete_post(self, api_client, create_user, sample_post):
        """
        验证：普通用户无法删除帖子。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_post: 测试帖子夹具
        """
        normal = create_user(student_id="NORM_CT2", username="normal_ct2", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.delete(f"/api/admin/posts/{sample_post.id}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminPostPin:
    """测试帖子置顶"""

    def test_admin_can_pin_post(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以置顶帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/pin/",
            {"is_pinned": True},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_post.refresh_from_db()
        assert sample_post.is_pinned is True

    def test_admin_can_unpin_post(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以取消置顶帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        sample_post.is_pinned = True
        sample_post.save()
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/pin/",
            {"is_pinned": False},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_post.refresh_from_db()
        assert sample_post.is_pinned is False

    def test_pin_invalid_params(self, api_client, admin_user, sample_post):
        """
        验证：置顶接口参数错误返回 400。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/pin/",
            {"is_pinned": "not_a_bool"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_cannot_pin(self, api_client, sample_post):
        """
        验证：未登录用户无法置顶帖子。

        参数:
            api_client: API 测试客户端
            sample_post: 测试帖子夹具
        """
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/pin/",
            {"is_pinned": True},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_pin(self, api_client, create_user, sample_post):
        """
        验证：普通用户无法置顶帖子。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_post: 测试帖子夹具
        """
        normal = create_user(student_id="NORM_CT3", username="normal_ct3", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/pin/",
            {"is_pinned": True},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminPostFeature:
    """测试帖子加精"""

    def test_admin_can_feature_post(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以加精帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/feature/",
            {"is_featured": True},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_post.refresh_from_db()
        assert sample_post.is_featured is True

    def test_admin_can_unfeature_post(self, api_client, admin_user, sample_post):
        """
        验证：管理员可以取消加精帖子。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        sample_post.is_featured = True
        sample_post.save()
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/feature/",
            {"is_featured": False},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        sample_post.refresh_from_db()
        assert sample_post.is_featured is False

    def test_unauthenticated_cannot_feature(self, api_client, sample_post):
        """
        验证：未登录用户无法加精帖子。

        参数:
            api_client: API 测试客户端
            sample_post: 测试帖子夹具
        """
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/feature/",
            {"is_featured": True},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_feature(self, api_client, create_user, sample_post):
        """
        验证：普通用户无法加精帖子。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_post: 测试帖子夹具
        """
        normal = create_user(student_id="NORM_CT4", username="normal_ct4", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/feature/",
            {"is_featured": True},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_feature_invalid_params(self, api_client, admin_user, sample_post):
        """
        验证：加精接口参数错误返回 400。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_post: 测试帖子夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.patch(
            f"/api/admin/posts/{sample_post.id}/feature/",
            {"is_featured": "not_a_bool"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestAdminCommentList:
    """测试管理员查看回帖列表"""

    def test_admin_can_list_comments(self, api_client, admin_user, sample_comment):
        """
        验证：管理员可以获取所有回帖列表。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_comment: 测试回帖夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/comments/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["data"]) >= 1

    def test_filter_by_post(
        self, api_client, admin_user, board, post_author, sample_post, sample_comment
    ):
        """
        验证：支持按帖子 ID 筛选回帖。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            board: 板块夹具
            post_author: 帖子作者夹具
            sample_post: 测试帖子夹具
            sample_comment: 测试回帖夹具（确保 sample_post 有回帖）
        """
        other_post = Post.objects.create(
            title="另一个帖子",
            body="...",
            author=post_author,
            board=board,
        )
        Comment.objects.create(post=other_post, author=post_author, body="另一个回帖")
        api_client.force_authenticate(user=admin_user)
        response = api_client.get(f"/api/admin/comments/?post={sample_post.id}")
        bodies = [c["body"] for c in response.data["data"]]
        assert "测试回帖内容" in bodies
        assert "另一个回帖" not in bodies

    def test_unauthenticated_cannot_list_comments(self, api_client):
        """
        验证：未登录用户无法查看回帖列表。

        参数:
            api_client: API 测试客户端
        """
        response = api_client.get("/api/admin/comments/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_list_comments(self, api_client, create_user):
        """
        验证：普通用户无法查看回帖列表。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
        """
        normal = create_user(student_id="NORM_CT5", username="normal_ct5", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.get("/api/admin/comments/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminCommentDelete:
    """测试管理员删除回帖"""

    def test_admin_can_delete_comment(self, api_client, admin_user, sample_comment):
        """
        验证：管理员可以强制删除回帖。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
            sample_comment: 测试回帖夹具
        """
        comment_id = sample_comment.id
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete(f"/api/admin/comments/{comment_id}/")
        assert response.status_code == status.HTTP_200_OK
        assert Comment.objects.filter(pk=comment_id).exists() is False

    def test_delete_nonexistent_comment(self, api_client, admin_user):
        """
        验证：删除不存在的回帖返回 404。

        参数:
            api_client: API 测试客户端
            admin_user: 管理员夹具
        """
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete("/api/admin/comments/99999/")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_cannot_delete_comment(self, api_client, sample_comment):
        """
        验证：未登录用户无法删除回帖。

        参数:
            api_client: API 测试客户端
            sample_comment: 测试回帖夹具
        """
        response = api_client.delete(f"/api/admin/comments/{sample_comment.id}/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_normal_user_cannot_delete_comment(self, api_client, create_user, sample_comment):
        """
        验证：普通用户无法删除回帖。

        参数:
            api_client: API 测试客户端
            create_user: 创建用户夹具
            sample_comment: 测试回帖夹具
        """
        normal = create_user(student_id="NORM_CT6", username="normal_ct6", role="user")
        api_client.force_authenticate(user=normal)
        response = api_client.delete(f"/api/admin/comments/{sample_comment.id}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestAdminPostListFilter:
    """测试帖子列表筛选"""

    @pytest.fixture
    def admin_user(self, db, create_user):
        return create_user(
            student_id="ADM_FLT",
            username="filter_admin",
            role="admin",
            is_staff=True,
        )

    @pytest.fixture
    def boards(self, db):
        from posts.models import Board

        tech = Board.objects.create(name="技术讨论", slug="tech", description="技术板块")
        chat = Board.objects.create(name="闲聊区", slug="chat", description="闲聊板块")
        return tech, chat

    def test_filter_by_board(self, api_client, admin_user, create_user, boards):
        from posts.models import Post

        tech_board, chat_board = boards
        author = create_user(student_id="FLT_AUTH", username="filter_author")
        Post.objects.create(title="技术帖", body="...", author=author, board=tech_board)
        Post.objects.create(title="闲聊帖", body="...", author=author, board=chat_board)
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/posts/?board=tech")
        titles = [p["title"] for p in response.data["data"]]
        assert "技术帖" in titles
        assert "闲聊帖" not in titles


@pytest.mark.django_db
class TestAdminCommentListFilter:
    """测试评论列表筛选"""

    @pytest.fixture
    def admin_user(self, db, create_user):
        return create_user(
            student_id="ADM_CMT_FLT",
            username="cmt_filter_admin",
            role="admin",
            is_staff=True,
        )

    def test_filter_by_author(self, api_client, admin_user, board, create_user):
        from posts.models import Comment, Post

        author1 = create_user(student_id="CMT_A1", username="cmt_author1")
        author2 = create_user(student_id="CMT_A2", username="cmt_author2")
        post = Post.objects.create(title="测试帖", body="...", author=author1, board=board)
        Comment.objects.create(post=post, author=author1, body="author1的评论")
        Comment.objects.create(post=post, author=author2, body="author2的评论")
        api_client.force_authenticate(user=admin_user)
        response = api_client.get("/api/admin/comments/?author=cmt_author1")
        bodies = [c["body"] for c in response.data["data"]]
        assert "author1的评论" in bodies
        assert "author2的评论" not in bodies


@pytest.mark.django_db
class TestModeratorContentManagement:
    """测试版主的内容管理权限"""

    @pytest.fixture
    def moderator(self, db, create_user):
        return create_user(
            student_id="MOD_CT",
            username="mod_content",
            role="moderator",
        )

    @pytest.fixture
    def board(self, db, moderator):
        from posts.models import Board

        return Board.objects.create(
            name="版主管辖板块",
            slug="mod-board",
            description="版主测试板块",
            moderator=moderator,
        )

    def test_moderator_can_list_posts(self, api_client, moderator, board, create_user):
        from posts.models import Post

        author = create_user(student_id="MOD_CT_A", username="mod_ct_author")
        Post.objects.create(title="版主可见帖", body="...", author=author, board=board)
        api_client.force_authenticate(user=moderator)
        response = api_client.get("/api/admin/posts/")
        assert response.status_code == 200
        assert len(response.data["data"]) >= 1

    def test_moderator_can_pin_post(self, api_client, moderator, board, create_user):
        from posts.models import Post

        author = create_user(student_id="MOD_CT_B", username="mod_ct_author2")
        post = Post.objects.create(title="置顶测试", body="...", author=author, board=board)
        api_client.force_authenticate(user=moderator)
        response = api_client.patch(
            f"/api/admin/posts/{post.id}/pin/",
            {"is_pinned": True},
            format="json",
        )
        assert response.status_code == 200
        post.refresh_from_db()
        assert post.is_pinned is True

    def test_moderator_can_delete_comment(self, api_client, moderator, board, create_user):
        from posts.models import Comment, Post

        author = create_user(student_id="MOD_CT_C", username="mod_ct_author3")
        post = Post.objects.create(title="评论删除测试", body="...", author=author, board=board)
        comment = Comment.objects.create(post=post, author=author, body="待删评论")
        api_client.force_authenticate(user=moderator)
        response = api_client.delete(f"/api/admin/comments/{comment.id}/")
        assert response.status_code == 200
        assert not Comment.objects.filter(pk=comment.id).exists()
