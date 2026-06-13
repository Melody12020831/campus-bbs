from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from interactions.models import Like
from posts.models import Comment, Post

from .models import PointRule, PointTransaction


def _get_points_for(action: str) -> int:
    try:
        rule = PointRule.objects.filter(action=action, enabled=True).first()
        if rule:
            return rule.points
    except Exception:
        return 0
    return 0


@receiver(post_save, sender=Post)
def post_created_or_featured(sender, instance: Post, created, **kwargs):
    # 发帖奖励
    if created:
        pts = _get_points_for("post")
        if pts:
            PointTransaction.objects.create(
                user=instance.author, amount=pts, reason=PointTransaction.REASON_POST, post=instance
            )


@receiver(pre_save, sender=Post)
def post_pre_save(sender, instance: Post, **kwargs):
    # store previous is_featured state for comparison in post_save
    if instance.pk:
        try:
            prev = Post.objects.filter(pk=instance.pk).values("is_featured").first()
            instance._prev_is_featured = prev.get("is_featured") if prev else False
        except Exception:
            instance._prev_is_featured = False
    else:
        instance._prev_is_featured = False


@receiver(post_save, sender=Post)
def post_featured_award(sender, instance: Post, created, **kwargs):
    if created:
        return
    prev = getattr(instance, "_prev_is_featured", False)
    if not prev and instance.is_featured:
        pts = _get_points_for("featured")
        if pts:
            PointTransaction.objects.create(
                user=instance.author,
                amount=pts,
                reason=PointTransaction.REASON_FEATURED,
                post=instance,
            )


@receiver(post_save, sender=Comment)
def comment_created_award(sender, instance: Comment, created, **kwargs):
    if not created:
        return
    pts = _get_points_for("comment")
    if pts:
        PointTransaction.objects.create(
            user=instance.author,
            amount=pts,
            reason=PointTransaction.REASON_COMMENT,
            post=instance.post,
            comment=instance,
        )


@receiver(post_save, sender=Like)
def like_created_award(sender, instance: Like, created, **kwargs):
    if not created:
        return

    target = instance.content_object
    if target is None:
        return

    # award point to author of target if exists and not self-like
    author = getattr(target, "author", None)
    if author is None:
        return
    if author.id == instance.user_id:
        return

    pts = _get_points_for("liked")
    if pts:
        # If target is a comment, associate comment; if post, associate post
        kwargs = {"user": author, "amount": pts, "reason": PointTransaction.REASON_LIKE}
        if hasattr(target, "post") and not hasattr(target, "title"):
            # it's a comment
            kwargs["comment"] = target
            kwargs["post"] = target.post
        else:
            # post
            kwargs["post"] = target
        PointTransaction.objects.create(**kwargs)
