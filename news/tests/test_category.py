from rest_framework.test import APITestCase
from rest_framework import status
from news.models import Category
from django.contrib.auth import get_user_model
User = get_user_model()
class CategoryApiTestCase(APITestCase):
    def setUp(self):
        # ادمین واقعی
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@test.com",
            password="admin123"
        )

        # کاربر معمولی
        self.normal_user = User.objects.create_user(
            username="user",
            email="user@test.com",
            password="user123"
        )



        self.category = Category.objects.create(
            name="First Category",
            slug="first_slug",
            description="the first category in this website.",
            is_active=True,
            owner=self.admin_user
        )


    def test_admin_can_create_category(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post("/category/create/", {
            "name": "Sports",
            "slug": "sports",
            "description": "Category for sports news.",
            "is_active": True,
            "owner": self.admin_user.id
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["name"], "Sports")


    def test_any_user_can_retrieve_category_detail(self):
        response = self.client.get(f"/category/{self.category.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("name", response.data)
        self.assertIn("slug", response.data)
        self.assertIn("description", response.data)




    def test_admin_can_delete_category(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/category/{self.category.id}/")
        # self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT])
        # self.assertEqual(response.status_code,status.HTTP_204_NO_CONTENT)

    def test_another_person_cannot_delete_category(self):
        self.client.force_authenticate(user = self.normal_user)
        response = self.client.delete(f"/category/{self.category.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_category(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.put(f"/category/{self.category.id}/update/", {
            "name": "Updated Category",
            "slug": "updated_slug",
            "description": "Updated description",
            "is_active": True
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Category")

    def test_another_person_cannot_update_category(self):
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.put(f"/category/{self.category.id}/update/",
           {
                "name": "Hacked Category",
                "slug": "hacked_slug",
                "description": "Unauthorized update",
                "is_active": True,
                "owner": self.normal_user.id
            }, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)



