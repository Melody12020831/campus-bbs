from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models


class Like(models.Model):
    """点赞（支持帖子和评论）"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="likes",
        verbose_name="用户",
    )
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        verbose_name="内容类型",
    )
    object_id = models.PositiveIntegerField(verbose_name="对象ID")
    content_object = GenericForeignKey("content_type", "object_id")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="点赞时间")

    class Meta:
        """点赞模型元数据"""
        db_table = "likes"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "content_type", "object_id"],
                name="unique_like_per_object",
            ),
        ]
        indexes = [
            models.Index(fields=["content_type", "object_id"], name="likes_ct_obj_idx"),
        ]
        verbose_name = "点赞"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回点赞记录的字符串表示"""
        return f"{self.user_id} -> {self.content_type_id}:{self.object_id}"


class Favorite(models.Model):
    """收藏帖子"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
        verbose_name="用户",
    )
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        related_name="favorited_by",
        verbose_name="帖子",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    class Meta:
        """收藏模型元数据"""
        db_table = "favorites"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "post"],
                name="unique_favorite_per_post",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="favorites_user_created_idx"),
            models.Index(fields=["post", "-created_at"], name="favorites_post_created_idx"),
        ]
        verbose_name = "收藏"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回收藏记录的字符串表示"""
        return f"{self.user_id} -> post:{self.post_id}"


class Follow(models.Model):
    """用户关注"""

    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="following",
        verbose_name="关注者",
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="followers",
        verbose_name="被关注者",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="关注时间")

    class Meta:
        """关注模型元数据"""
        db_table = "follows"
        constraints = [
            models.UniqueConstraint(
                fields=["follower", "following"],
                name="unique_follow",
            ),
        ]
        indexes = [
            models.Index(fields=["follower", "-created_at"], name="follows_follower_created_idx"),
            models.Index(fields=["following", "-created_at"], name="follows_following_created_idx"),
        ]
        verbose_name = "关注"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回关注记录的字符串表示"""
        return f"{self.follower_id} -> {self.following_id}"


class Notification(models.Model):
    """消息通知"""

    TYPE_LIKE = "like"
    TYPE_COMMENT = "comment"
    TYPE_REPLY = "reply"
    TYPE_FOLLOW = "follow"
    TYPE_FAVORITE = "favorite"
    TYPE_SYSTEM = "system"

    TYPE_CHOICES = [
        (TYPE_LIKE, "点赞"),
        (TYPE_COMMENT, "评论"),
        (TYPE_REPLY, "回复"),
        (TYPE_FOLLOW, "关注"),
        (TYPE_FAVORITE, "收藏"),
        (TYPE_SYSTEM, "系统"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name="接收人",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_notifications",
        null=True,
        blank=True,
        verbose_name="发送人",
    )
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="类型")
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
        verbose_name="关联帖子",
    )
    comment = models.ForeignKey(
        "posts.Comment",
        on_delete=models.CASCADE,
        related_name="notifications",
        null=True,
        blank=True,
        verbose_name="关联评论",
    )
    is_read = models.BooleanField(default=False, verbose_name="已读")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        """通知模型元数据"""
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["recipient", "is_read", "-created_at"],
                name="notif_recipient_read_idx",
            ),
        ]
        verbose_name = "通知"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回通知记录的字符串表示"""
        return f"[{self.type}] -> {self.recipient_id}"


class Report(models.Model):
    """举报"""

    STATUS_PENDING = "pending"
    STATUS_RESOLVED = "resolved"
    STATUS_DISMISSED = "dismissed"

    STATUS_CHOICES = [
        (STATUS_PENDING, "待处理"),
        (STATUS_RESOLVED, "已处理"),
        (STATUS_DISMISSED, "已驳回"),
    ]

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="举报人",
    )
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        related_name="reports",
        null=True,
        blank=True,
        verbose_name="被举报帖子",
    )
    comment = models.ForeignKey(
        "posts.Comment",
        on_delete=models.CASCADE,
        related_name="reports",
        null=True,
        blank=True,
        verbose_name="被举报评论",
    )
    reason = models.TextField(verbose_name="举报原因")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="状态",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="举报时间")

    class Meta:
        """举报模型元数据"""
        db_table = "reports"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["reporter", "status", "-created_at"],
                name="reports_reporter_status_idx",
            ),
            models.Index(fields=["status", "-created_at"], name="reports_status_created_idx"),
            models.Index(fields=["post", "status"], name="reports_post_status_idx"),
            models.Index(fields=["comment", "status"], name="reports_comment_status_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(post__isnull=False, comment__isnull=True)
                    | models.Q(post__isnull=True, comment__isnull=False)
                ),
                name="report_must_have_post_or_comment",
            ),
        ]
        verbose_name = "举报"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回举报记录的字符串表示"""
        target = f"post:{self.post_id}" if self.post_id else f"comment:{self.comment_id}"
        return f"{self.reporter_id} -> {target}"
