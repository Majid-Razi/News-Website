from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from news.models import Bookmark, Article

User = get_user_model()


class BookmarkAPITestCase(APITestCase):
    def setUp(self):
        # create user
        self.user = User.objects.create_user(
            username="user",
            password="user123",
            email="user@test.com"
        )

        # create another user
        self.other_user = User.objects.create_user(
            username="other",
            password="other123",
            email="other@test.com"
        )

        # create article owned by self.user
        self.article = Article.objects.create(
            title="first article",
            author=self.user
        )

        # create a bookmark owned by self.user
        self.bookmark = Bookmark.objects.create(
            article=self.article,
            user=self.user
        )

    def test_authenticated_user_create_bookmark(self):
        new_article = Article.objects.create(title="second article"
                                , body="...", author=self.user)
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/bookmark/create/",

                 {"article": new_article.id
                  }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_can_delete_own_bookmark(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/bookmark/{self.bookmark.id}/delete/")
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT])

    def test_user_cannot_delete_other_bookmark(self):
        # bookmark belongs to self.user; try deleting as other_user
        self.client.force_authenticate(user=self.other_user)
        response = self.client.delete(f"/bookmark/{self.bookmark.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_can_update_own_bookmark(self):
        new_article = Article.objects.create(title="Updated News", author=self.user)
        self.client.force_authenticate(user=self.user)
        response = self.client.put(f"/bookmark/{self.bookmark.id}/update/", {
            "article": new_article.id
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["article"], new_article.id)

    def test_user_cannot_update_other_bookmark(self):
        self.client.force_authenticate(user=self.other_user)
        response = self.client.put(f"/bookmark/{self.bookmark.id}/update/", {
            "article": self.article.id
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_any_user_can_retrieve_bookmark_details(self):
        # authenticated (could also be anonymous if your view allows it)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/bookmark/{self.bookmark.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("article", response.data)

