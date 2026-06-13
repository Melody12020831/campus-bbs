from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("posts", "0001_initial"),
    ]

    operations = [
        migrations.AddIndex(
            model_name="post",
            index=models.Index(
                fields=["is_draft", "-is_pinned", "-created_at"],
                name="posts_public_order_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="post",
            index=models.Index(
                fields=["-is_pinned", "-is_featured", "-created_at"],
                name="posts_hot_order_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="comment",
            index=models.Index(
                fields=["post", "parent", "created_at"],
                name="comments_thread_idx",
            ),
        ),
    ]
