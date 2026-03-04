from django.db import models
from django.db.models import Count
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .filters import PostFilter
from .models import Category, Post, Tag
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    CategorySerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.annotate(posts_count=Count("posts")).order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = "slug"


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = "slug"


class PostViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    lookup_field = "slug"
    filterset_class = PostFilter
    search_fields = ["title", "content"]
    ordering_fields = ["created_at", "published_at", "title"]

    def get_queryset(self):
        qs = Post.objects.select_related("author", "category").prefetch_related(
            "tags", "comments"
        )
        if self.action == "list":
            qs = qs.annotate(comment_count=Count("comments"))
        if self.request.user.is_authenticated:
            return qs.filter(
                models.Q(status=Post.Status.PUBLISHED)
                | models.Q(author=self.request.user)
            ).order_by("-created_at")
        return qs.filter(status=Post.Status.PUBLISHED).order_by("-created_at")

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        if self.action in ("create", "update", "partial_update"):
            return PostWriteSerializer
        return PostDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
