from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apis.models import School


class AuthenticatedTestCase(APITestCase):
    def setUp(self):
        user = User.objects.create_user(username="tester")
        self.client.force_authenticate(user=user)
        # The starter lists BrowsableAPIRenderer first; ask for JSON like a real client
        # (the HTML renderer reports a 204 as 200).
        self.client.credentials(HTTP_ACCEPT="application/json")


class SchoolApiTests(AuthenticatedTestCase):
    def setUp(self):
        super().setUp()
        self.school = School.objects.create(
            name="Satit Demonstration School", short_name="SATIT", address="Bangkok"
        )

    def test_url_names(self):
        self.assertEqual(reverse("v1:school-list"), "/api/v1/schools/")
        self.assertEqual(reverse("v1:school-detail", args=[1]), "/api/v1/schools/1/")

    def test_create(self):
        response = self.client.post(
            reverse("v1:school-list"),
            {"name": "Triam Udom Suksa", "short_name": "TU", "address": "Pathum Wan"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["short_name"], "TU")
        self.assertTrue(School.objects.filter(short_name="TU").exists())

    def test_list(self):
        response = self.client.get(reverse("v1:school-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([s["id"] for s in response.data], [self.school.id])

    def test_retrieve(self):
        response = self.client.get(reverse("v1:school-detail", args=[self.school.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Satit Demonstration School")
        self.assertEqual(response.data["short_name"], "SATIT")
        self.assertEqual(response.data["address"], "Bangkok")

    def test_update(self):
        response = self.client.put(
            reverse("v1:school-detail", args=[self.school.id]),
            {"name": "Satit", "short_name": "ST", "address": "Nonthaburi"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertEqual(
            (self.school.name, self.school.short_name, self.school.address),
            ("Satit", "ST", "Nonthaburi"),
        )

    def test_partial_update(self):
        response = self.client.patch(
            reverse("v1:school-detail", args=[self.school.id]),
            {"address": "Chiang Mai"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.school.refresh_from_db()
        self.assertEqual(self.school.address, "Chiang Mai")
        self.assertEqual(self.school.short_name, "SATIT")

    def test_delete(self):
        response = self.client.delete(
            reverse("v1:school-detail", args=[self.school.id])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(School.objects.exists())

    def test_filter_by_name_is_case_insensitive_contains(self):
        School.objects.create(name="Triam Udom Suksa", short_name="TU", address="")
        response = self.client.get(reverse("v1:school-list"), {"name": "sATIT"})
        self.assertEqual([s["id"] for s in response.data], [self.school.id])

    def test_duplicate_short_name_returns_400(self):
        response = self.client.post(
            reverse("v1:school-list"),
            {"name": "Another", "short_name": "SATIT", "address": ""},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("short_name", response.data)

    def test_unauthenticated_is_rejected(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("v1:school-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
