#Python
import json
import os
from datetime import datetime, timedelta

#Django
from django.http import JsonResponse, FileResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate
from axes.models import AccessAttempt




#rest_framework
from rest_framework import generics, status
from rest_framework.generics import CreateAPIView, UpdateAPIView
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import (IsAuthenticated, BasePermission, AllowAny,
                                        SAFE_METHODS, IsAdminUser)
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from NewsManager import settings
#Files
from news.models import Article,  Category, Comment, Reaction, Bookmark, User
from news.serializers import (UserSerializer, ArticleSerializer,
                              CommentSerializer, LoginSerializer,
                              CategorySerializer, ReactionSerializer,
                              BookmarkSerializer)
from news.permissions import RolePermission


#APIs
class RegisterView(CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data =request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()
        # password = serializer.validated_data.get("password")
        # user.set_password(password)
        # user.save()

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)


        response = Response({
            "message": "Login is success and you login.",
            "access": access_token,
            "refresh": str(refresh),
            "user": UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)

        # ست کردن کوکی
        data = {
            "access": access,
            "refresh": refresh_token,
        }

        response.set_cookie(
            key="access_token",
            value=access,
            httponly=True,
            secure=True,
            samesite="None",
            max_age=60 * 20, )

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,
            samesite="None",
            max_age=20 * 24 * 60 * 60, )

        return response


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data.get('username')
        password = serializer.validated_data.get("password")

        user = authenticate(request,username=username, password=password)

        attempts = AccessAttempt.objects.filter(username=username).order_by('-attempt_time')
        if attempts.exists():
            last_attempt = attempts.first()
            if last_attempt.failures_since_start >= 3:
                locked_time = last_attempt.attempt_time + timedelta(minutes=5)
                remaining = (locked_time - timezone.now()).total_seconds() // 60  # فقط دقیقه
                if timezone.now() < locked_time:
                    return Response(
                        {"detail": f"Your Account is locked. Try again {int(remaining)+1} minuets later."},
                        status=status.HTTP_403_FORBIDDEN
                    )
                else:
                    # بعد از ۵ دقیقه، شمارنده را ریست کن
                    last_attempt.failures_since_start = 0
                    last_attempt.save()
        if not user:
            raise ValidationError("Invalid credentials")


        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)
        refresh_token = str(refresh)
        response = Response(
            {"refresh": str(refresh),
            "access": access,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
            }
             }, status.HTTP_200_OK)

        data = {
            "access": access,
            "refresh": refresh_token,
        }

        response.set_cookie(
                key="access_token",
                value=access,
                httponly=True,
                secure=True,
                samesite="None",
                max_age=60 * 20, )

        response.set_cookie(
                key="refresh_token",
                value=refresh_token,
                httponly=True,
                secure=True,
                samesite="None",
                max_age=20 * 24 * 60 * 60, )

        return response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.COOKIES.get("refresh_token") or request.data.get("refresh_token")
            token = RefreshToken(refresh_token)
            token.blacklist()

            response = Response({"message": "Successfully logged out!"}, status=status.HTTP_200_OK)
            response.delete_cookie("access_token")
            response.delete_cookie("refresh_token")
            return response


        except Exception:
            return Response({"error": "Invalid or expire token."}, status=status.HTTP_400_BAD_REQUEST)

class RefreshTokenView(TokenRefreshView):
    permission_classes = [AllowAny]
    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")

        #if not found refresh_token
        if not refresh_token:
            return Response({"detail": "No refresh token provided"}, status=status.HTTP_400_BAD_REQUEST)
            # اینجا باید منطق صدور access جدید باشه
        try:
            refresh =RefreshToken(refresh_token)
            access_token = str(refresh.access_token)
            response = Response({"access": access_token}, status=status.HTTP_200_OK)
            response.set_cookie(key="access_token",
                            value=access_token,
                            httponly=True,
                            secure=True,
                            samesite="None")
            return response
        except InvalidToken:
            return  Response({"error": "Invalid Token"}, status=status.HTTP_401_UNAUTHORIZED)

