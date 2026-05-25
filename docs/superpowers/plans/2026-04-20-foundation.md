# Campus BBS — Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Set up the Django + Vue 3 monolith with user authentication, basic post CRUD, and a working SPA shell — the foundation all other features build on.

**Architecture:** Django REST Framework backend with 3 initial apps (accounts, posts, core). Vue 3 SPA frontend with Pinia + Vue Router. JWT auth via djangorestframework-simplejwt. SQLite for development.

**Tech Stack:** Python 3.11+, Django 5.x, DRF, simplejwt, Vue 3 (Vite), Pinia, Axios, Vitest, pytest

---

## File Structure

```
campus_bbs/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── accounts/
│   │   ├── __init__.py
│   │   ├── models.py          # Custom User model
│   │   ├── serializers.py     # UserSerializer, RegisterSerializer
│   │   ├── views.py           # Login, register, profile endpoints
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_serializers.py
│   │       └── test_views.py
│   ├── posts/
│   │   ├── __init__.py
│   │   ├── models.py          # Post, Category, Like models
│   │   ├── serializers.py     # PostSerializer, CategorySerializer
│   │   ├── views.py           # Post CRUD, like toggle
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_serializers.py
│   │       └── test_views.py
│   └── conftest.py            # Shared pytest fixtures
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── router/
│   │   │   └── index.js
│   │   ├── stores/
│   │   │   ├── auth.js        # Auth store (Pinia)
│   │   │   └── posts.js       # Posts store (Pinia)
│   │   ├── api/
│   │   │   └── client.js      # Axios instance with JWT interceptors
│   │   ├── views/
│   │   │   ├── LoginView.vue
│   │   │   ├── HomeView.vue
│   │   │   ├── PostDetailView.vue
│   │   │   ├── CreatePostView.vue
│   │   │   └── ProfileView.vue
│   │   └── components/
│   │       ├── NavBar.vue
│   │       ├── PostCard.vue
│   │       └── PostList.vue
│   └── tests/
│       ├── stores/
│       │   └── auth.test.js
│       └── components/
│           └── PostCard.test.js
└── docs/
```

---

## Task 1: Django Project Scaffold

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/config/settings.py`
- Create: `backend/config/urls.py`
- Create: `backend/config/__init__.py`
- Create: `backend/config/wsgi.py`
- Create: `backend/manage.py`
- Create: `backend/conftest.py`

- [ ] **Step 1: Create requirements.txt**

```txt
django==5.1
djangorestframework==3.15.2
djangorestframework-simplejwt==5.4.0
django-cors-headers==4.6.0
pytest==8.3.4
pytest-django==4.9.0
```

- [ ] **Step 2: Create Django project skeleton**

```bash
cd backend
pip install -r requirements.txt
django-admin startproject config .
```

- [ ] **Step 3: Configure settings.py**

Add to `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
]

from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
}
```

- [ ] **Step 4: Create conftest.py with shared fixtures**

```python
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    def _create_user(student_id="2024001", password="testpass123", **kwargs):
        defaults = {
            "username": student_id,
            "student_id": student_id,
            "department": "Computer Science",
            "enrollment_year": 2024,
        }
        defaults.update(kwargs)
        return User.objects.create_user(password=password, **defaults)
    return _create_user


@pytest.fixture
def authenticated_client(api_client, create_user):
    user = create_user()
    api_client.force_authenticate(user=user)
    return api_client, user
```

- [ ] **Step 5: Add pytest.ini config**

Create `backend/pytest.ini`:
```ini
[pytest]
DJANGO_SETTINGS_MODULE = config.settings
python_files = tests.py test_*.py *_tests.py
```

- [ ] **Step 6: Verify Django starts**

```bash
cd backend
python manage.py check
```
Expected: "System check identified no issues."

- [ ] **Step 7: Commit**

```bash
git add backend/
git commit -m "feat: scaffold Django project with DRF, JWT, CORS config"
```

---

## Task 2: Custom User Model (accounts app)

**Files:**
- Create: `backend/accounts/__init__.py`
- Create: `backend/accounts/models.py`
- Create: `backend/accounts/admin.py`
- Create: `backend/accounts/tests/__init__.py`
- Create: `backend/accounts/tests/test_models.py`

- [ ] **Step 1: Create accounts app**

```bash
cd backend
python manage.py startapp accounts
```

- [ ] **Step 2: Write failing test for User model**

`backend/accounts/tests/test_models.py`:
```python
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user_with_student_id(self):
        user = User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
            department="Computer Science",
            enrollment_year=2024,
        )
        assert user.student_id == "2024001"
        assert user.department == "Computer Science"
        assert user.enrollment_year == 2024
        assert user.check_password("testpass123")

    def test_student_id_is_unique(self):
        User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
        )
        with pytest.raises(Exception):
            User.objects.create_user(
                username="2024001_dup",
                student_id="2024001",
                password="testpass123",
            )

    def test_str_representation(self):
        user = User.objects.create_user(
            username="2024001",
            student_id="2024001",
            password="testpass123",
            department="CS",
        )
        assert str(user) == "2024001 (CS)"
