from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    CommentViewSet,
    DocumentViewSet,
    LogoutView,
    NotificationViewSet,
    ProjectViewSet,
    RegisterView,
    TaskViewSet,
    TimelineViewSet,
)

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="projects")
router.register("tasks", TaskViewSet, basename="tasks")
router.register("documents", DocumentViewSet, basename="documents")
router.register("comments", CommentViewSet, basename="comments")
router.register("notifications", NotificationViewSet, basename="notifications")
router.register("timeline", TimelineViewSet, basename="timeline")
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="login"),
    path("logout/", LogoutView, name="logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
