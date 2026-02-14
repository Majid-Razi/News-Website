from django.contrib import admin
from django.conf import settings
from django.urls import path, include
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView
)
from .views import (
    RegisterView, LoginView, LogoutView,
    UserViewSet, CategoryViewSet, ArticleViewSet,
    DashboardView, ReactionViewSet, BookmarkViewSet, RefreshTokenView, CommentViewSet,
ArticleSearchView
)

router = DefaultRouter()

urlpatterns = router.urls + [
    #Token
    path("refresh/", RefreshTokenView.as_view(), name = "jwt-refresh"),
    # Auth
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # User
    path("users/", UserViewSet.as_view({"get":"list"}), name="users"),
    path("users/create/", UserViewSet.as_view({"post":"create"}), name="create-user"),
    path("users/<int:pk>/delete/", UserViewSet.as_view({"delete": "destroy"}), name="delete-user"),
    path("users/<int:pk>/edit/", UserViewSet.as_view({"put":"update"}), name="profile-edit"),

    # Category
    path("category/", CategoryViewSet.as_view({"get":"list"}), name = "categories"),
    path("category/create/", CategoryViewSet.as_view({"post": "create"})),
    path("category/<int:pk>/", CategoryViewSet.as_view({"get": "retrieve"})),
    path("category/<int:pk>/update/", CategoryViewSet.as_view({"put": "update"})),
    path("category/<int:pk>/delete/", CategoryViewSet.as_view({"delete": "destroy"})),


    # Article
    path("article/", ArticleViewSet.as_view({"get": "list"}), name="articles"),
    path("article/create/", ArticleViewSet.as_view({"post": "create"}), name="create-article"),
    path("article/<int:pk>/update/", ArticleViewSet.as_view({"put": "update"}), name="update-article"),
    path("article/<int:pk>/", ArticleViewSet.as_view({"get": "retrieve"}), name="detail-article"),
    path("article/<int:pk>/delete/", ArticleViewSet.as_view({"delete": "destroy"}), name="delete-article"),

    # Bookmark
    path("bookmark/", BookmarkViewSet.as_view({"get": "list"}), name="bookmarks"),
    path("bookmark/create/",BookmarkViewSet.as_view({"post": "create"}) , name="bookmark-create"),
    path("bookmark/<int:pk>/update/", BookmarkViewSet.as_view({"put": "update"}) , name="bookmark-update"),
    path("bookmark/<int:pk>/", BookmarkViewSet.as_view({"get": "retrieve"}), name="detail-bookmark"),
    path("bookmark/<int:pk>/delete/",BookmarkViewSet.as_view({"delete": "destroy"}), name="bookmark-destroy"),

    #Reaction
    path("reaction/",ReactionViewSet.as_view({"get": "list"}), name="reactions"),
    path("reaction/create/",ReactionViewSet.as_view({"post": "create"}) , name="reaction-create"),
    path("reaction/<int:pk>/delete/",ReactionViewSet.as_view({"delete": "destroy"}), name="reaction-destroy"),
    path("reaction/<int:pk>", ReactionViewSet.as_view({"get": "retrieve"}), name="reaction-update"),
    path("reaction/<int:pk>/update/", ReactionViewSet.as_view({"put": "update"}), name="reaction-update"),

    # Dashboard
    path("dashboard/", DashboardView.as_view({"get": "list"}), name="dashboard"),

    path("comment/", CommentViewSet.as_view({"get": "list"}), name="comments"),
    path("comment/create/", CommentViewSet.as_view({"post": "create"}), name="comment-create"),
    path("comment/<int:pk>/delete/", CommentViewSet.as_view({"delete": "destroy"}), name="comment-destroy"),
    path("comment/<int:pk>/", CommentViewSet.as_view({"get": "retrieve"}), name="comment-update"),
    path("comment/<int:pk>/update/", CommentViewSet.as_view({"put": "update"}), name="comment-update"),

    path("article/search/", ArticleSearchView.as_view(), name="article-search"),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