```

- [ ] **Step 3: Run test to verify it fails**

```bash
cd backend
pytest accounts/tests/test_models.py -v
```
Expected: FAIL — custom User model not yet defined.

- [ ] **Step 4: Implement User model**

`backend/accounts/models.py`:
```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    student_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100, blank=True, default="")
    enrollment_year = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.student_id} ({self.department})" if self.department else self.student_id
```

Add to `config/settings.py`:
```python
AUTH_USER_MODEL = "accounts.User"

INSTALLED_APPS = [
    # ... existing apps ...
    "accounts",
]
```

- [ ] **Step 5: Create and run migrations**

```bash
cd backend
python manage.py makemigrations accounts
python manage.py migrate
```

- [ ] **Step 6: Run test to verify it passes**

```bash
cd backend
pytest accounts/tests/test_models.py -v
```
Expected: 3 passed.

- [ ] **Step 7: Register in admin**

`backend/accounts/admin.py`:
```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("student_id", "username", "department", "enrollment_year", "is_staff")
    search_fields = ("student_id", "username", "department")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Campus Info", {"fields": ("student_id", "department", "enrollment_year")}),
    )
```

- [ ] **Step 8: Commit**

```bash
git add accounts/ config/settings.py
git commit -m "feat: add custom User model with student_id, department, enrollment_year"
```

---

## Task 3: Auth API (register, login, profile)

**Files:**
- Create: `backend/accounts/serializers.py`
- Create: `backend/accounts/views.py`
- Create: `backend/accounts/urls.py`
- Modify: `backend/config/urls.py`
- Create: `backend/accounts/tests/test_views.py`

- [ ] **Step 1: Write failing tests for auth endpoints**

`backend/accounts/tests/test_views.py`:
```python
import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestRegister:
    def test_register_success(self, api_client):
        data = {
            "student_id": "2024001",
            "username": "2024001",
            "password": "securepass123",
            "password_confirm": "securepass123",
            "department": "Computer Science",
            "enrollment_year": 2024,
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(student_id="2024001").exists()

    def test_register_password_mismatch(self, api_client):
        data = {
            "student_id": "2024001",
            "username": "2024001",
            "password": "securepass123",
            "password_confirm": "different",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_duplicate_student_id(self, api_client, create_user):
        create_user(student_id="2024001")
        data = {
            "student_id": "2024001",
            "username": "2024001_new",
            "password": "securepass123",
            "password_confirm": "securepass123",
        }
        response = api_client.post("/api/auth/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_login_returns_tokens(self, api_client, create_user):
        create_user(student_id="2024001", password="testpass123")
        response = api_client.post("/api/auth/login/", {
            "username": "2024001",
            "password": "testpass123",
        })
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_wrong_password(self, api_client, create_user):
        create_user(student_id="2024001", password="testpass123")
        response = api_client.post("/api/auth/login/", {
            "username": "2024001",
            "password": "wrong",
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestProfile:
    def test_get_profile_authenticated(self, authenticated_client):
        client, user = authenticated_client
        response = client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["student_id"] == user.student_id

    def test_get_profile_unauthenticated(self, api_client):
        response = api_client.get("/api/auth/me/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd backend
pytest accounts/tests/test_views.py -v
```
Expected: FAIL — URLs not configured.

- [ ] **Step 3: Implement serializers**

`backend/accounts/serializers.py`:
```python
from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("student_id", "username", "password", "password_confirm",
                  "department", "enrollment_year")

    def validate(self, data):
        if data["password"] != data.pop("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return data

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "student_id", "username", "department", "enrollment_year",
                  "date_joined")
        read_only_fields = fields
```

- [ ] **Step 4: Implement views**

`backend/accounts/views.py`:
```python
from rest_framework import generics, permissions
from rest_framework.response import Response
from .serializers import RegisterSerializer, UserSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class ProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
```

- [ ] **Step 5: Wire up URLs**

`backend/accounts/urls.py`:
```python
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", views.ProfileView.as_view(), name="profile"),
]
```

`backend/config/urls.py`:
```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
]
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
cd backend
pytest accounts/tests/test_views.py -v
```
Expected: 7 passed.

- [ ] **Step 7: Commit**

```bash
git add accounts/ config/urls.py
git commit -m "feat: add auth API — register, JWT login, profile endpoints"
```

---

## Task 4: Post & Category Models

**Files:**
- Create: `backend/posts/__init__.py`
- Create: `backend/posts/models.py`
- Create: `backend/posts/admin.py`
- Create: `backend/posts/tests/__init__.py`
- Create: `backend/posts/tests/test_models.py`

- [ ] **Step 1: Create posts app**

```bash
cd backend
python manage.py startapp posts
```

Add `"posts"` to `INSTALLED_APPS` in `config/settings.py`.

- [ ] **Step 2: Write failing tests for Post and Category models**

`backend/posts/tests/test_models.py`:
```python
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
        assert post.author == user  # still stored internally
```

- [ ] **Step 3: Run tests to verify they fail**

```bash
cd backend
pytest posts/tests/test_models.py -v
```
Expected: FAIL — models not defined.

- [ ] **Step 4: Implement models**

`backend/posts/models.py`:
```python
from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "categories"
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Post(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts"
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts"
    )
    is_anonymous = models.BooleanField(default=False)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "posts"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Like(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="likes"
    )
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "likes"
        unique_together = ("user", "post")
```

- [ ] **Step 5: Migrate and run tests**

```bash
cd backend
python manage.py makemigrations posts
python manage.py migrate
pytest posts/tests/test_models.py -v
```
Expected: 5 passed.

- [ ] **Step 6: Register in admin**

`backend/posts/admin.py`:
```python
from django.contrib import admin
from .models import Post, Category, Like


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "is_anonymous", "view_count", "created_at")
    list_filter = ("is_anonymous", "category", "created_at")
    search_fields = ("title", "body")


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
```

- [ ] **Step 7: Commit**

```bash
git add posts/ config/settings.py
git commit -m "feat: add Post, Category, Like models with admin registration"
```

---

## Task 5: Post CRUD API

**Files:**
- Create: `backend/posts/serializers.py`
- Create: `backend/posts/views.py`
- Create: `backend/posts/urls.py`
- Modify: `backend/config/urls.py`
- Create: `backend/posts/tests/test_views.py`

- [ ] **Step 1: Write failing tests for Post API**

`backend/posts/tests/test_views.py`:
```python
import pytest
from rest_framework import status
from posts.models import Post, Category


@pytest.mark.django_db
class TestPostList:
    def test_list_posts(self, authenticated_client):
        client, user = authenticated_client
        Post.objects.create(title="Post 1", body="body", author=user)
        Post.objects.create(title="Post 2", body="body", author=user)
        response = client.get("/api/posts/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2

    def test_create_post(self, authenticated_client):
        client, user = authenticated_client
        data = {"title": "New Post", "body": "Hello world"}
        response = client.post("/api/posts/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Post.objects.filter(title="New Post", author=user).exists()

    def test_create_post_unauthenticated(self, api_client):
        response = api_client.post("/api/posts/", {"title": "X", "body": "Y"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestPostDetail:
    def test_get_post(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Test", body="body", author=user)
        response = client.get(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Test"

    def test_anonymous_post_hides_author(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Anon", body="secret", author=user, is_anonymous=True)
        response = client.get(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["author"] is None

    def test_delete_own_post(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Mine", body="body", author=user)
        response = client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_cannot_delete_others_post(self, authenticated_client, create_user):
        client, _ = authenticated_client
        other = create_user(student_id="2024999")
        post = Post.objects.create(title="Theirs", body="body", author=other)
        response = client.delete(f"/api/posts/{post.id}/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestLike:
    def test_toggle_like(self, authenticated_client):
        client, user = authenticated_client
        post = Post.objects.create(title="Likeable", body="body", author=user)
        response = client.post(f"/api/posts/{post.id}/like/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["liked"] is True
        response = client.post(f"/api/posts/{post.id}/like/")
        assert response.data["liked"] is False
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd backend
pytest posts/tests/test_views.py -v
```
Expected: FAIL — URLs not configured.

- [ ] **Step 3: Implement serializers**

`backend/posts/serializers.py`:
```python
from rest_framework import serializers
from accounts.serializers import UserSerializer
from .models import Post, Category, Like


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category",
        write_only=True, required=False, allow_null=True,
    )
    like_count = serializers.IntegerField(read_only=True, default=0)
    is_liked = serializers.BooleanField(read_only=True, default=False)

    class Meta:
        model = Post
        fields = ("id", "title", "body", "author", "category", "category_id",
                  "is_anonymous", "view_count", "like_count", "is_liked",
                  "created_at", "updated_at")
        read_only_fields = ("view_count", "created_at", "updated_at")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if instance.is_anonymous:
            data["author"] = None
        return data
```

- [ ] **Step 4: Implement views**

`backend/posts/views.py`:
```python
from django.db.models import Count, Exists, OuterRef
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Post, Like
from .serializers import PostSerializer


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        qs = Post.objects.select_related("author", "category").annotate(
            like_count=Count("likes"),
        )
        if self.request.user.is_authenticated:
            qs = qs.annotate(
                is_liked=Exists(
                    Like.objects.filter(post=OuterRef("pk"), user=self.request.user)
                ),
            )
        return qs

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if not created:
            like.delete()
        return Response({"liked": created})
```

- [ ] **Step 5: Wire up URLs**

`backend/posts/urls.py`:
```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("", views.PostViewSet, basename="post")

urlpatterns = [
    path("", include(router.urls)),
]
```

Add to `backend/config/urls.py`:
```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/posts/", include("posts.urls")),
]
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
cd backend
pytest posts/tests/test_views.py -v
```
Expected: 8 passed.

- [ ] **Step 7: Run all tests**

```bash
cd backend
pytest -v
```
Expected: All 20 tests pass.

- [ ] **Step 8: Commit**

```bash
git add posts/ config/urls.py
git commit -m "feat: add Post CRUD API with like toggle, anonymous author hiding"
```

---

## Task 6: Vue 3 Frontend Scaffold

**Files:**
- Create: `frontend/` (entire scaffold via Vite)
- Create: `frontend/src/api/client.js`
- Create: `frontend/src/router/index.js`
- Create: `frontend/src/stores/auth.js`
- Create: `frontend/src/App.vue`

- [ ] **Step 1: Scaffold Vue project**

```bash
cd /Users/yunxiang/swe_campus_bbs
npm create vite@latest frontend -- --template vue
cd frontend
npm install
npm install vue-router@4 pinia axios
npm install -D vitest @vue/test-utils jsdom
```

- [ ] **Step 2: Configure Vite for testing**

Add to `frontend/vite.config.js`:
```javascript
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  test: {
    environment: "jsdom",
    globals: true,
  },
  server: {
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
```

- [ ] **Step 3: Create Axios client with JWT interceptors**

`frontend/src/api/client.js`:
```javascript
import axios from "axios";

const client = axios.create({
  baseURL: "/api",
});

client.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem("refresh_token");
      if (refresh) {
        try {
          const { data } = await axios.post("/api/auth/refresh/", { refresh });
          localStorage.setItem("access_token", data.access);
          original.headers.Authorization = `Bearer ${data.access}`;
          return client(original);
        } catch {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export default client;
```

- [ ] **Step 4: Create auth store**

`frontend/src/stores/auth.js`:
```javascript
import { defineStore } from "pinia";
import { ref, computed } from "vue";
import client from "../api/client";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const isAuthenticated = computed(() => !!user.value);

  async function login(username, password) {
    const { data } = await client.post("/auth/login/", { username, password });
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
    await fetchProfile();
  }

  async function fetchProfile() {
    const { data } = await client.get("/auth/me/");
    user.value = data;
  }

  function logout() {
    user.value = null;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  function init() {
    if (localStorage.getItem("access_token")) {
      fetchProfile().catch(logout);
    }
  }

  return { user, isAuthenticated, login, logout, fetchProfile, init };
});
```

- [ ] **Step 5: Create router**

`frontend/src/router/index.js`:
```javascript
import { createRouter, createWebHistory } from "vue-router";

const routes = [
  { path: "/", name: "home", component: () => import("../views/HomeView.vue") },
  { path: "/login", name: "login", component: () => import("../views/LoginView.vue") },
  { path: "/post/:id", name: "post-detail", component: () => import("../views/PostDetailView.vue") },
  { path: "/new", name: "create-post", component: () => import("../views/CreatePostView.vue"), meta: { requiresAuth: true } },
  { path: "/profile/:id?", name: "profile", component: () => import("../views/ProfileView.vue") },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !localStorage.getItem("access_token")) {
    return { name: "login" };
  }
});

export default router;
```

- [ ] **Step 6: Wire up App.vue and main.js**

`frontend/src/main.js`:
```javascript
import { createApp } from "vue";
import { createPinia } from "pinia";
import App from "./App.vue";
import router from "./router";
import { useAuthStore } from "./stores/auth";

const app = createApp(App);
app.use(createPinia());
app.use(router);

const authStore = useAuthStore();
authStore.init();

app.mount("#app");
```

`frontend/src/App.vue`:
```vue
<template>
  <div id="app">
    <NavBar />
    <main class="container">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import NavBar from "./components/NavBar.vue";
</script>

<style>
.container {
  max-width: 768px;
  margin: 0 auto;
  padding: 1rem;
}
</style>
```

- [ ] **Step 7: Create placeholder views and NavBar**

`frontend/src/components/NavBar.vue`:
```vue
<template>
  <nav class="navbar">
    <RouterLink to="/" class="brand">Campus BBS</RouterLink>
    <div class="nav-links">
      <template v-if="auth.isAuthenticated">
        <RouterLink to="/new">New Post</RouterLink>
        <RouterLink :to="`/profile/${auth.user?.id}`">Profile</RouterLink>
        <button @click="auth.logout()">Logout</button>
      </template>
      <RouterLink v-else to="/login">Login</RouterLink>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from "../stores/auth";
const auth = useAuthStore();
</script>

<style scoped>
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 1rem;
  border-bottom: 1px solid #e0e0e0;
}
.brand { font-weight: bold; font-size: 1.2rem; text-decoration: none; color: #333; }
.nav-links { display: flex; gap: 1rem; align-items: center; }
.nav-links a { text-decoration: none; color: #555; }
.nav-links button { background: none; border: 1px solid #ccc; padding: 0.25rem 0.5rem; cursor: pointer; border-radius: 4px; }
</style>
```

`frontend/src/views/HomeView.vue`:
```vue
<template>
  <div>
    <h1>Latest Posts</h1>
    <PostList />
  </div>
</template>

<script setup>
import PostList from "../components/PostList.vue";
</script>
```

`frontend/src/components/PostList.vue`:
```vue
<template>
  <div class="post-list">
    <p v-if="loading">Loading...</p>
    <p v-else-if="posts.length === 0">No posts yet.</p>
    <PostCard v-for="post in posts" :key="post.id" :post="post" />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import client from "../api/client";
import PostCard from "./PostCard.vue";

const posts = ref([]);
const loading = ref(true);

onMounted(async () => {
  try {
    const { data } = await client.get("/posts/");
    posts.value = data.results;
  } finally {
    loading.value = false;
  }
});
</script>
```

`frontend/src/components/PostCard.vue`:
```vue
<template>
  <article class="post-card" @click="$router.push(`/post/${post.id}`)">
    <h3>{{ post.title }}</h3>
    <div class="meta">
      <span>{{ post.author?.username ?? "Anonymous" }}</span>
      <span>{{ formatDate(post.created_at) }}</span>
      <span>{{ post.like_count ?? 0 }} likes</span>
    </div>
  </article>
</template>

<script setup>
defineProps({ post: Object });
function formatDate(iso) {
  return new Date(iso).toLocaleDateString();
}
</script>

<style scoped>
.post-card {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 0.75rem;
  cursor: pointer;
  transition: box-shadow 0.15s;
}
.post-card:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.post-card h3 { margin: 0 0 0.5rem; }
.meta { color: #888; font-size: 0.85rem; display: flex; gap: 1rem; }
</style>
```

`frontend/src/views/LoginView.vue`:
```vue
<template>
  <div class="login">
    <h1>Login</h1>
    <form @submit.prevent="handleLogin">
      <input v-model="form.username" placeholder="Student ID" required />
      <input v-model="form.password" type="password" placeholder="Password" required />
      <p v-if="error" class="error">{{ error }}</p>
      <button type="submit" :disabled="submitting">Login</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();
const form = reactive({ username: "", password: "" });
const error = ref("");
const submitting = ref(false);

async function handleLogin() {
  error.value = "";
  submitting.value = true;
  try {
    await auth.login(form.username, form.password);
    router.push("/");
  } catch {
    error.value = "Invalid student ID or password.";
  } finally {
    submitting.value = false;
  }
}
</script>

<style scoped>
.login { max-width: 360px; margin: 2rem auto; }
form { display: flex; flex-direction: column; gap: 0.75rem; }
input { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; }
button { padding: 0.5rem; background: #333; color: #fff; border: none; border-radius: 4px; cursor: pointer; }
button:disabled { opacity: 0.6; }
.error { color: red; margin: 0; }
</style>
```

`frontend/src/views/PostDetailView.vue`:
```vue
<template>
  <div v-if="post">
    <h1>{{ post.title }}</h1>
    <div class="meta">
      <span>{{ post.author?.username ?? "Anonymous" }}</span>
      <span>{{ new Date(post.created_at).toLocaleString() }}</span>
    </div>
    <p>{{ post.body }}</p>
  </div>
  <p v-else>Loading...</p>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import client from "../api/client";

const route = useRoute();
const post = ref(null);

onMounted(async () => {
  const { data } = await client.get(`/posts/${route.params.id}/`);
  post.value = data;
});
</script>

<style scoped>
.meta { color: #888; font-size: 0.85rem; display: flex; gap: 1rem; margin-bottom: 1rem; }
</style>
```

`frontend/src/views/CreatePostView.vue`:
```vue
<template>
  <div class="create-post">
    <h1>New Post</h1>
    <form @submit.prevent="handleSubmit">
      <input v-model="form.title" placeholder="Title" required />
      <textarea v-model="form.body" placeholder="Write your post..." rows="8" required></textarea>
      <label class="anon-toggle">
        <input type="checkbox" v-model="form.is_anonymous" />
        Post Anonymously
      </label>
      <button type="submit" :disabled="submitting">Publish</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import client from "../api/client";

const router = useRouter();
const form = reactive({ title: "", body: "", is_anonymous: false });
const submitting = ref(false);

async function handleSubmit() {
  submitting.value = true;
  try {
    const { data } = await client.post("/posts/", form);
    router.push(`/post/${data.id}`);
  } finally {
    submitting.value = false;
  }
}
</script>

<style scoped>
.create-post { max-width: 600px; margin: 1rem auto; }
form { display: flex; flex-direction: column; gap: 0.75rem; }
input, textarea { padding: 0.5rem; border: 1px solid #ccc; border-radius: 4px; }
.anon-toggle { display: flex; align-items: center; gap: 0.5rem; }
button { padding: 0.5rem; background: #333; color: #fff; border: none; border-radius: 4px; cursor: pointer; }
</style>
```

`frontend/src/views/ProfileView.vue`:
```vue
<template>
  <div v-if="profile">
    <h1>{{ profile.username }}</h1>
    <p>Department: {{ profile.department }}</p>
    <p>Enrolled: {{ profile.enrollment_year }}</p>
  </div>
  <p v-else>Loading...</p>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const profile = ref(null);

onMounted(() => {
  profile.value = auth.user;
});
</script>
```

- [ ] **Step 8: Verify frontend starts**

```bash
cd frontend
npm run dev
```
Expected: Vite dev server at http://localhost:5173, no compilation errors.

- [ ] **Step 9: Commit**

```bash
git add frontend/
git commit -m "feat: scaffold Vue 3 SPA with auth store, router, post views, JWT interceptors"
```

---

## Task 7: End-to-End Smoke Test

**Files:** None new — manual verification.

- [ ] **Step 1: Start backend**

```bash
cd backend
python manage.py createsuperuser --username admin --email admin@test.com
python manage.py runserver
```

- [ ] **Step 2: Seed test data via admin**

Open http://localhost:8000/admin/, create a test user and a couple of posts.

- [ ] **Step 3: Start frontend and verify**

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 and verify:
- Home page shows posts
- Login works with test credentials
- Create post works (with and without anonymous toggle)
- Post detail page loads correctly
- NavBar updates after login/logout

- [ ] **Step 4: Run full backend test suite**

```bash
cd backend
pytest -v --tb=short
```
Expected: All 20 tests pass.

- [ ] **Step 5: Commit any fixes**

```bash
git add -A
git commit -m "chore: complete foundation smoke test, fix any issues"
```
