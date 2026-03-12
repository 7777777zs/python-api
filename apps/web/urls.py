from django.urls import path

from .views import AppView

urlpatterns = [
    path("", AppView.as_view(), name="home"),
    path("posts/<slug:slug>/", AppView.as_view(), name="post-detail"),
]
