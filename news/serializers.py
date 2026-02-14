from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.serializers import Serializer
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Article, Category, Comment, Bookmark, Reaction, validate_image_exception, validate_image_size, \
    validate_file_size, validate_file_exception


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    avatar = serializers.ImageField(required=False)

    class Meta:
        model = User
        fields = ['id', 'full_name', 'email', 'role',
                  'username', 'password', 'avatar', 'bio']

    def create(self, validated_data):
        # جدا کردن پسورد چون باید با set_password ذخیره بشه
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class CategorySerializer(serializers.ModelSerializer):
    owner_name = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "is_active",  "owner_name"]

    def get_owner_name(self, obj):
        # نمایش نام کامل یا username مالک
        return obj.owner.full_name if obj.owner.full_name else obj.owner.username

class ArticleSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    author_name = serializers.SerializerMethodField()
    class Meta:
        model = Article
        fields = ["id", "category_name","slug", "title", "body",  "hero_image","extra_file",
                  "status","summary" , "author_name"  ]
        read_only_fields = ["author"]

    def validate_image(self, value):
        validate_image_exception()
        validate_image_size()
        validate_file_size()
        validate_file_exception()
        return value


    def get_category_name(self, obj):
        return obj.category.name if obj.category else None

    def get_author_name(self, obj):
        return obj.author.full_name if obj.author else None

class CommentSerializer(serializers.ModelSerializer):
    # user_name = serializers.SerializerMethodField()
    user_name = serializers.CharField(source="user.username", read_only=True)
    article_name = serializers.CharField(source="article.title", read_only=True)
    # article_name = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id',"user_name", 'body', 'created_at',  'article', "is_active", "article_name","user"]

    def get_user_name(self, obj):
        if obj.user and obj.user.get_full_name():
            return obj.user.get_full_name()
        return obj.user.username if obj.user else "Unknown"

class ReactionSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    article_name = serializers.SerializerMethodField()

    class Meta:
        model = Reaction
        fields = ['id', 'name', 'article_name', 'article', 'kind', 'user']
        read_only_fields = ['user']  # 👈 این مهمه

    def get_name(self, obj):
        return obj.user.full_name if obj.user and (obj.user.full_name or obj.user.username) else None

    def get_article_name(self, obj):
        return obj.article.title if obj.article and obj.article.title else "Unknown"

class BookmarkSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    article_name = serializers.ReadOnlyField(source='article.title')

    class Meta:
        model = Bookmark
        fields = ['id', 'user', 'user_name', 'article_name', 'article']
        read_only_fields = ['user']

    def get_user_name(self, obj):
        if obj.user and obj.user.get_full_name():
            return obj.user.get_full_name()
        return obj.user.username if obj.user else "Unknown"

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

