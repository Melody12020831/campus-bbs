from django.db.models.signals import post_save
from django.dispatch import receiver

from posts.models import Comment

from .models import Favorite, Follow, Like, Notification


@receiver(post_save, sender=Like)
def notify_on_like(sender, instance, created, **kwargs):
    """点赞时通知被赞对象的作者"""
    if not created:
        return

    target = instance.content_object
    if target is None:
        return

    author = getattr(target, "author", None)
    if author is None or author.id == instance.user_id:
        return

    post = target if hasattr(target, "title") else getattr(target, "post", None)

    Notification.objects.create(
        recipient=author,
        sender=instance.user,
        type=Notification.TYPE_LIKE,
        post=post,
        comment=target if isinstance(target, Comment) else None,
    )


@receiver(post_save, sender=Comment)
def notify_on_comment(sender, instance, created, **kwargs):
    """评论时通知帖子作者；回复时通知父评论作者"""
    if not created:
        return

    # 回复父评论 → 通知父评论作者
    if instance.parent_id:
        parent_author = instance.parent.author
        if parent_author.id != instance.author_id:
            Notification.objects.create(
                recipient=parent_author,
                sender=instance.author,
                type=Notification.TYPE_REPLY,
                post=instance.post,
                comment=instance,
            )

    # 评论帖子 → 通知帖子作者（不重复通知自己）
    post_author = instance.post.author
    if post_author.id != instance.author_id:
        # 避免和上面的回复通知重复（如果父评论作者就是帖子作者）
        if not (instance.parent_id and instance.parent.author_id == post_author.id):
            Notification.objects.create(
                recipient=post_author,
                sender=instance.author,
                type=Notification.TYPE_COMMENT,
                post=instance.post,
                comment=instance,
            )


@receiver(post_save, sender=Favorite)
def notify_on_favorite(sender, instance, created, **kwargs):
    """收藏时通知帖子作者"""
    if not created:
        return

    post_author = instance.post.author
    if post_author.id == instance.user_id:
        return

    Notification.objects.create(
        recipient=post_author,
        sender=instance.user,
        type=Notification.TYPE_FAVORITE,
        post=instance.post,
    )


@receiver(post_save, sender=Follow)
def notify_on_follow(sender, instance, created, **kwargs):
    """关注时通知被关注者"""
    if not created:
        return

    Notification.objects.create(
        recipient=instance.following,
        sender=instance.follower,
        type=Notification.TYPE_FOLLOW,
    )