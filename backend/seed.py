import os
import sys
from datetime import timedelta
from pathlib import Path

import django
from django.utils import timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campus_bbs.settings")

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402
from django.contrib.contenttypes.models import ContentType  # noqa: E402

from interactions.models import Favorite, Follow, Like, Notification  # noqa: E402
from posts.models import Board, Comment, Post  # noqa: E402
from reputation.models import PointTransaction  # noqa: E402

User = get_user_model()

NOW = timezone.now()


def create_users():
    """创建测试用户（管理员、版主、普通用户）"""
    users = {}

    # 登录方式说明：所有用户使用 username（如下箭头所指）登录，不是 student_id
    admin, _ = User.objects.get_or_create(
        username="admin",  # <-- 登录名
        defaults={
            "student_id": "admin001",
            "email": "admin@campus.edu",
            "nickname": "管理员",
            "department": "教务处",
            "enrollment_year": 2020,
            "role": User.ROLE_ADMIN,
            "is_staff": True,
            "is_superuser": True,
        },
    )
    if _:
        admin.set_password("admin123")  # <-- 密码
        admin.save()
    users["admin"] = admin

    # username / student_id / nickname / dept / year / role
    for username, sid, nickname, dept, year, role in [
        ("moderator1", "mod001", "版主张三", "计算机学院", 2021, User.ROLE_MODERATOR),
        ("moderator2", "mod002", "版主李四", "外国语学院", 2021, User.ROLE_MODERATOR),
    ]:
        u, created = User.objects.get_or_create(
            username=username,  # <-- 登录用此字段
            defaults={
                "student_id": sid,
                "email": f"{username}@campus.edu",
                "nickname": nickname,
                "department": dept,
                "enrollment_year": year,
                "role": role,
                "is_staff": True,
            },
        )
        if created:
            u.set_password("password123")  # <-- 密码
            u.save()
        users[username] = u  # dict key = username

    for username, sid, nickname, dept, year in [
        ("alice", "2024001", "爱丽丝", "计算机学院", 2023),
        ("bob", "2024002", "鲍勃", "数学学院", 2023),
        ("charlie", "2024003", "查理", "物理学院", 2022),
        ("diana", "2024004", "戴安娜", "文学院", 2022),
        ("eve", "2024005", "伊芙", "艺术学院", 2024),
        ("frank", "2024006", "弗兰克", "计算机学院", 2023),
        ("grace", "2024007", "格蕾丝", "经管学院", 2024),
    ]:
        u, created = User.objects.get_or_create(
            username=username,  # <-- 登录用此字段
            defaults={
                "student_id": sid,
                "email": f"{username}@campus.edu",
                "nickname": nickname,
                "department": dept,
                "enrollment_year": year,
                "role": User.ROLE_USER,
            },
        )
        if created:
            u.set_password("password123")  # <-- 密码
            u.save()
        users[username] = u  # dict key = username

    print(f"  users: {User.objects.count()}")
    return users


def create_boards(users):
    """创建测试板块"""
    boards = {}
    boards_data = [
        ("校园生活", "campus-life", "分享校园日常、社团活动、宿舍趣事", "moderator1"),
        ("学术交流", "academic", "课程讨论、学习方法、考研考公", "moderator1"),
        ("二手交易", "secondhand", "闲置转让、拼单团购、失物招领", "moderator2"),
        ("求职招聘", "jobs", "实习信息、校招社招、求职经验", "moderator2"),
        ("吐槽灌水", "water", "轻松一刻、树洞匿名、快乐源泉", None),
        ("技术交流", "tech", "编程开发、OJ 题解、技术干货", "moderator1"),
        ("情感天地", "love", "恋爱分享、情感树洞、人际交往", None),
        ("吃货联盟", "food", "食堂点评、外卖推荐、美食探店", "moderator2"),
    ]
    for name, slug, desc, mod_key in boards_data:
        mod = users.get(mod_key) if mod_key else None
        board, _ = Board.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "description": desc, "moderator": mod},
        )
        boards[slug] = board
    print(f"  boards: {Board.objects.count()}")
    return boards


