import random

import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_bbs.settings')
django.setup()

from posts.models import Board
from django.contrib.auth import get_user_model

User = get_user_model()

# 获取一个管理员用户作为版主
admin = User.objects.filter(is_staff=True).first()

boards_data = [
    {"name": "校园生活", "slug": "campus-life", "description": "分享校园日常、社团活动、宿舍趣事"},
    {"name": "学术交流", "slug": "academic", "description": "课程讨论、学习方法、考研考公"},
    {"name": "二手交易", "slug": "secondhand", "description": "闲置转让、拼单团购、失物招领"},
    {"name": "求职招聘", "slug": "jobs", "description": "实习信息、校招社招、求职经验"},
    {"name": "吐槽灌水", "slug": "water", "description": "轻松一刻、树洞匿名、快乐源泉"},
    {"name": "技术交流", "slug": "tech", "description": "编程开发、OJ 题解、技术干货"},
    {"name": "情感天地", "slug": "love", "description": "恋爱分享、情感树洞、人际交往"},
    {"name": "吃货联盟", "slug": "food", "description": "食堂点评、外卖推荐、美食探店"},
]

created = 0
for data in boards_data:
    board, created_flag = Board.objects.get_or_create(
        slug=data["slug"],
        defaults={
            "name": data["name"],
            "description": data["description"],
            "moderator": admin,
        }
    )
    if created_flag:
        created += 1
        print(f"创建板块: {board.name}")
    else:
        print(f"板块已存在: {board.name}")

print(f"\n共创建 {created} 个板块，总计 {Board.objects.count()} 个板块")