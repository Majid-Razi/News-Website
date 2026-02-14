from rest_framework.test import APITestCase
from rest_framework import status

import news
from news.models import Article, Category, User

from django.contrib.auth import get_user_model

User = get_user_model()

class ArticleAPITestCase(APITestCase):

    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )
        self.author_user = User.objects.create_user(
            username="author",
            email="author@example.com",
            password="author123"
        )
        self.normal_user = User.objects.create_user(
            username="user",
            email="user@example.com",
            password="user123"
        )
        self.category = Category.objects.first()
        if not self.category:
            self.category = Category.objects.create(
                name="first news",
                owner = self.admin_user)


        # self.category = Category.objects.create(name=self.category)
        self.article = Article.objects.create(
            title="First News",
            summary="Short summary of the article",
            body="This is the full body of the article.",
            author=self.admin_user,
            category=self.category,
            status=Article.PUBLISHED,
        )

    # def test_admin_can_create_category(self):
    #     self.client.force_authenticate(user = self.admin_user)
    #     response = self.client.post('/category/create/',
    #
    #     },format="json")

    def test_admin_can_delete_article(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/article/{self.article.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_author_can_delete_own_article(self):
        article = Article.objects.create(
            title="Author Article",
            body="Test content",
            author=self.author_user,
            category=self.category,
            status=Article.PUBLISHED
        )
        self.client.force_authenticate(user=self.author_user)
        response = self.client.delete(f"/article/{article.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_user_cannot_delete_other_article(self):
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.delete(f"/article/{self.article.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_update_own_article(self):
        """نویسنده باید بتونه مقاله خودش رو ویرایش کنه"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.put(f"/article/{self.article.id}/update/", {
            "title": "Updated News",
            "summary": "Updated summary",
            "body": "Updated body content",
            "category": self.category.id,
            "status": Article.PUBLISHED
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated News")

    def test_user_cannot_update_other_article(self):
        """کاربر معمولی نباید بتونه مقاله دیگران رو ویرایش کنه"""
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.put(f"/article/{self.article.id}/update/", {
            "title": "Hacked News",
            "summary": "Trying to hack",
            "body": "Unauthorized update",
            "category": self.category.id,
            "status": Article.PUBLISHED
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_any_user_can_retrieve_article_details(self):
        """همه کاربران باید بتونن جزئیات مقاله رو ببینن"""
        response = self.client.get(f"/article/{self.article.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("title", response.data)
        self.assertIn("body", response.data)
        self.assertIn("reaction_count", response.data)  # چون توی ViewSet اضافه کردی


