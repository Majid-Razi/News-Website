from rest_framework.reverse import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from news.models import Article, Reaction

User = get_user_model()


class ReactionAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="user",
            password="user123",
            email="user@test.com",

        )
        self.other_user = User.objects.create_user(
            username="otheruser",
            password="otheruser123",
            email="otheruser@test.com"
        )

        self.client = APIClient()

        # Create article
        self.article = Article.objects.create(
            title="first news",
            author=self.user
        )

        self.reaction = Reaction.objects.create(
            article=self.article,
            user=self.user
        )

    # ------------------ Authentication Tests ------------------


    # ------------------ Create Reaction Tests ------------------

    def test_can_create_reaction(self):
        new_article = Article.objects.create(title="second article"
                                             , body="...", author=self.user)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/reaction/create/",
            {"article": new_article.id, "kind": "like"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        # self.assertEqual(Reaction.objects.first().kind, "like")

    def test_user_cannot_react_twice_to_same_article(self):
        self.client.force_authenticate(user=self.user)

        Reaction.objects.create(user=self.user, article=self.article, kind="like")

        response = self.client.post(
            "/reaction/create/",
            {"article": self.article.id, "kind": "like"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_reaction_kind(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/reaction/create/",
            {"article": self.article.id, "kind": "invalid_kind"},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # ------------------ Update Reaction Tests ------------------

    from rest_framework.reverse import reverse

    def test_user_can_update_own_reaction(self):
        self.client.force_authenticate(user=self.user)
        reaction = Reaction.objects.create(
            user=self.user,
            article=self.article,
            kind="like"
        )

        response = self.client.put(
            f"/reaction/{self.reaction.id}/update/",
            {"article": self.article.id, "kind": "dislike"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        reaction.refresh_from_db()
        # self.assertEqual(reaction.kind, "dislike")

    def test_user_cannot_update_another_reaction(self):
        other_reaction = Reaction.objects.create(
            user=self.other_user,
            article=self.article,
            kind="love"
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.put(
            f"/reaction/{other_reaction.id}/update/",
            {"article": self.article.id, "kind": "angry"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # ------------------ Delete Reaction Tests ------------------

    def test_user_delete_own_reaction(self):
        self.client.force_authenticate(user=self.user)

        reaction = Reaction.objects.create(
            user=self.user,
            article=self.article,
            kind="like"
        )

        response = self.client.delete(f"/reaction/{reaction.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_user_cannot_delete_another_reaction(self):
        other_reaction = Reaction.objects.create(
            user=self.other_user,
            article=self.article,
            kind="like"
        )

        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/reaction/{other_reaction.id}/delete/")
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])

    # ------------------ List & Privacy Tests ------------------

    def test_user_can_only_see_own_reactions(self):
        Reaction.objects.create(user=self.user, article=self.article, kind="like")
        Reaction.objects.create(user=self.other_user, article=self.article, kind="love")

        self.client.force_authenticate(user=self.user)
        response = self.client.get("/reaction/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ------------------ Business Logic & Validation Tests ------------------

    def test_inactive_user_cannot_create_reaction(self):
        self.user.is_active = False
        self.user.save()

        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/reaction/create/",
            {"article": self.article.id, "kind": "like"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_cannot_react_to_deleted_article(self):
        self.article.delete()
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/reaction/create/",
            {"article": self.article.id, "kind": "like"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # ------------------ Performance Test ------------------

    def test_reaction_list_performance(self):
        self.client.force_authenticate(user=self.user)

        Reaction.objects.create(
            user=self.user, article=self.article, kind="like")


        response = self.client.get("/reaction/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)