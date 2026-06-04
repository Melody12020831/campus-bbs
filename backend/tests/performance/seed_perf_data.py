import os
import random
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campus_bbs.settings")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType

from interactions.models import Favorite, Follow, Like, Notification
from posts.models import Board, Comment, Post
from reputation.models import PointRule, UserLevel

User = get_user_model()

PERF_PASSWORD = os.getenv("PERF_PASSWORD", "PerfTest12345")
USER_COUNT = int(os.getenv("PERF_USER_COUNT", "120"))
POST_COUNT = int(os.getenv("PERF_POST_COUNT", "600"))
COMMENT_COUNT = int(os.getenv("PERF_COMMENT_COUNT", "2000"))
LIKE_COUNT = int(os.getenv("PERF_LIKE_COUNT", "1200"))
FAVORITE_COUNT = int(os.getenv("PERF_FAVORITE_COUNT", "800"))
FOLLOW_COUNT = int(os.getenv("PERF_FOLLOW_COUNT", "600"))
NOTIFICATION_COUNT = int(os.getenv("PERF_NOTIFICATION_COUNT", "1000"))

BOARD_DATA = [
    ("性能测试-校园生活", "perf-campus-life"),
    ("性能测试-学术交流", "perf-academic"),
    ("性能测试-二手交易", "perf-secondhand"),
    ("性能测试-求职招聘", "perf-jobs"),
    ("性能测试-吐槽灌水", "perf-water"),
    ("性能测试-技术交流", "perf-tech"),
    ("性能测试-情感天地", "perf-love"),
    ("性能测试-吃货联盟", "perf-food"),
]

POINT_RULES = {
    "post": (5, "发帖"),
    "comment": (2, "回帖"),
    "liked": (1, "被赞"),
    "featured": (10, "被加精"),
    "daily_login": (1, "每日登录"),
}

LEVELS = [
    ("新手", 0, "Lv1"),
    ("活跃用户", 50, "Lv2"),
    ("社区达人", 100, "Lv3"),
    ("校园明星", 300, "Lv4"),
    ("论坛元老", 1000, "Lv5"),
]


def create_users():
    admin_user, _ = User.objects.get_or_create(
        username="perf_admin",
        defaults={
            "student_id": "perf_admin",
            "email": "perf_admin@example.com",
            "role": "admin",
            "is_staff": True,
            "is_superuser": True,
        },
    )
    admin_user.set_password(PERF_PASSWORD)
    admin_user.role = "admin"
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.save()

    users = []
    for index in range(1, USER_COUNT + 1):
        username = f"perf_user_{index:04d}"
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "student_id": username,
                "email": f"{username}@example.com",
                "nickname": f"性能用户{index}",
                "department": "Performance Lab",
                "enrollment_year": 2024,
            },
        )
        if created or not user.has_usable_password():
            user.set_password(PERF_PASSWORD)
            user.save()
        users.append(user)
    return admin_user, users


def create_boards(admin_user):
    boards = []
    for name, slug in BOARD_DATA:
        board, _ = Board.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "description": f"{name} 性能测试板块",
                "moderator": admin_user,
            },
        )
        boards.append(board)
    return boards


def create_rules_and_levels():
    for action, (points, description) in POINT_RULES.items():
        PointRule.objects.update_or_create(
            action=action,
            defaults={
                "points": points,
                "description": description,
                "enabled": True,
            },
        )
    for name, min_points, title in LEVELS:
        UserLevel.objects.update_or_create(
            name=name,
            defaults={
                "min_points": min_points,
                "title": title,
                "privileges": f"{title} 权益",
            },
        )


def create_posts(users, boards):
    existing_count = Post.objects.filter(title__startswith="性能测试帖子").count()
    if existing_count >= POST_COUNT:
        return list(Post.objects.filter(title__startswith="性能测试帖子")[:POST_COUNT])

    for index in range(existing_count + 1, POST_COUNT + 1):
        Post.objects.create(
            title=f"性能测试帖子 {index}",
            body=f"这是第 {index} 篇性能测试帖子，用于列表、详情、搜索和互动压测。",
            author=users[index % len(users)],
            board=boards[index % len(boards)],
            view_count=random.randint(0, 2000),
            is_featured=index % 25 == 0,
            is_pinned=index % 100 == 0,
        )
    return list(Post.objects.filter(title__startswith="性能测试帖子")[:POST_COUNT])


def create_comments(users, posts):
    existing_count = Comment.objects.filter(body__startswith="性能测试评论").count()
    if existing_count >= COMMENT_COUNT:
        return

    for index in range(existing_count + 1, COMMENT_COUNT + 1):
        post = posts[index % len(posts)]
        parent = None
        if index % 5 == 0:
            parent = Comment.objects.filter(post=post, parent__isnull=True).first()
        Comment.objects.create(
            post=post,
            author=users[index % len(users)],
            parent=parent,
            body=f"性能测试评论 {index}",
        )


def create_interactions(users, posts):
    post_type = ContentType.objects.get_for_model(Post)
    like_rows = []
    favorite_rows = []
    follow_rows = []

    for index in range(LIKE_COUNT):
        like_rows.append(
            Like(
                user=users[index % len(users)],
                content_type=post_type,
                object_id=posts[index % len(posts)].id,
            ),
        )
    Like.objects.bulk_create(like_rows, ignore_conflicts=True)

    for index in range(FAVORITE_COUNT):
        favorite_rows.append(
            Favorite(
                user=users[index % len(users)],
                post=posts[(index * 3) % len(posts)],
            ),
        )
    Favorite.objects.bulk_create(favorite_rows, ignore_conflicts=True)

    for index in range(FOLLOW_COUNT):
        follower = users[index % len(users)]
        following = users[(index + 7) % len(users)]
        if follower.id != following.id:
            follow_rows.append(Follow(follower=follower, following=following))
    Follow.objects.bulk_create(follow_rows, ignore_conflicts=True)


def create_notifications(users, posts):
    existing_count = Notification.objects.filter(type="system").count()
    if existing_count >= NOTIFICATION_COUNT:
        return

    rows = []
    for index in range(existing_count + 1, NOTIFICATION_COUNT + 1):
        rows.append(
            Notification(
                recipient=users[index % len(users)],
                type="system",
                post=posts[index % len(posts)],
                is_read=index % 3 == 0,
            ),
        )
    Notification.objects.bulk_create(rows, ignore_conflicts=True)


def main():
    random.seed(20260601)
    admin_user, users = create_users()
    boards = create_boards(admin_user)
    create_rules_and_levels()
    posts = create_posts(users, boards)
    create_comments(users, posts)
    create_interactions(users, posts)
    create_notifications(users, posts)

    print("性能测试数据准备完成")
    print(f"用户: {User.objects.filter(username__startswith='perf_').count()}")
    print(f"板块: {len(boards)}")
    print(f"帖子: {Post.objects.filter(title__startswith='性能测试帖子').count()}")
    print(f"评论: {Comment.objects.filter(body__startswith='性能测试评论').count()}")
    print(f"脚本路径: {Path(__file__).resolve()}")


if __name__ == "__main__":
    main()
