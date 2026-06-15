from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Board(models.Model):
    """板块模型，支持层级结构和版主"""
    name = models.CharField(max_length=80, unique=True, verbose_name="板块名称")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="板块标识")
    description = models.TextField(blank=True, verbose_name="板块简介")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="children",
        null=True,
        blank=True,
        verbose_name="父板块",
    )
    rules = models.TextField(blank=True, verbose_name="板块规则")
    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="moderated_boards",
        null=True,
        blank=True,
        verbose_name="版主",
    )

    class Meta:
        """板块模型元数据"""
        db_table = "boards"
        ordering = ["name"]
        verbose_name = "板块"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回板块名称"""
        return self.name

    def clean(self):
        """校验板块层级，防止循环引用"""
        super().clean()
        ancestor = self.parent
        while ancestor is not None:
            if ancestor.pk == self.pk:
                raise ValidationError("父板块不能指向自身或自己的子板块")
            ancestor = ancestor.parent


class Post(models.Model):
    """帖子模型，含标题、正文、板块、匿名/置顶/加精状态"""
    title = models.CharField(max_length=120, verbose_name="标题")
    body = models.TextField(verbose_name="正文")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="作者",
    )
    board = models.ForeignKey(
        Board,
        on_delete=models.PROTECT,
        related_name="posts",
        verbose_name="所属板块",
    )
    is_anonymous = models.BooleanField(default=False, verbose_name="匿名发布")
    view_count = models.PositiveIntegerField(default=0, verbose_name="浏览量")
    is_pinned = models.BooleanField(default=False, verbose_name="是否置顶")
    is_featured = models.BooleanField(default=False, verbose_name="是否加精")
    is_draft = models.BooleanField(default=False, verbose_name="是否草稿")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        """帖子模型元数据，含排序和索引配置"""
        db_table = "posts"
        ordering = ["-is_pinned", "-created_at"]
        indexes = [
            models.Index(fields=["board", "created_at"], name="posts_board_created_idx"),
            models.Index(fields=["author", "created_at"], name="posts_author_created_idx"),
            models.Index(
                fields=["is_draft", "-is_pinned", "-created_at"],
                name="posts_public_order_idx",
            ),
            models.Index(
                fields=["-is_pinned", "-is_featured", "-created_at"],
                name="posts_hot_order_idx",
            ),
        ]
        verbose_name = "帖子"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回帖子标题"""
        return self.title


class Comment(models.Model):
    """评论模型，支持楼中楼回复和引用回复"""
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="所属帖子",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="作者",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="replies",
        null=True,
        blank=True,
        verbose_name="父评论",
    )
    quote = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        related_name="quoted_by",
        null=True,
        blank=True,
        verbose_name="引用评论",
    )
    body = models.TextField(verbose_name="回复内容")
    is_anonymous = models.BooleanField(default=False, verbose_name="匿名回复")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        """评论模型元数据，含索引配置"""
        db_table = "comments"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["post", "created_at"], name="comments_post_created_idx"),
            models.Index(fields=["author", "created_at"], name="comments_author_created_idx"),
            models.Index(fields=["post", "parent", "created_at"], name="comments_thread_idx"),
        ]
        verbose_name = "评论"
        verbose_name_plural = verbose_name

    def __str__(self):
        """返回评论的帖子 ID 和正文摘要"""
        return f"{self.post_id}: {self.body[:30]}"

    def clean(self):
        """校验评论归属、楼中楼及自引用限制"""
        super().clean()
        if self.parent_id and self.parent.post_id != self.post_id:
            raise ValidationError("楼中楼回复必须属于同一个帖子")
        if self.quote_id and self.quote.post_id != self.post_id:
            raise ValidationError("引用回复必须属于同一个帖子")
        if self.pk and self.parent_id == self.pk:
            raise ValidationError("评论不能回复自己")
        if self.pk and self.quote_id == self.pk:
            raise ValidationError("评论不能引用自己")
