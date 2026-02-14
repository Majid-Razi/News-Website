import os.path
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import ValidationError
from rest_framework.test import APITestCase
from rest_framework import status
from news.models import Article, Category
from news.models import (validate_file_size, validate_file_exception,
                         validate_image_exception,validate_image_size,
                         uuid_func, uuid_profile)
from django.contrib.auth import get_user_model

User = get_user_model()
class FileValidateAPITest(APITestCase):
    #OK
    def test_validate_image_success(self):
        file = SimpleUploadedFile("test.jpg",b'data',
                                  content_type="image/jpeg")
        validate_image_size(file)
        validate_image_exception(file)

    #OK
    def test_invalid_image_exceptions(self):
        file = SimpleUploadedFile("test.exe",b'data',
                                  content_type="application/octet-stream")
        with self.assertRaises(ValidationError):
            validate_image_exception(file)

    #OK
    def test_invalid_image_size_exceed(self):
        big_content = b"a" * (3*1024*1024)
        file = SimpleUploadedFile("test.jpg",big_content, content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_image_size(file)

    #OK
    def test_validate_file_success(self):
        file = SimpleUploadedFile("test.pdf",b'data',
                                  content_type="application/pdf")
        validate_file_size(file)
        validate_file_exception(file)

    #OK
    def test_invalid_file_exception(self):
        file = SimpleUploadedFile("test.sh",b'data',
                                  content_type="text/plain")
        with self.assertRaises(ValidationError):
            validate_file_exception(file)

    #OK
    def test_invalid_file_size_exceed(self):
        big_content = b"a" *(60*1024*1024)
        file = SimpleUploadedFile("test.pdf", big_content,
                                  content_type="application/pdf")
        with self.assertRaises(ValidationError):
            validate_file_size(file)

    #OK
    def test_uuid_profile_naming(self):
        user = User(username = "majid")
        filename = uuid_profile(user, "avatars.png")
        self.assertTrue(filename.startswith('avatars/majid.'))

    #OK
    def test_uuid_image_path(self):
        user = User(username = "majid")
        filename = uuid_func(user, "file.png")
        self.assertTrue(filename.startswith("articles/files/images"))

    #OK
    def test_uuid_document_path(self):
        user = User(username = "majid")
        filename = uuid_func(user, "file.pdf")
        self.assertTrue(filename.startswith("articles/files/documents"))

    #OK
    def test_uuid_video_path(self):
        user = User(username = "majid")
        filename = uuid_func(user, "file.mp4")
        self.assertTrue(filename.startswith("articles/files/videos"))



class FileIntegrationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="majid",
            password="test123",
                   )
        self.user.role = "AUTHOR"
        self.user.save()

        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)
        self.client.cookies['access_token'] = self.access_token

    #OK
    def test_upload_article_with_file(self):
        file = SimpleUploadedFile("file.pdf", b"data", content_type="application/pdf")
        response = self.client.post(
            "/article/create/",
            {
                "title": "Test",
                "body": "body",
                "category_name": "Tech",
                "slug": "test-article",
                "status": "draft",
                "summary": "short summary",
                "author_name": "Majid",
                "extra_file": file
            },
            # HTTP_AUTHORIZATION=f"Bearer {self.access_token}"
        )
        self.assertEqual(response.status_code, 201)

    #OK
    def test_reject_invalid_file_upload(self):
        file = SimpleUploadedFile("file.sh", b"data", "text/plain")
        response = self.client.post("/article/create/",
            {
                "title": "Test",
                "body": "body",
                "category_name": "Tech",
                "slug": "test-article",
                "status": "draft",
                "summary": "short summary",
                "author_name": "Majid",
                "extra_file": file
            },)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    #OK
    def test_delete_removes_file(self):
        file = SimpleUploadedFile("file.pdf", b"data",
                                  content_type="application/pdf")
        category = Category.objects.create(name="Tech", owner=self.user)
        article = Article.objects.create(
            author=self.user, title="Test",
            body="Body",
            category = category,
            extra_file=file,
            slug= "test-article",
            status= "draft",
            summary= "short summary",


            )

        article.save()

        path = article.extra_file.path
        self.assertTrue(os.path.exists(path))

        article.delete()
        self.assertFalse(os.path.exists(path))