def create_posts(users, boards):
    """创建测试帖子"""
    posts = []
    posts_data = [
        ("食堂三楼新开的麻辣香锅好吃吗？",
         "今天看到食堂三楼新开了麻辣香锅，有没有去试过的同学？味道怎么样？价位如何？",
         "alice", "food", 48, False),
        ("2024考研经验分享",
         "终于上岸了！分享一下我的备考经验：数学三刷教材，英语背单词要坚持到考前，政治跟紧腿姐...",
         "bob", "academic", 72, False),
        ("出二手高数课本，带笔记",
         "大一高数上下册，同济版，上面有详细的课堂笔记和习题标注。价格好商量，私信联系。",
         "charlie", "secondhand", 24, False),
        ("腾讯实习面经（已拿offer）",
         "分享一下腾讯后端开发实习的面经：一轮笔试+三轮面试。笔试主要是算法题...",
         "diana", "jobs", 36, False),
        ("学校图书馆的猫生崽了！",
         "图书馆后门那只橘猫生了四只小奶猫，超可爱！去看的时候记得带点猫粮。",
         "eve", "campus-life", 12, False),
        ("Python 装饰器到底怎么理解？",
         "学了三天装饰器还是有点晕，有没有大佬用通俗的语言解释一下？最好能给几个实际例子。",
         "frank", "tech", 6, False),
        ("树洞：暗恋隔壁班的一个人",
         "每次上课都会偷偷看她，但是不敢表白。马上要毕业了，要不要鼓起勇气？",
         "grace", "love", 2, True),
        ("周末有人一起打羽毛球吗？",
         "周六下午想去体育馆打羽毛球，寻找球友。水平一般，娱乐为主~",
         "alice", "campus-life", 4, False),
        ("Linux 下如何批量重命名文件？",
         "有一堆照片需要按照日期重命名，有没有好用的命令行工具推荐？",
         "bob", "tech", 18, False),
        ("吐槽一下学校的新教务系统",
         "新教务系统太难用了吧！选课界面卡得要死，查成绩还要跳转三次...",
         "charlie", "water", 8, True),
        ("出一台几乎全新的 iPad Air",
         "买了不到三个月，带原装盒子和充电器。因为想换 Pro 所以出掉，价格可小刀。",
         "frank", "secondhand", 1, False),
        ("秋季校招公司红黑榜",
         "整理了一下今年校招的各家公司评价，欢迎大家补充。互联网大厂、国企、外企都有涵盖。",
         "diana", "jobs", 96, False),
    ]
    for title, body, author, board, hours, anon in posts_data:
        created_at = NOW - timedelta(hours=hours)
        post, _ = Post.objects.get_or_create(
            title=title,
            board=boards[board],
            author=users[author],
            defaults={
                "body": body,
                "is_anonymous": anon,
                "created_at": created_at,
                "updated_at": created_at,
            },
        )
        if _:
            Post.objects.filter(pk=post.pk).update(
                created_at=created_at, updated_at=created_at,
            )
            post.refresh_from_db()
        posts.append(post)
    print(f"  posts: {Post.objects.count()}")
    return posts


