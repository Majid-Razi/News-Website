from rest_framework.test import APITestCase, APIRequestFactory
from django.contrib.auth import get_user_model
# from news.permissions import IsAdmin
from rest_framework.exceptions import PermissionDenied


User = get_user_model()


class IsAdminPermissionTest(APITestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsAdmin()

        self.admin = User.objects.create(username="admin", role="ADMIN")
        self.user = User.objects.create(username="user", role="AUTHOR")
        self.no_role_user = User.objects.create(username="norole")

    def test_admin_has_permission(self):
        request = self.factory.get('/')
        request.user = self.admin
        self.assertTrue(self.permission.has_permission(request, None))

    def test_non_admin_denied(self):
        request = self.factory.get('/')
        request.user = self.user
        with self.assertRaises(PermissionDenied):
            self.permission.has_permission(request, None)

    def test_user_without_role_denied(self):
        request = self.factory.get('/')
        request.user = self.no_role_user
        with self.assertRaises(PermissionDenied):
            self.permission.has_permission(request, None)

    def test_anonymous_denied(self):
        request = self.factory.get('/')
        request.user = None
        with self.assertRaises(PermissionDenied):
            self.permission.has_permission(request, None)




class IsManagerPermissionTest(APITestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsManager()

        self.admin = User.objects.create(username="admin", role="ADMIN")
        self.author = User.objects.create(username="author", role="AUTHOR")
        self.user = User.objects.create(username="user", role="USER")

    def test_admin_has_permission(self):
        request = self.factory.get('/')
        request.user = self.admin
        self.assertTrue(self.permission.has_permission(request, None))

    def test_author_has_permission(self):
        request = self.factory.get('/')
        request.user = self.author
        self.assertTrue(self.permission.has_permission(request, None))

    def test_user_denied(self):
        request = self.factory.get('/')
        request.user = self.user
        with self.assertRaises(PermissionDenied):
            self.permission.has_permission(request, None)




class CustomAdminOrReadOnlyTest(APITestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = CustomAdminOrReadOnly()

        self.admin = User.objects.create(username="admin", role="ADMIN", is_staff=True)
        self.user = User.objects.create(username="user", role="AUTHOR")

    def test_safe_method_allowed_for_all(self):
        request = self.factory.get('/')
        request.user = None
        self.assertTrue(self.permission.has_permission(request, None))

    def test_admin_can_modify(self):
        request = self.factory.post('/')
        request.user = self.admin
        self.assertTrue(self.permission.has_permission(request, None))

    def test_non_admin_cannot_modify(self):
        request = self.factory.post('/')
        request.user = self.user
        self.assertFalse(self.permission.has_permission(request, None))




class IsAuthorOrReadOnlyTest(APITestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsAuthorOrReadOnly()

        self.author = User.objects.create(username="author")
        self.other_user = User.objects.create(username="other")

        # مدل مقاله یا هر شیء مشابه:
        class DummyObject:
            author = None

        self.obj = DummyObject()
        self.obj.author = self.author

    def test_safe_method_allowed(self):
        request = self.factory.get('/')
        request.user = self.other_user
        self.assertTrue(self.permission.has_object_permission(request, None, self.obj))

    def test_author_has_permission(self):
        request = self.factory.put('/')
        request.user = self.author
        self.assertTrue(self.permission.has_object_permission(request, None, self.obj))

    def test_non_author_denied(self):
        request = self.factory.put('/')
        request.user = self.other_user
        self.assertFalse(self.permission.has_object_permission(request, None, self.obj))



