from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from interactions.models import Like

from .models import Board, Comment, Post

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    """用户概要信息序列化器，返回用户基本字段"""
    class Meta:
        """序列化器元数据"""
        model = User
        fields = ("id", "username", "nickname", "role")
        read_only_fields = fields


class BoardBriefSerializer(serializers.ModelSerializer):
    """板块简要信息序列化器，仅返回 id/name/slug"""
    class Meta:
        """序列化器元数据"""
        model = Board
        fields = ("id", "name", "slug")
        read_only_fields = fields


class BoardSerializer(serializers.ModelSerializer):
    """板块完整信息序列化器，含父板块、版主及帖子数"""
    parent = BoardBriefSerializer(read_only=True)
    parent_id = serializers.PrimaryKeyRelatedField(
        queryset=Board.objects.all(),
        source="parent",
        required=False,
        allow_null=True,
        write_only=True,
    )
    moderator = UserSummarySerializer(read_only=True)
    moderator_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="moderator",
        required=False,
        allow_null=True,
        write_only=True,
    )
    post_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        """序列化器元数据"""
        model = Board
        fields = (
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "parent_id",
            "rules",
            "moderator",
            "moderator_id",
            "post_count",
        )
        read_only_fields = ("id",)

    def validate(self, attrs):
        """校验板块数据，调用模型的 clean 方法验证层级关系"""
        instance = self.instance or Board(**attrs)
        for field, value in attrs.items():
            setattr(instance, field, value)
        instance.clean()
        return attrs


class AnonymousAuthorMixin:
    """混入类，提供匿名作者的序列化逻辑"""
    def get_author(self, obj):
        """根据匿名状态返回作者信息或 None"""
        if obj.is_anonymous:
            return None
        if obj.author is None:
            return None
        return UserSummarySerializer(obj.author).data


class QuoteCommentSerializer(AnonymousAuthorMixin, serializers.ModelSerializer):
    """引用的评论序列化器，含作者信息和正文摘要"""
    author = serializers.SerializerMethodField()
    excerpt = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = Comment
        fields = ("id", "author", "excerpt", "is_anonymous", "created_at")
        read_only_fields = fields

    def get_excerpt(self, obj):
        """截取评论正文前 80 个字符作为摘要"""
        return obj.body[:80]


class CommentSerializer(AnonymousAuthorMixin, serializers.ModelSerializer):
    """评论序列化器，支持楼中楼、引用回复、点赞状态"""
    author = serializers.SerializerMethodField()
    post = serializers.PrimaryKeyRelatedField(read_only=True)
    post_id = serializers.PrimaryKeyRelatedField(
        queryset=Post.objects.all(),
        source="post",
        required=False,
        write_only=True,
    )
    quote = QuoteCommentSerializer(read_only=True)
    quote_id = serializers.PrimaryKeyRelatedField(
        queryset=Comment.objects.all(),
        source="quote",
        required=False,
        allow_null=True,
        write_only=True,
    )
    replies = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = Comment
        fields = (
            "id",
            "post",
            "post_id",
            "author",
            "parent",
            "quote",
            "quote_id",
            "body",
            "is_anonymous",
            "created_at",
            "replies",
            "like_count",
            "liked",
        )
        read_only_fields = ("id", "post", "author", "created_at", "replies", "like_count", "liked")

    def get_replies(self, obj):
        """获取评论的子回复列表，优先使用预取数据"""
        children_by_parent = self.context.get("comment_children_by_parent")
        if children_by_parent is not None:
            replies = children_by_parent.get(obj.id, [])
            return CommentSerializer(replies, many=True, context=self.context).data

        replies = obj.replies.select_related("author", "quote", "quote__author")
        return CommentSerializer(replies, many=True, context=self.context).data

    def get_like_count(self, obj):
        """获取评论的点赞总数"""
        ct = ContentType.objects.get_for_model(Comment)
        return Like.objects.filter(content_type=ct, object_id=obj.id).count()

    def get_liked(self, obj):
        """判断当前登录用户是否已点赞该评论"""
        request = self.context.get("request")
        if not request or not request.user or not request.user.is_authenticated:
            return False
        ct = ContentType.objects.get_for_model(Comment)
        return Like.objects.filter(
            user=request.user, content_type=ct, object_id=obj.id
        ).exists()

    def validate(self, attrs):
        """校验评论数据：帖子归属、楼中楼层级、自引用限制等"""
        post = attrs.get("post") or self.context.get("post")
        parent = attrs.get("parent")
        quote = attrs.get("quote")

        if self.instance is not None:
            if "post" in attrs and attrs["post"] != self.instance.post:
                raise serializers.ValidationError({"post_id": "不能修改评论所属帖子"})
            post = post or self.instance.post
            parent = parent or self.instance.parent
            quote = quote or self.instance.quote

        if post is None and parent is not None:
            post = parent.post
            attrs["post"] = post
        if post is None and quote is not None:
            post = quote.post
            attrs["post"] = post
        if post is None:
            raise serializers.ValidationError({"post_id": "必须指定所属帖子"})

        attrs["post"] = post
        if parent is not None and parent.post_id != post.id:
            raise serializers.ValidationError({"parent": "楼中楼回复必须属于同一个帖子"})
        if quote is not None and quote.post_id != post.id:
            raise serializers.ValidationError({"quote_id": "引用回复必须属于同一个帖子"})
        if self.instance is not None and parent is not None and parent.pk == self.instance.pk:
            raise serializers.ValidationError({"parent": "评论不能回复自己"})
        if self.instance is not None and quote is not None and quote.pk == self.instance.pk:
            raise serializers.ValidationError({"quote_id": "评论不能引用自己"})
        return attrs


