import os

from rest_framework.permissions import (BasePermission, SAFE_METHODS,)
from rest_framework.exceptions import PermissionDenied

from news.models import Article, User, Comment, Category, Reaction, Bookmark

#Pemission
class RolePermission(BasePermission):
    def __init__(self, allowed_roles=None, owner_only=False):
        super().__init__()
        self.allowed_roles = [r.upper() for r in allowed_roles] if allowed_roles else []
        self.owner_only = owner_only

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        if not request.user or not request.user.is_authenticated:
            return False

        role = str(getattr(request.user, "role", "")).upper()

        # User و Category فقط Admin می‌تواند create/update/delete کند
        if view.__class__.__name__ in ["UserViewSet", "CategoryViewSet"] and view.action in ["create", "update", "destroy"]:
            return role == "ADMIN" or request.user.is_staff or request.user.is_superuser

        # Reaction و Bookmark کافیست کاربر لاگین باشد
        if view.__class__.__name__ in ["ReactionViewSet", "BookmarkViewSet"]:
            return True

        # Article فقط ADMIN و AUTHOR می‌توانند ایجاد کنند
        if view.__class__.__name__ == "ArticleViewSet" and view.action == "create":
            return role in ["ADMIN", "AUTHOR"]

        return True

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        role = str(getattr(request.user, "role", "")).upper()

        # User: خودش یا Admin
        if view.__class__.__name__ == "UserViewSet":
            if obj.id == request.user.id:
                return True
            if role == "ADMIN" or request.user.is_staff or request.user.is_superuser:
                if view.action in ["update", "destroy"] and getattr(obj, "role", "").upper() == "ADMIN" and obj.id != request.user.id:
                    raise PermissionDenied("Admins cannot manage other admins.")
                return True
            return False

        # Category: فقط Admin یا مالک
        if view.__class__.__name__ == "CategoryViewSet":
            return role == "ADMIN" or obj.owner == request.user

        # Article: فقط نویسنده یا Admin
        if view.__class__.__name__ == "ArticleViewSet":
            return obj.author == request.user or role == "ADMIN"

        # Reaction و Bookmark: فقط صاحب شیء
        if view.__class__.__name__ in ["ReactionViewSet", "BookmarkViewSet"]:
            return obj.user == request.user

        # Comment: فقط نویسنده یا Admin
        if view.__class__.__name__ == "CommentViewSet":
            return obj.user == request.user or role == "ADMIN"

        return False
