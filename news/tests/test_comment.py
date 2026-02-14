from http.client import responses

from rest_framework.test import APITestCase
from rest_framework import status

import news
from news.models import Article, Category, User, Comment

from django.contrib.auth import get_user_model

User = get_user_model()

class CommentAPITestCase(APITestCase):

    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123"
        )
        self.admin_user.role = "ADMIN"
        self.admin_user.save()


        self.user = User.objects.create_user(
            username="user",
            email="user@example.com",
            password="user123"
        )
        self.category = Category.objects.first()
        if not self.category:
            self.category = Category.objects.create(
                name="first news",
                owner=self.admin_user)

        self.article = Article.objects.create(
            author=self.user,
            category=self.category,
            title="Test Article",
            body="This is a test body",
            slug="test-article",
            status="draft",
            summary="short summary"
        )


        self.comment = Comment.objects.create(
            user = self.user,
            article = self.article,
            body = "First Comments",
            is_active=True
        )


    #OK
    def test_create_comment_without_authenticate(self):
        response = self.client.post("/comment/create/",
                {
                    "user": None,
                    "article" : self.article.id,
                    "body" : "create Comments",
                    "is_active" : True
                }, format = "json")

        self.assertEqual(response.status_code, 401)

    #OK
    def test_any_user_can_create_comment(self):
        new_article = Article.objects.create(title="second article"
                                             , body="...", author=self.admin_user)
        self.client.force_authenticate(user = self.user)
        response = self.client.post("/comment/create/",
                {
                    "article" : new_article.id,
                    "body" : "admin create Comments",
                }, format = "json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    #OK
    def test_cannot_create_same_comment(self):
        self.client.force_authenticate(user=self.user)

        Comment.objects.create(
            user=self.user,
            article=self.article,
            body="same comment",
            is_active=True
        )
        response = self.client.post("/comment/create/",
            {
                "article":self.article.id,
                "body":"same comment"
            },format = "json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    #OK
    def test_can_admin_update_comments(self):
        self.client.force_authenticate(user = self.admin_user)
        response = self.client.put(f"/comment/{self.comment.id}/update/",
                {
                    "article": self.article.id,
                    "body" : "Update Comment"
                }, format= "json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["body"], "Update Comment")

    #OK
    def test_user_can_update_own_comment(self):
        self.client.force_authenticate(user = self.user)
        response = self.client.put(f"/comment/{self.comment.id}/update/",
                {
                    "article": self.article.id,
                    "body": "Update Comment"
                })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["body"], "Update Comment")

    #OK
    def test_user_cannot_update_another_comment(self):
        user = User.objects.create_user(
            username="anotheruser",
            email="anotheruser@example.com",
            password="anotheruser123"
        )
        self.client.force_authenticate(user=user)
        response = self.client.put(f"/comment/{self.comment.id}/update/",
                {
                    "article": self.article.id,
                    "body": "Update Comment"
                })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    #OK
    def test_can_admin_delete_comments(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/comment/{self.comment.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    #OK
    def test_user_can_delete_own_comment(self):
        comment = Comment.objects.create(
            user = self.user,
            article=self.article,
            body="delete Comments",
        )

        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/comment/{comment.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    #OK
    def test_user_cannot_delete_another_comment(self):
        user = User.objects.create_user(
            username="anotheruser2",
            email="anotheruser@example.com",
            password="anotheruser123"
        )
        self.client.force_authenticate(user=user)
        response = self.client.delete(f"/comment/{self.comment.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    #OK
    def test_user_can_see_own_retrieve_comment(self):
        self.client.force_authenticate(user=self.user)
        comment = Comment.objects.create(
            article=self.article,
            user=self.user,
            body="My own comment"
        )

        response = self.client.get(f"/comment/{comment.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["body"], "My own comment")
        self.assertEqual(response.data["article"], self.article.id)
        self.assertEqual(response.data["user"], self.user.id)


    #OK
    def test_admin_can_see_retrieve_comments(self):
        self.client.force_authenticate(user=self.admin_user)
        comment = Comment.objects.create(
            article=self.article,
            user=self.user,
            body="User's comment"
        )
        response = self.client.get(f"/comment/{comment.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["body"], "User's comment")
        self.assertEqual(response.data["article"], self.article.id)
        self.assertEqual(response.data["user"], self.user.id)