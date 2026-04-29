import pytest
from django.contrib.auth import get_user_model
from posts.models import Post, Category

User = get_user_model()


@pytest.mark.django_db
class TestCategory:
    def test_create_category(self):
        cat = Category.objects.create(name="Academics", slug="academics")
        assert str(cat) == "Academics"

    def test_slug_is_unique(self):
        Category.objects.create(name="Academics", slug="academics")
        with pytest.raises(Exception):
            Category.objects.create(name="Academics 2", slug="academics")


@pytest.mark.django_db
class TestPost:
    def test_create_post(self, create_user):
        user = create_user()
        cat = Category.objects.create(name="General", slug="general")
        post = Post.objects.create(
            title="Test Post",
            body="Hello world",
            author=user,
            category=cat,
        )
        assert post.title == "Test Post"
        assert post.author == user
        assert post.is_anonymous is False
        assert post.view_count == 0

    def test_str_representation(self, create_user):
        user = create_user()
        post = Post.objects.create(title="My Title", body="content", author=user)
        assert str(post) == "My Title"

    def test_anonymous_post(self, create_user):
        user = create_user()
        post = Post.objects.create(
            title="Secret", body="hidden", author=user, is_anonymous=True
        )
        assert post.is_anonymous is True
        assert post.author == user
