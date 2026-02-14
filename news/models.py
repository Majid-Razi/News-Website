import os
import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
from rest_framework.exceptions import ValidationError
from taggit.managers import TaggableManager
from PIL import Image


#Validators image
def validate_image_exception(value):
    validate_exceptions = ["jpg", "jpeg", "png","webp" ]
    ext = value.name.lower().split(".")[-1]
    if f"{ext}" not in validate_exceptions:
        raise ValidationError("Unsupported files exception.")

def validate_image_size(value):
    limit = 2*1024*1024
    if value.size > limit:
        raise ValidationError("File Is too lon.size should not exceed 2MB.")

def uuid_profile(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{instance.username}.{ext}"
    return os.path.join("avatars/", filename)

#Validators files
def validate_file_exception(value):
    validate_exceptions = ["jpg", "jpeg", "png","webp", "mp4", "mkv", "mov", "avi",
                     "pdf", "docx", "txt", "pptx"]
    ext = value.name.lower().split(".")[-1]
    if f"{ext}" not in validate_exceptions:
        raise ValidationError("Unsupported files type.")

def validate_file_size(value):
    limit = 50*1024*1024
    if value.size > limit:
        raise ValidationError("File Is too lon.size should not exceed 50MB.")

def uuid_func(instance, filename):
    ext = filename.split(".")[-1].lower()
    unique_name = f"{uuid.uuid4().hex[:12]}.{ext}"

    if ext in ["jpg", "jpeg", "png", "webp"]:
        return os.path.join('articles/files/images/', unique_name)
    elif ext in ["mp4", "mkv", "mov", "avi"]:
        # unique_name = f"{instance.title}-{uuid.uuid4().hex[:12]}.{ext}"
        return os.path.join('articles/files/videos/', unique_name)
    elif ext in ["pdf", "docx", "txt", "pptx"]:
        return os.path.join('articles/files/documents/', unique_name)


#Moldels
class User(AbstractUser):
    ROLE_CHOICES = [
        ("AUTHOR", 'author'),
        ("USER", 'user'),
        ("ADMIN", 'admin'),
    ]
    username = models.CharField(max_length=100, unique=True)
    full_name = models.CharField(max_length=100, null=True)
    avatar = models.ImageField(upload_to=uuid_profile,
                               validators=[validate_image_size, validate_image_exception],
                               blank=True, null=True)
    role =models.CharField(max_length=10, choices=ROLE_CHOICES, default="USER")
    bio = models.TextField(blank=True)
    first_name = None
    last_name = None

    def __str__(self):
        name = self.full_name if self.full_name else self.username
        return f"{name} ({self.role})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # اول ذخیره کن

        if self.avatar:  # اگر تصویر وجود داشت
            img = Image.open(self.avatar.path)

            # اگر بزرگ‌تر از 300x300 بود، کوچک کن
            if img.height > 300 or img.width > 300:
                img.thumbnail((300, 300))
                img.save(self.avatar.path)

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name= 'categories')

    def __str__(self):
        return self.name
    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ["name"]

class Article(models.Model):
    DRAFT = 'draft';PUBLISHED = 'published';ARCHIVED = 'archived'
    STATUS_CHOICES = [
        (DRAFT, 'draft'),
        (PUBLISHED, 'published'),
        (ARCHIVED, 'archived'),
    ]
    category= models.ForeignKey(Category , on_delete=models.CASCADE
                                ,null=True, blank=True, related_name='articles')

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, default="")
    summary = models.CharField(max_length=200, blank=True)
    body = models.TextField()
    tags = TaggableManager(blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    hero_image = models.ImageField(upload_to='articles/image/',
            validators=[validate_image_size, validate_image_exception],
            null=True, blank=True)
    extra_file = models.FileField(upload_to=uuid_func,
            validators=[validate_file_size, validate_file_exception]
            , null=True, blank=True)
    status = models.CharField(choices=STATUS_CHOICES, default=DRAFT)
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id", "-created_at", "-published_at"]
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return self.title# and self.author


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:200]
        super().save(*args, **kwargs)


    def delete(self, *args, **kwargs):
        if self.extra_file and self.extra_file.path and os.path.isfile(self.extra_file.path):
            os.remove(self.extra_file.path)
        if self.hero_image and self.hero_image.path and os.path.isfile(self.hero_image.path):
            os.remove(self.hero_image.path)
        super().delete(*args, **kwargs)

class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField(max_length=2000)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        unique_together = ("article", "user")


    def __str__(self):
        return f"{self.user.username} : {self.body[:40]}"

class Reaction(models.Model):
    LIKE = "like";DISLIKE = "dislike"
    REACTION_CHOICES = [
        (LIKE, "like"),
        (DISLIKE, "dislike"),
    ]

    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    kind = models.CharField(max_length=10, choices=REACTION_CHOICES, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("article", "user")

class Bookmark(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="bookmarks")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("article", "user")