def create_comments(users, posts):
    """创建测试评论"""
    comments_data = [
        ("我觉得还不错！就是有点辣，不能吃辣的同学慎点。", "bob", 0, 40),
        ("价格人均30左右，量挺多的，两个人吃一份就够了。", "diana", 0, 36),
        ("请问是哪个食堂呀？", "frank", 0, 30),
        ("同求，周末去试试", "grace", 0, 28),
        ("谢谢学长分享！请问数学用的什么教材？", "alice", 1, 60),
        ("高数同济版，线代同济版，概率论浙大版。重点是刷题！", "bob", 1, 58),
        ("课本还在吗？我想要！", "eve", 2, 20),
        ("还在的，私信你了", "charlie", 2, 18),
        ("恭喜！请问一面主要问了哪些算法题？", "frank", 3, 30),
        ("主要是二叉树和动态规划，LeetCode medium 难度", "diana", 3, 28),
        ("太可爱了！求具体位置！", "grace", 4, 10),
        ("在图书馆后门的花坛旁边，去的时候轻声一点别吓到猫妈妈", "eve", 4, 8),
        ("装饰器本质上是一个函数，它接收一个函数作为参数并返回一个新的函数。"
         "可以把装饰器理解为一个包装。", "charlie", 5, 4),
        ("推荐看 Fluent Python 的装饰器章节，讲得很透彻", "diana", 5, 3),
        ("冲冲冲！毕业前不留遗憾！", "alice", 6, 1),
        ("支持你！勇敢一点！", "frank", 6, 1),
        ("我有拍子，加我一个！", "bob", 7, 3),
        ("用 rename 命令：rename 's/old/new/' *.jpg", "alice", 8, 14),
        ("也可以用 mmv 工具，支持批量移动和重命名", "charlie", 8, 10),
        ("深有同感！选课那天我刷了半小时才进去", "eve", 9, 6),
        ("还能再便宜一点吗？", "grace", 10, 0),
    ]

    comments = []
    for body, author, post_idx, hours in comments_data:
        created_at = NOW - timedelta(hours=hours)
        comment, _ = Comment.objects.get_or_create(
            post=posts[post_idx],
            author=users[author],
            body=body,
            defaults={"parent": None},
        )
        if _:
            Comment.objects.filter(pk=comment.pk).update(created_at=created_at)
            comment.refresh_from_db()
        comments.append(comment)

    nested_replies = [
        ("三楼的麻辣香锅，就是那个新开的窗口", "alice",
         "请问是哪个食堂呀？", 0, 26),
        ("好的谢谢！", "grace",
         "请问是哪个食堂呀？", 0, 24),
        ("谢谢！已经开始刷题了", "frank",
         "主要是二叉树和动态规划，LeetCode medium 难度", 3, 26),
    ]
    for body, author, parent_body, parent_post_idx, hours in nested_replies:
        parent = Comment.objects.get(
            post=posts[parent_post_idx],
            body=parent_body,
            parent__isnull=True,
        )
        created_at = NOW - timedelta(hours=hours)
        reply, _ = Comment.objects.get_or_create(
            post=parent.post,
            author=users[author],
            parent=parent,
            body=body,
        )
        if _:
            Comment.objects.filter(pk=reply.pk).update(created_at=created_at)

    print(f"  comments: {Comment.objects.count()}")
    return Comment.objects.filter(parent__isnull=True).order_by("created_at")[:len(comments_data)]


def create_likes(users, posts, comments):
    """创建测试点赞记录"""
    post_ct = ContentType.objects.get_for_model(Post)
    comment_ct = ContentType.objects.get_for_model(Comment)

    like_pairs = [
        (users["alice"], post_ct, posts[0]),
        (users["bob"], post_ct, posts[0]),
        (users["charlie"], post_ct, posts[1]),
        (users["diana"], post_ct, posts[1]),
        (users["eve"], post_ct, posts[2]),
        (users["frank"], post_ct, posts[3]),
        (users["grace"], post_ct, posts[4]),
        (users["alice"], post_ct, posts[5]),
        (users["bob"], post_ct, posts[5]),
        (users["charlie"], post_ct, posts[6]),
        (users["diana"], post_ct, posts[7]),
        (users["eve"], post_ct, posts[8]),
        (users["frank"], post_ct, posts[9]),
        (users["grace"], post_ct, posts[10]),
        (users["alice"], post_ct, posts[11]),
        (users["charlie"], comment_ct, comments[0]),
        (users["diana"], comment_ct, comments[0]),
        (users["eve"], comment_ct, comments[1]),
        (users["frank"], comment_ct, comments[5]),
        (users["grace"], comment_ct, comments[12]),
        (users["alice"], comment_ct, comments[13]),
    ]
    for user, ct, obj in like_pairs:
        Like.objects.get_or_create(user=user, content_type=ct, object_id=obj.pk)
    print(f"  likes: {Like.objects.count()}")


def create_favorites(users, posts):
    """创建测试收藏记录"""
    fav_pairs = [
        (users["alice"], posts[1]),
        (users["bob"], posts[3]),
        (users["charlie"], posts[5]),
        (users["diana"], posts[0]),
        (users["eve"], posts[1]),
        (users["frank"], posts[3]),
        (users["grace"], posts[5]),
        (users["alice"], posts[8]),
        (users["bob"], posts[11]),
    ]
    for user, post in fav_pairs:
        Favorite.objects.get_or_create(user=user, post=post)
    print(f"  favorites: {Favorite.objects.count()}")


def create_follows(users):
    """创建测试关注记录"""
    follow_pairs = [
        (users["alice"], users["moderator1"]),
        (users["bob"], users["moderator1"]),
        (users["charlie"], users["moderator2"]),
        (users["diana"], users["admin"]),
        (users["eve"], users["alice"]),
        (users["frank"], users["bob"]),
        (users["grace"], users["alice"]),
        (users["alice"], users["bob"]),
        (users["bob"], users["charlie"]),
        (users["charlie"], users["diana"]),
    ]
    for follower, following in follow_pairs:
        Follow.objects.get_or_create(follower=follower, following=following)
    print(f"  follows: {Follow.objects.count()}")


