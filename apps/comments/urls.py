from django.urls import path

from .views import CommentViewSet

urlpatterns = [
    path(
        "posts/<slug:post_slug>/comments/",
        CommentViewSet.as_view({"get": "list", "post": "create"}),
        name="post-comments-list",
    ),
    path(
        "posts/<slug:post_slug>/comments/<int:pk>/",
        CommentViewSet.as_view(
            {
                "get": "retrieve",
                "put": "update",
                "patch": "partial_update",
                "delete": "destroy",
            }
        ),
        name="post-comments-detail",
    ),
]
