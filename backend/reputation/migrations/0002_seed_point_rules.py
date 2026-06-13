from django.db import migrations


def seed_rules(apps, _schema_editor):
    PointRule = apps.get_model("reputation", "PointRule")
    UserLevel = apps.get_model("reputation", "UserLevel")

    rules = [
        {"action": "post", "points": 5, "description": "发帖奖励", "enabled": True},
        {"action": "comment", "points": 2, "description": "回帖奖励", "enabled": True},
        {"action": "liked", "points": 1, "description": "被点赞奖励", "enabled": True},
        {"action": "featured", "points": 10, "description": "帖子被加精", "enabled": True},
    ]
    for r in rules:
        PointRule.objects.get_or_create(action=r["action"], defaults=r)

    levels = [
        {"name": "Bronze", "min_points": 0, "title": "新手上路", "privileges": "基础发言"},
        {"name": "Silver", "min_points": 10, "title": "活跃用户", "privileges": "更多发言权限"},
        {"name": "Gold", "min_points": 50, "title": "资深用户", "privileges": "优先推荐"},
        {"name": "Platinum", "min_points": 200, "title": "论坛元老", "privileges": "专属标识"},
    ]
    for lv in levels:
        UserLevel.objects.get_or_create(name=lv["name"], defaults=lv)


def reverse(_apps, _schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("reputation", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_rules, reverse),
    ]