def create_notifications(comments):
    """创建测试通知记录"""
    notification_count = 0

    post_ct = ContentType.objects.get_for_model(Post)
    likes_on_posts = Like.objects.filter(content_type=post_ct).select_related("user")
    for like in likes_on_posts:
        try:
            post = Post.objects.get(pk=like.object_id)
        except Post.DoesNotExist:
            continue
        if post.author_id != like.user_id:
            Notification.objects.get_or_create(
                recipient=post.author,
                sender=like.user,
                type=Notification.TYPE_LIKE,
                post=post,
                defaults={"is_read": False},
            )
            notification_count += 1

    for comment in comments:
        if comment.author_id != comment.post.author_id:
            Notification.objects.get_or_create(
                recipient=comment.post.author,
                sender=comment.author,
                type=Notification.TYPE_COMMENT,
                post=comment.post,
                comment=comment,
                defaults={"is_read": False},
            )
            notification_count += 1

    for follow in Follow.objects.all():
        Notification.objects.get_or_create(
            recipient=follow.following,
            sender=follow.follower,
            type=Notification.TYPE_FOLLOW,
            defaults={"is_read": False},
        )
        notification_count += 1

    print(f"  notifications: {notification_count}")


def create_point_transactions(posts, comments):
    """创建测试积分流水记录"""
    tx_count = 0
    for post in posts:
        PointTransaction.objects.get_or_create(
            user=post.author, reason=PointTransaction.REASON_POST, post=post,
            defaults={"amount": 5, "created_at": post.created_at},
        )
        tx_count += 1

    for comment in comments:
        PointTransaction.objects.get_or_create(
            user=comment.author, reason=PointTransaction.REASON_COMMENT,
            comment=comment,
            defaults={"amount": 2, "created_at": comment.created_at},
        )
        tx_count += 1

    post_ct = ContentType.objects.get_for_model(Post)
    likes = Like.objects.filter(content_type=post_ct).select_related("user")
    for like in likes:
        try:
            post = Post.objects.get(pk=like.object_id)
        except Post.DoesNotExist:
            continue
        PointTransaction.objects.get_or_create(
            user=post.author, reason=PointTransaction.REASON_LIKE, post=post,
            defaults={"amount": 1, "created_at": NOW},
        )
        tx_count += 1

    print(f"  point_transactions: {tx_count}")


def main():
    """执行数据库填充主流程"""
    print("Seeding database...\n")

    print("[1/7] Creating users...")
    users = create_users()

    print("[2/7] Creating boards...")
    boards = create_boards(users)

    print("[3/7] Creating posts...")
    posts = create_posts(users, boards)

    print("[4/7] Creating comments...")
    comments = create_comments(users, posts)

    print("[5/7] Creating likes, favorites, follows...")
    create_likes(users, posts, comments)
    create_favorites(users, posts)
    create_follows(users)

    print("[6/7] Creating notifications...")
    create_notifications(comments)

    print("[7/7] Creating point transactions...")
    create_point_transactions(posts, comments)

    print("\nDone! Database seeded successfully.")
    print("\n登录信息 (使用 username 登录，不是 student_id):")
    print("  ┌─────────────┬──────────────┬──────────┬────────────────────┐")
    print("  │ username    │ password     │ role     │ student_id         │")
    print("  ├─────────────┼──────────────┼──────────┼────────────────────┤")
    print("  │ admin       │ admin123     │ admin    │ admin001           │")
    print("  │ moderator1  │ password123  │moderator │ mod001             │")
    print("  │ moderator2  │ password123  │moderator │ mod002             │")
    print("  │ alice       │ password123  │ user     │ 2024001            │")
    print("  │ bob         │ password123  │ user     │ 2024002            │")
    print("  │ charlie     │ password123  │ user     │ 2024003            │")
    print("  │ diana       │ password123  │ user     │ 2024004            │")
    print("  │ eve         │ password123  │ user     │ 2024005            │")
    print("  │ frank       │ password123  │ user     │ 2024006            │")
    print("  │ grace       │ password123  │ user     │ 2024007            │")
    print("  └─────────────┴──────────────┴──────────┴────────────────────┘")


if __name__ == "__main__":
    main()
