from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apis.models import Classroom, School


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


class ClassroomApiTests(AuthenticatedTestCase):
    def setUp(self):
        super().setUp()
        self.school = School.objects.create(name="Satit", short_name="SATIT")
        self.other_school = School.objects.create(name="Triam", short_name="TU")
        self.classroom = Classroom.objects.create(school=self.school, grade=7, room=2)

    def test_create(self):
        response = self.client.post(
            reverse("v1:classroom-list"),
            {"school": self.school.id, "grade": 12, "room": 1},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            (response.data["school"], response.data["grade"], response.data["room"]),
            (self.school.id, 12, 1),
        )

    def test_list(self):
        response = self.client.get(reverse("v1:classroom-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([c["id"] for c in response.data], [self.classroom.id])

    def test_retrieve(self):
        response = self.client.get(
            reverse("v1:classroom-detail", args=[self.classroom.id])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            (response.data["school"], response.data["grade"], response.data["room"]),
            (self.school.id, 7, 2),
        )

    def test_update(self):
        response = self.client.put(
            reverse("v1:classroom-detail", args=[self.classroom.id]),
            {"school": self.other_school.id, "grade": 8, "room": 3},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.classroom.refresh_from_db()
        self.assertEqual(
            (self.classroom.school, self.classroom.grade, self.classroom.room),
            (self.other_school, 8, 3),
        )

    def test_partial_update(self):
        response = self.client.patch(
            reverse("v1:classroom-detail", args=[self.classroom.id]),
            {"room": 5},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.classroom.refresh_from_db()
        self.assertEqual((self.classroom.grade, self.classroom.room), (7, 5))

    def test_delete(self):
        response = self.client.delete(
            reverse("v1:classroom-detail", args=[self.classroom.id])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Classroom.objects.exists())

    def test_filter_by_school(self):
        Classroom.objects.create(school=self.other_school, grade=1, room=1)
        response = self.client.get(
            reverse("v1:classroom-list"), {"school": self.school.id}
        )
        self.assertEqual([c["id"] for c in response.data], [self.classroom.id])

    def test_duplicate_school_grade_room_returns_400(self):
        response = self.client.post(
            reverse("v1:classroom-list"),
            {"school": self.school.id, "grade": 7, "room": 2},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_same_grade_and_room_in_another_school_is_allowed(self):
        response = self.client.post(
            reverse("v1:classroom-list"),
            {"school": self.other_school.id, "grade": 7, "room": 2},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_grade_out_of_range_returns_400(self):
        for grade in (0, 13):
            with self.subTest(grade=grade):
                response = self.client.post(
                    reverse("v1:classroom-list"),
                    {"school": self.school.id, "grade": grade, "room": 1},
                    format="json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("grade", response.data)

    def test_room_zero_returns_400(self):
        response = self.client.post(
            reverse("v1:classroom-list"),
            {"school": self.school.id, "grade": 1, "room": 0},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("room", response.data)

    def test_deleting_school_deletes_its_classrooms(self):
        self.client.delete(reverse("v1:school-detail", args=[self.school.id]))
        self.assertFalse(Classroom.objects.filter(id=self.classroom.id).exists())

    def test_school_detail_counts_classrooms(self):
        Classroom.objects.create(school=self.school, grade=7, room=3)
        Classroom.objects.create(school=self.other_school, grade=1, room=1)
        response = self.client.get(reverse("v1:school-detail", args=[self.school.id]))
        self.assertEqual(response.data["classroom_count"], 2)