class PostListSerializer(AnonymousAuthorMixin, serializers.ModelSerializer):
    """帖子列表序列化器，含摘要、评论数、点赞状态"""
    author = serializers.SerializerMethodField()
    board = BoardBriefSerializer(read_only=True)
    board_id = serializers.PrimaryKeyRelatedField(
        queryset=Board.objects.all(),
        source="board",
        write_only=True,
    )
    excerpt = serializers.SerializerMethodField()
    comment_count = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()

    class Meta:
        """序列化器元数据"""
        model = Post
        fields = (
            "id",
            "title",
            "excerpt",
            "author",
            "board",
            "board_id",
            "is_anonymous",
            "view_count",
            "comment_count",
            "like_count",
            "liked",
            "is_pinned",
            "is_featured",
            "is_draft",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "author",
            "view_count",
            "comment_count",
            "like_count",
            "liked",
            "is_pinned",
            "is_featured",
            "created_at",
            "updated_at",
        )

    def get_excerpt(self, obj):
        """截取帖子正文前 140 个字符作为摘要"""
        return obj.body[:140]

    def get_comment_count(self, obj):
        """获取帖子评论总数，优先使用注解字段"""
        return getattr(obj, "comment_count", obj.comments.count())

    def get_like_count(self, obj):
        """获取帖子的点赞总数"""
        ct = ContentType.objects.get_for_model(Post)
        return Like.objects.filter(content_type=ct, object_id=obj.id).count()

    def get_liked(self, obj):
        """判断当前登录用户是否已点赞该帖子"""
        request = self.context.get("request")
        if not request or not request.user or not request.user.is_authenticated:
            return False
        ct = ContentType.objects.get_for_model(Post)
        return Like.objects.filter(
            user=request.user, content_type=ct, object_id=obj.id
        ).exists()


class PostDetailSerializer(PostListSerializer):
    """帖子详情序列化器，额外包含评论树"""
    comments = serializers.SerializerMethodField()

    class Meta(PostListSerializer.Meta):
        """序列化器元数据"""
        fields = (
            "id",
            "title",
            "body",
            "author",
            "board",
            "board_id",
            "is_anonymous",
            "view_count",
            "comment_count",
            "like_count",
            "liked",
            "is_pinned",
            "is_featured",
            "is_draft",
            "created_at",
            "updated_at",
            "comments",
        )

    def get_comments(self, obj):
        """获取帖子的顶级评论树，优先使用预取数据构建层级"""
        prefetched = getattr(obj, "_prefetched_objects_cache", {}).get("comments")
        if prefetched is not None:
            children_by_parent = {}
            for comment in prefetched:
                children_by_parent.setdefault(comment.parent_id, []).append(comment)
            context = {**self.context, "comment_children_by_parent": children_by_parent}
            comments = [comment for comment in prefetched if comment.parent_id is None]
            return CommentSerializer(comments, many=True, context=context).data

        comments = obj.comments.filter(parent__isnull=True).select_related(
            "author",
            "quote",
            "quote__author",
        )
        return CommentSerializer(comments, many=True, context=self.context).data
