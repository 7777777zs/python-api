from django.test import TestCase

from apps.comments.models import Comment
from apps.posts.models import Post
from apps.users.models import CustomUser


class CommentModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username="testuser", password="testpass123"
        )
        self.post = Post.objects.create(
            title="Test Post",
            slug="test-post",
            author=self.user,
            content="Content.",
        )

    def test_create_comment(self):
        comment = Comment.objects.create(
            post=self.post, author=self.user, content="Great post!"
        )
        self.assertEqual(comment.post, self.post)
        self.assertEqual(comment.author, self.user)

    def test_str_representation(self):
        comment = Comment.objects.create(
            post=self.post, author=self.user, content="Nice!"
        )
        self.assertEqual(str(comment), f"Comment by {self.user} on {self.post}")

    def test_cascade_delete_with_post(self):
        Comment.objects.create(
            post=self.post, author=self.user, content="Will be deleted"
        )
        self.post.delete()
        self.assertEqual(Comment.objects.count(), 0)
