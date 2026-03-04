from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.comments.models import Comment
from apps.posts.models import Post
from apps.users.models import CustomUser


class CommentViewSetTest(APITestCase):
    def setUp(self):
        self.author = CustomUser.objects.create_user(
            username="author", password="testpass123"
        )
        self.other_user = CustomUser.objects.create_user(
            username="other", password="testpass123"
        )
        self.post = Post.objects.create(
            title="Test Post",
            slug="test-post",
            author=self.author,
            content="Content.",
            status=Post.Status.PUBLISHED,
        )
        self.comment = Comment.objects.create(
            post=self.post, author=self.author, content="Author comment"
        )

    def _auth(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def _list_url(self):
        return reverse("post-comments-list", kwargs={"post_slug": self.post.slug})

    def _detail_url(self, pk):
        return reverse(
            "post-comments-detail",
            kwargs={"post_slug": self.post.slug, "pk": pk},
        )

    def test_list_comments(self):
        response = self.client.get(self._list_url())
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_create_comment_authenticated(self):
        self._auth(self.other_user)
        response = self.client.post(
            self._list_url(), {"content": "Nice post!"}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 2)

    def test_create_comment_unauthenticated(self):
        response = self.client.post(
            self._list_url(), {"content": "Anonymous comment"}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_own_comment(self):
        self._auth(self.author)
        response = self.client.patch(
            self._detail_url(self.comment.pk), {"content": "Updated"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_other_users_comment(self):
        self._auth(self.other_user)
        response = self.client.patch(
            self._detail_url(self.comment.pk), {"content": "Hacked"}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_comment(self):
        self._auth(self.author)
        response = self.client.delete(self._detail_url(self.comment.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_other_users_comment(self):
        self._auth(self.other_user)
        response = self.client.delete(self._detail_url(self.comment.pk))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
