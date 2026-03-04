from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from apps.posts.models import Post

from .models import Comment
from .permissions import IsAuthorOrReadOnly
from .serializers import CommentSerializer


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(
            post__slug=self.kwargs["post_slug"]
        ).select_related("author")

    def perform_create(self, serializer):
        post = get_object_or_404(Post, slug=self.kwargs["post_slug"])
        serializer.save(author=self.request.user, post=post)
