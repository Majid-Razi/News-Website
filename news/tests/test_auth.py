from rest_framework.test import APITestCase
from rest_framework import status

import news
from news.models import Article, Category, User

from django.contrib.auth import get_user_model

User = get_user_model()

class AuthenticationAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username = "majid",
            password = "testpass123",
        )

    #OK
    def test_register_success(self):
        response = self.client.post("/register/", {
            "username": "newuser",
            "password": "strongpass123",
            "email": "newuser@example.com"
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    #OK
    def test_create_duplicate_user(self):
        duplicate_user = User.objects.create_user(
            username="duplicate_user",
            password="dup123",
            email="dup@test.com"
        )
        response = self.client.post("/register/",
              {
                   "username":"duplicate_user",
                   "password" : "dup123",
                   "email" : "dup@test.com"
        },format = "json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    #OK
    def test_login_success(self):
        response = self.client.post("/login/", {"username":"majid", "password":"testpass123"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
    #OK
    def test_login_failed(self):
        response = self.client.post("/login/",{"username":"majid", "password":"wrongpass"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    #OK
    def test_username_none_exist_user(self):
        response = self.client.post("/login/",
            {
                "username": "other",
                "password": "other123"
            }, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    #OK
    def test_refresh_token(self):
        refresh = self.client.post("/login/", {"username": "majid", "password": "testpass123"})
        response = self.client.post("/refresh/", {"refresh":refresh})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    #OK
    def test_protected_access(self):
        # بدون توکن
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # با توکن
        login = self.client.post("/login/", {
            "username": "majid",
            "password": "testpass123"
        })
        token = login.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    #OK
    def test_logout(self):
        login = self.client.post("/login/", {"username": "majid", "password": "testpass123"})
        refresh = login.data["refresh"]
        response = self.client.post("/logout/", {"refresh": refresh})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data["message"], "Successfully logged out!")
