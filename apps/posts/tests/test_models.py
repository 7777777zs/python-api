from django.test import TestCase

from apps.posts.models import Category, Post, Tag
from apps.users.models import CustomUser


class CategoryModelTest(TestCase):
    def test_slug_auto_generated(self):
        category = Category.objects.create(name="Web Development")
        self.assertEqual(category.slug, "web-development")

    def test_str_returns_name(self):
        category = Category.objects.create(name="Python", slug="python")
        self.assertEqual(str(category), "Python")


class TagModelTest(TestCase):
    def test_slug_auto_generated(self):
        tag = Tag.objects.create(name="Django REST")
        self.assertEqual(tag.slug, "django-rest")

    def test_str_returns_name(self):
        tag = Tag.objects.create(name="API", slug="api")
        self.assertEqual(str(tag), "API")


class PostModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username="author", password="testpass123"
        )
        self.category = Category.objects.create(name="Tech", slug="tech")

    def test_slug_auto_generated(self):
        post = Post.objects.create(
            title="My First Post",
            author=self.user,
            content="Post content here.",
        )
        self.assertEqual(post.slug, "my-first-post")

    def test_default_status_is_draft(self):
        post = Post.objects.create(
            title="Draft Post",
            slug="draft-post",
            author=self.user,
            content="Content.",
        )
        self.assertEqual(post.status, Post.Status.DRAFT)

    def test_str_returns_title(self):
        post = Post.objects.create(
            title="Test Post",
            slug="test-post",
            author=self.user,
            content="Content.",
        )
        self.assertEqual(str(post), "Test Post")

    def test_category_set_null_on_delete(self):
        post = Post.objects.create(
            title="Categorized",
            slug="categorized",
            author=self.user,
            content="Content.",
            category=self.category,
        )
        self.category.delete()
        post.refresh_from_db()
        self.assertIsNone(post.category)

    def test_many_to_many_tags(self):
        tag1 = Tag.objects.create(name="Python", slug="python")
        tag2 = Tag.objects.create(name="Django", slug="django")
        post = Post.objects.create(
            title="Tagged Post",
            slug="tagged-post",
            author=self.user,
            content="Content.",
        )
        post.tags.add(tag1, tag2)
        self.assertEqual(post.tags.count(), 2)
