from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.posts.models import Category, Post, Tag
from apps.users.models import CustomUser


class PostViewSetTest(APITestCase):
    def setUp(self):
        self.author = CustomUser.objects.create_user(
            username="author", password="testpass123"
        )
        self.other_user = CustomUser.objects.create_user(
            username="other", password="testpass123"
        )
        self.category = Category.objects.create(name="Tech", slug="tech")
        self.tag = Tag.objects.create(name="Python", slug="python")
        self.published_post = Post.objects.create(
            title="Published Post",
            slug="published-post",
            author=self.author,
            content="Published content.",
            status=Post.Status.PUBLISHED,
            category=self.category,
        )
        self.published_post.tags.add(self.tag)
        self.draft_post = Post.objects.create(
            title="Draft Post",
            slug="draft-post",
            author=self.author,
            content="Draft content.",
            status=Post.Status.DRAFT,
        )

    def _auth(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_list_posts_unauthenticated_only_published(self):
        url = reverse("post-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "published-post")

    def test_list_posts_author_sees_own_drafts(self):
        self._auth(self.author)
        url = reverse("post-list")
        response = self.client.get(url)
        self.assertEqual(response.data["count"], 2)

    def test_list_posts_other_user_no_drafts(self):
        self._auth(self.other_user)
        url = reverse("post-list")
        response = self.client.get(url)
        self.assertEqual(response.data["count"], 1)

    def test_create_post_authenticated(self):
        self._auth(self.author)
        url = reverse("post-list")
        data = {
            "title": "New Post",
            "content": "New content.",
            "status": "published",
            "category": self.category.pk,
            "tags": [self.tag.pk],
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 3)

    def test_create_post_unauthenticated(self):
        url = reverse("post-list")
        data = {"title": "Fail", "content": "Content."}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_own_post(self):
        self._auth(self.author)
        url = reverse("post-detail", kwargs={"slug": "published-post"})
        response = self.client.patch(url, {"title": "Updated Title"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_other_users_post(self):
        self._auth(self.other_user)
        url = reverse("post-detail", kwargs={"slug": "published-post"})
        response = self.client.patch(url, {"title": "Hacked"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_post(self):
        self._auth(self.author)
        url = reverse("post-detail", kwargs={"slug": "draft-post"})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_other_users_post(self):
        self._auth(self.other_user)
        url = reverse("post-detail", kwargs={"slug": "published-post"})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_filter_by_category(self):
        url = reverse("post-list")
        response = self.client.get(url, {"category": "tech"})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "published-post")

    def test_filter_by_tag(self):
        url = reverse("post-list")
        response = self.client.get(url, {"tag": "python"})
        self.assertEqual(response.data["count"], 1)

    def test_search_posts(self):
        url = reverse("post-list")
        response = self.client.get(url, {"search": "Published"})
        self.assertEqual(response.data["count"], 1)

    def test_pagination(self):
        url = reverse("post-list")
        response = self.client.get(url)
        self.assertIn("count", response.data)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)


class CategoryViewSetTest(APITestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username="testuser", password="testpass123"
        )
        Category.objects.create(name="Tech", slug="tech")

    def test_list_categories(self):
        url = reverse("category-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_category_authenticated(self):
        token = RefreshToken.for_user(self.user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        url = reverse("category-list")
        response = self.client.post(url, {"name": "Science"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_category_unauthenticated(self):
        url = reverse("category-list")
        response = self.client.post(url, {"name": "Science"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TagViewSetTest(APITestCase):
    def test_list_tags(self):
        Tag.objects.create(name="Python", slug="python")
        url = reverse("tag-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
