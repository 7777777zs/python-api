from django.test import TestCase

from apps.users.models import CustomUser


class CustomUserModelTest(TestCase):
    def test_create_user(self):
        user = CustomUser.objects.create_user(
            username="testuser", password="testpass123", bio="A test bio"
        )
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.bio, "A test bio")
        self.assertTrue(user.check_password("testpass123"))

    def test_str_returns_username(self):
        user = CustomUser.objects.create_user(username="testuser", password="testpass123")
        self.assertEqual(str(user), "testuser")

    def test_default_fields_are_blank(self):
        user = CustomUser.objects.create_user(username="testuser", password="testpass123")
        self.assertEqual(user.bio, "")
        self.assertEqual(user.avatar_url, "")
        self.assertEqual(user.website, "")
