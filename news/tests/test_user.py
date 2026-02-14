from rest_framework.status import HTTP_200_OK
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()
class UserAPITestCase(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            password="admin123",
            email="admin@test.com",

        )
        self.admin_user.role = "ADMIN"
        self.admin_user.save()

        self.other_user = User.objects.create_user(
            username="other",
            password="other123",
            email="other@test.com")


    def test_admin_can_see_users(self):
        self.client.force_authenticate(user = self.admin_user)
        response = self.client.get("/users/")
        self.assertEqual(response.status_code, HTTP_200_OK)

    def test_user_only_can_see_self(self):
        self.client.force_authenticate(user = self.other_user)
        response = self.client.get("/users/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        usernames = [u["username"] for u in response.data]
        self.assertEqual(usernames, ["other"])

    def test_admin_can_create_user(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post("/users/create/",
            {
                "username":"user",
                "password":"user123",
                "email":"user@test.com"
            }, format = "json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_create_user(self):
        self.client.force_authenticate(user=self.other_user)
        response = self.client.post("/users/create/",
            {"username":"newuser",
                "password":"newuser123",
                "email":"newuser@test.com"
            }, format = "json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_only_can_update_self(self):
        self.client.force_authenticate(user = self.other_user)
        response = self.client.put(f"/users/{self.other_user.id}/edit/",
            {
                "username":"updateuser",
                "password":"updateuser123",
                "email":"updateuser@test.com"
            }, format = "json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['username'], "updateuser")

    def test_admin_can_update_self(self):
        self.client.force_authenticate(user = self.admin_user)
        response = self.client.put(f"/users/{self.admin_user.id}/edit/",
            {
                "username":"updateadmin",
                "password":"updateadmin123",
                "email":"updateadmin@test.com"
            }, format = "json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['username'], "updateadmin")

    def test_admin_can_update_another_user(self):
        self.client.force_authenticate(user = self.admin_user)
        response = self.client.put(f"/users/{self.other_user.id}/edit/",
            {
                "username": "updated_by_admin",
                "password": "newpass",
                "email": "update_by_admin@test.com"
            }, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['username'], "updated_by_admin")


        self.other_user.refresh_from_db()
        self.assertEqual(self.other_user.username, "updated_by_admin")

    def test_admin_cannot_update_another_admin(self):
        another_admin = User.objects.create_superuser(
            username="admin2", email="admin2@test.com", password="adminpass2"
        )
        another_admin.role = "ADMIN"
        another_admin.save()
        self.client.force_authenticate(user = self.admin_user)
        response = self.client.put(f"/users/{another_admin.id}/edit/",
               {
                    "username": "Hacked_admin",
                    "email": "hack@test.com",
                    "password": "hackpass"
                },format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_can_delete_self(self):
        self.client.force_authenticate(user = self.other_user)
        response = self.client.delete(f"/users/{self.other_user.id}/delete/")
        self.assertEqual(response.status_code,status.HTTP_204_NO_CONTENT)

    def test_admin_cannot_delete_another_admin(self):
        another_admin = User.objects.create_superuser(
            username="admin2",
            password="admin2pass",
            email="admin2@test.com"
        )
        another_admin.role = "ADMIN"
        another_admin.save()

        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/users/{another_admin.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        # کاربر هدف هنوز باید وجود داشته باشد
        exists = User.objects.filter(id=another_admin.id).exists()
        self.assertTrue(exists)

    def test_user_cannot_delete_another_user(self):
        another_user = User.objects.create_user(
            username="anotheruser",
            password="another123",
            email="another@test.com"
        )
        self.client.force_authenticate(user=self.other_user)
        response = self.client.delete(f"/users/{another_user.id}/delete/")

        # کاربر هدف هنوز باید وجود داشته باشد
        exists = User.objects.filter(id=another_user.id).exists()
        self.assertTrue(exists)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_admin_can_delete_another_user(self):

        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(f"/users/{self.other_user.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
