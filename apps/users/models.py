from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    bio = models.TextField(max_length=500, blank=True)
    avatar_url = models.URLField(blank=True)
    website = models.URLField(blank=True)

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return self.username