class DashboardView(ModelViewSet):
    serializer_class = ArticleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # فقط مقالاتی که نویسنده‌شون کاربر لاگین شده است
        return Article.objects.filter(author=self.request.user)

    def perform_create(self, serializer):
        # هنگام ایجاد مقاله، نویسنده همان کاربر لاگین شده باشد
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        # فقط نویسنده‌ی مقاله می‌تواند آن را ویرایش کند
        if serializer.instance.author == self.request.user:
            serializer.save()
        else:
            raise PermissionDenied("You can't update this article.")

    def perform_destroy(self, instance):
        # فقط نویسنده‌ی مقاله می‌تواند آن را حذف کند
        if instance.author == self.request.user:
            instance.delete()
        else:
            raise PermissionDenied("You are not allowed to delete this article.")

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [RolePermission]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class ArticleViewSet(ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    permission_classes = [RolePermission]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        serializer.save()

    def destroy(self, request, *args, **kwargs):
        article = self.get_object()
        article.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def retrieve(self, request, *args, **kwargs):
        article = self.get_object()
        serializer = self.get_serializer(article)

        reaction_count = Reaction.objects.filter(article=article).count()
        reactions_detail = Reaction.objects.filter(article=article).values("user__username", "kind")

        comments = Comment.objects.filter (article = article)
        comments_serializer = CommentSerializer(comments , many=True)

        data = serializer.data
        data['reaction_count'] = reaction_count
        data['reactions_detail'] = list(reactions_detail)
        data['comments'] = comments_serializer.data

        return Response(data, status=status.HTTP_200_OK)

class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # فقط Adminها می‌توانند دیگران را تغییر دهند؛ هر کاربر خودش می‌تواند اطلاعات خودش را ویرایش کند
    permission_classes = [RolePermission]

    def get_queryset(self):
        user = self.request.user
        # اگر Admin است همه کاربران را می‌بیند، در غیر این صورت فقط خودش
        if getattr(user, "role", "").upper() == "ADMIN":
            return User.objects.all()
        return User.objects.filter(id=user.id)

    def perform_create(self, serializer):
        # فقط Admin اجازه ایجاد کاربر جدید دارد
        user = serializer.save()
        password = serializer.validated_data.get("password")
        if password:
            user.set_password(password)
            user.save(update_fields=["password"])

    def perform_update(self, serializer):
        user_instance = serializer.instance
        current_user = self.request.user

        # جلوگیری از تغییر Admin توسط Admin دیگر
        if getattr(user_instance, "role", "").upper() == "ADMIN" and user_instance.id != current_user.id:
            if getattr(current_user, "role", "").upper() == "ADMIN":
                raise PermissionDenied("Admins cannot update other admins.")

        # ذخیره و تنظیم رمز عبور در صورت وجود
        user = serializer.save()
        password = serializer.validated_data.get("password")
        if password:
            user.set_password(password)
            user.save(update_fields=["password"])

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if(hasattr(request.user, "role") and request.user.role.upper() == "ADMIN") \
            or instance.id == request.user.id:
                if ( instance.role.upper() == "ADMIN" and
                        instance.id != request.user.id and request.user.role.upper() == "ADMIN" ):
                    raise PermissionDenied("Admins cannot delete other admins.")
                instance.delete()
                return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            raise PermissionDenied("You are not allowed to delete users.")

class CommentViewSet(ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [RolePermission]

    def get_queryset(self):
        article_id = self.request.query_params.get("article_id")
        if article_id:
            return Comment.objects.filter(article_id=article_id)
        return Comment.objects.all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        article = serializer.validated_data['article']

        if Comment.objects.filter(user=request.user, article=article).exists():
            return Response(
                {"detail": "You have already comment this article."},
                status=status.HTTP_400_BAD_REQUEST
            )

        comment = serializer.save(user=self.request.user)

        output_serializer = self.get_serializer(comment)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

class ReactionViewSet(ModelViewSet):
    serializer_class = ReactionSerializer
    permission_classes = [RolePermission]

    def get_queryset(self):
        return Reaction.objects.select_related("user", "article")

    def perform_create(self, serializer):
        if not self.request.user.is_active:
            raise PermissionDenied("Inactive users cannot react.")
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        if not request.user.is_active:
            raise PermissionDenied("Inactive users cannot react.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # 👈 اول باید این اجرا شود

        article = serializer.validated_data['article']  # 👈 بعد از is_valid

        if Reaction.objects.filter(user=request.user, article=article).exists():
            return Response(
                {"detail": "You have already reacted to this article."},
                status=status.HTTP_400_BAD_REQUEST
            )

        reaction = serializer.save(user=request.user)
        output_serializer = self.get_serializer(reaction)

        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        reaction = self.get_object()
        if reaction.user != request.user:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        reaction = self.get_object()
        if reaction.user != request.user:
            return Response({"detail":"Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

class BookmarkViewSet(ModelViewSet):
    serializer_class = BookmarkSerializer
    permission_classes = [RolePermission]

    def get_queryset(self):
        # return Bookmark.objects.filter(user=self.request.user)
        return Bookmark.objects.all()


    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        article = serializer.validated_data['article']

        if Bookmark.objects.filter(user=request.user, article=article).exists():
            return Response(
                {"detail": "You have already bookmarked this article."},
                status=status.HTTP_400_BAD_REQUEST
            )

        bookmark = serializer.save(user = self.request.user)


        output_serializer = self.get_serializer(bookmark)
        return Response(output_serializer.data, status= status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        bookmark = self.get_object()
        if bookmark.user != request.user:
            return Response({"detail":"Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        bookmark = self.get_object()
        if bookmark.user != request.user:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)

class ArticleSearchView(ListAPIView):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    permission_classes = [AllowAny]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["title", "body", "summary", "category__name", "author__username"]
    ordering_fields = ["created_at", "views"]