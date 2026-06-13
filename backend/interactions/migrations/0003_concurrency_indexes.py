from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("interactions", "0002_alter_notification_type"),
    ]

    operations = [
        migrations.AddIndex(
            model_name="favorite",
            index=models.Index(
                fields=["user", "-created_at"],
                name="favorites_user_created_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="favorite",
            index=models.Index(
                fields=["post", "-created_at"],
                name="favorites_post_created_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="follow",
            index=models.Index(
                fields=["follower", "-created_at"],
                name="follows_follower_created_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="follow",
            index=models.Index(
                fields=["following", "-created_at"],
                name="follows_following_created_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="report",
            index=models.Index(
                fields=["reporter", "status", "-created_at"],
                name="reports_reporter_status_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="report",
            index=models.Index(
                fields=["status", "-created_at"],
                name="reports_status_created_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="report",
            index=models.Index(
                fields=["post", "status"],
                name="reports_post_status_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="report",
            index=models.Index(
                fields=["comment", "status"],
                name="reports_comment_status_idx",
            ),
        ),
    ]
