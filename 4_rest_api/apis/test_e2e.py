"""End-to-end: a real server on a free port, real HTTP requests, a throwaway test database.

The API tests in tests.py use Django's in-process test client. These go through the
real network stack, Basic auth and content negotiation, the way curl or Postman would.
Every endpoint in api_exam.md is called here at least once: create, list, detail,
update, partial update and delete per resource, each listed filter, and each detail field.
"""

import base64
import json
import urllib.error
import urllib.parse
import urllib.request

from django.contrib.auth.models import User
from django.test import LiveServerTestCase, override_settings

from apis.models import Classroom, School, Student, Teacher

PASSWORD = "e2e-only-password"
RESOURCES = ["schools", "classrooms", "teachers", "students"]


def basic_auth(username, password):
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


# Basic auth checks the password on every request, and Django's default hasher is slow
# on purpose. MD5 is fine for a throwaway test user and keeps this file fast.
@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class ApiEndToEndTests(LiveServerTestCase):
    # "localhost" on Windows tries IPv6 (::1) first and waits ~2 s per request before
    # falling back to IPv4, where the server listens. The IP skips that wait.
    host = "127.0.0.1"

    def setUp(self):
        User.objects.create_user(username="e2e", password=PASSWORD)
        self.auth = basic_auth("e2e", PASSWORD)
        # Two schools; Satit has rooms 7/1 and 7/2, Triam has 1/1.
        self.satit = School.objects.create(
            name="Satit Demonstration", short_name="SATIT"
        )
        self.triam = School.objects.create(name="Triam Udom", short_name="TU")
        self.room_7_1 = Classroom.objects.create(school=self.satit, grade=7, room=1)
        self.room_7_2 = Classroom.objects.create(school=self.satit, grade=7, room=2)
        self.room_1_1 = Classroom.objects.create(school=self.triam, grade=1, room=1)
        # Somchai teaches both Satit rooms; Malee teaches at Triam.
        self.somchai = Teacher.objects.create(
            first_name="Somchai", last_name="Jaidee", gender="male"
        )
        self.somchai.classrooms.set([self.room_7_1, self.room_7_2])
        self.malee = Teacher.objects.create(
            first_name="Malee", last_name="Srisuk", gender="female"
        )
        self.malee.classrooms.set([self.room_1_1])
        # Nida is in Satit 7/1, Krit in Triam 1/1, Ploy has no classroom.
        self.nida = Student.objects.create(
            first_name="Nida",
            last_name="Boonmee",
            gender="female",
            classroom=self.room_7_1,
        )
        self.krit = Student.objects.create(
            first_name="Krit",
            last_name="Saelim",
            gender="male",
            classroom=self.room_1_1,
        )
        self.ploy = Student.objects.create(
            first_name="Ploy", last_name="Sukjai", gender="other"
        )

    def call(self, method, path, body=None, headers=None):
        """Send one request; return (status, parsed JSON body or None)."""
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(
            self.live_server_url + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urllib.request.urlopen(request) as response:
                status, raw = response.status, response.read()
        except urllib.error.HTTPError as error:
            status, raw = error.code, error.read()
        return status, json.loads(raw) if raw else None

    def api(self, method, path, body=None):
        """Send one logged-in request."""
        return self.call(method, path, body, self.auth)

    def list_ids(self, resource, params):
        status, rows = self.api(
            "GET", f"/api/v1/{resource}/?{urllib.parse.urlencode(params)}"
        )
        self.assertEqual(status, 200, rows)
        return [row["id"] for row in rows]  # a list, so a duplicate row shows

    def test_every_endpoint_needs_login(self):
        wrong_password = basic_auth("e2e", "not-the-password")
        for resource in RESOURCES:
            for path in (f"/api/v1/{resource}/", f"/api/v1/{resource}/1/"):
                for headers in (None, wrong_password):
                    with self.subTest(path=path, logged_in_with=headers):
                        status, _ = self.call("GET", path, headers=headers)
                        self.assertEqual(status, 401)

    def test_crud_round_trip_for_every_resource(self):
        # resource, create body, full update (PUT) body, partial update (PATCH) body
        cases = [
            (
                "schools",
                {"name": "Kasetsart Lab", "short_name": "KUS", "address": "Bangkok"},
                {"name": "Kaset Lab", "short_name": "KL", "address": "Bang Khen"},
                {"address": "Chatuchak"},
            ),
            (
                "classrooms",
                {"school": self.satit.id, "grade": 12, "room": 3},
                {"school": self.triam.id, "grade": 11, "room": 4},
                {"room": 5},
            ),
            (
                "teachers",
                {
                    "first_name": "Anan",
                    "last_name": "Dee",
                    "gender": "male",
                    "classrooms": [self.room_7_1.id],
                },
                {
                    "first_name": "Anong",
                    "last_name": "Dee",
                    "gender": "female",
                    "classrooms": [self.room_7_2.id, self.room_1_1.id],
                },
                {"classrooms": []},
            ),
            (
                "students",
                {
                    "first_name": "Mali",
                    "last_name": "Thong",
                    "gender": "female",
                    "classroom": self.room_7_1.id,
                },
                {
                    "first_name": "Mana",
                    "last_name": "Thong",
                    "gender": "male",
                    "classroom": self.room_1_1.id,
                },
                {"classroom": None},
            ),
        ]
        for resource, create, put, patch in cases:
            with self.subTest(resource):
                status, created = self.api("POST", f"/api/v1/{resource}/", create)
                self.assertEqual(status, 201, created)
                url = f"/api/v1/{resource}/{created['id']}/"
                self.assertEqual(created, {"id": created["id"], **create})

                status, rows = self.api("GET", f"/api/v1/{resource}/")
                self.assertEqual(status, 200)
                self.assertIn(created, rows)

                status, _ = self.api("GET", url)
                self.assertEqual(status, 200)

                status, updated = self.api("PUT", url, put)
                self.assertEqual(status, 200, updated)
                self.assertEqual(updated, {"id": created["id"], **put})

                status, patched = self.api("PATCH", url, patch)
                self.assertEqual(status, 200, patched)
                self.assertEqual(patched, {"id": created["id"], **put, **patch})

                status, _ = self.api("DELETE", url)
                self.assertEqual(status, 204)
                status, _ = self.api("GET", url)
                self.assertEqual(status, 404)

    def test_school_detail_counts_classrooms_teachers_and_students(self):
        status, school = self.api("GET", f"/api/v1/schools/{self.satit.id}/")
        self.assertEqual(status, 200)
        # Somchai teaches two Satit rooms and is counted once.
        self.assertEqual(
            school,
            {
                "id": self.satit.id,
                "name": "Satit Demonstration",
                "short_name": "SATIT",
                "address": "",
                "classroom_count": 2,
                "teacher_count": 1,
                "student_count": 1,
            },
        )

    def test_classroom_detail_lists_teachers_and_students(self):
        status, classroom = self.api("GET", f"/api/v1/classrooms/{self.room_7_1.id}/")
        self.assertEqual(status, 200)
        self.assertEqual(
            classroom,
            {
                "id": self.room_7_1.id,
                "school": self.satit.id,
                "grade": 7,
                "room": 1,
                "teachers": [
                    {
                        "id": self.somchai.id,
                        "first_name": "Somchai",
                        "last_name": "Jaidee",
                        "gender": "male",
                    }
                ],
                "students": [
                    {
                        "id": self.nida.id,
                        "first_name": "Nida",
                        "last_name": "Boonmee",
                        "gender": "female",
                    }
                ],
            },
        )

    def test_teacher_detail_lists_classrooms(self):
        status, teacher = self.api("GET", f"/api/v1/teachers/{self.somchai.id}/")
        self.assertEqual(status, 200)
        self.assertEqual(
            (teacher["first_name"], teacher["last_name"], teacher["gender"]),
            ("Somchai", "Jaidee", "male"),
        )
        self.assertCountEqual(
            teacher["classrooms"],
            [
                {
                    "id": self.room_7_1.id,
                    "school": self.satit.id,
                    "grade": 7,
                    "room": 1,
                },
                {
                    "id": self.room_7_2.id,
                    "school": self.satit.id,
                    "grade": 7,
                    "room": 2,
                },
            ],
        )

    def test_student_detail_shows_classroom_or_null(self):
        status, nida = self.api("GET", f"/api/v1/students/{self.nida.id}/")
        self.assertEqual(status, 200)
        self.assertEqual(
            nida["classroom"],
            {"id": self.room_7_1.id, "school": self.satit.id, "grade": 7, "room": 1},
        )
        status, ploy = self.api("GET", f"/api/v1/students/{self.ploy.id}/")
        self.assertEqual(status, 200)
        self.assertIsNone(ploy["classroom"])

    def test_every_listed_filter(self):
        # resource, query params, expected ids
        cases = [
            ("schools", {"name": "satit"}, {self.satit.id}),
            (
                "classrooms",
                {"school": self.satit.id},
                {self.room_7_1.id, self.room_7_2.id},
            ),
            ("teachers", {"school": self.satit.id}, {self.somchai.id}),
            ("teachers", {"classroom": self.room_1_1.id}, {self.malee.id}),
            ("teachers", {"first_name": "SOM"}, {self.somchai.id}),
            ("teachers", {"last_name": "srisuk"}, {self.malee.id}),
            ("teachers", {"gender": "female"}, {self.malee.id}),
            ("students", {"school": self.triam.id}, {self.krit.id}),
            ("students", {"classroom": self.room_7_1.id}, {self.nida.id}),
            ("students", {"first_name": "plo"}, {self.ploy.id}),
            ("students", {"last_name": "SAELIM"}, {self.krit.id}),
            ("students", {"gender": "other"}, {self.ploy.id}),
            # Filters combine with AND.
            ("teachers", {"school": self.triam.id, "gender": "male"}, set()),
        ]
        for resource, params, expected in cases:
            with self.subTest(resource=resource, params=params):
                self.assertCountEqual(self.list_ids(resource, params), expected)

    def test_bad_filter_values_are_400(self):
        cases = [
            ("classrooms", {"school": "abc"}, "school"),
            ("classrooms", {"school": 9999}, "school"),
            ("teachers", {"school": 9999}, "school"),
            ("teachers", {"classroom": "abc"}, "classroom"),
            ("teachers", {"gender": "robot"}, "gender"),
            ("students", {"classroom": 9999}, "classroom"),
            ("students", {"gender": "Male"}, "gender"),
        ]
        for resource, params, field in cases:
            with self.subTest(resource=resource, params=params):
                query = urllib.parse.urlencode(params)
                status, errors = self.api("GET", f"/api/v1/{resource}/?{query}")
                self.assertEqual(status, 400)
                self.assertIn(field, errors)

    def test_invalid_writes_are_400_with_the_field_named(self):
        satit, room = self.satit.id, self.room_7_1.id
        person = {"first_name": "A", "last_name": "B", "gender": "male"}
        # method, path, body, field named in the error
        cases = [
            (
                "POST",
                "/api/v1/schools/",
                {"name": "X", "short_name": "SATIT"},
                "short_name",
            ),
            ("POST", "/api/v1/schools/", {"name": "", "short_name": "NEW"}, "name"),
            ("POST", "/api/v1/schools/", {"short_name": "NEW"}, "name"),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": satit, "grade": 13, "room": 1},
                "grade",
            ),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": satit, "grade": 0, "room": 1},
                "grade",
            ),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": satit, "grade": 1, "room": 0},
                "room",
            ),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": satit, "grade": "x", "room": 1},
                "grade",
            ),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": 9999, "grade": 1, "room": 1},
                "school",
            ),
            (
                "POST",
                "/api/v1/classrooms/",
                {"school": satit, "grade": 7, "room": 1},
                "non_field_errors",
            ),
            (
                "PATCH",
                f"/api/v1/classrooms/{self.room_7_2.id}/",
                {"room": 1},
                "non_field_errors",
            ),
            ("POST", "/api/v1/teachers/", {**person, "gender": "robot"}, "gender"),
            (
                "POST",
                "/api/v1/teachers/",
                {**person, "classrooms": [9999]},
                "classrooms",
            ),
            ("POST", "/api/v1/teachers/", {**person, "classrooms": room}, "classrooms"),
            ("POST", "/api/v1/students/", {**person, "first_name": " "}, "first_name"),
            ("POST", "/api/v1/students/", {**person, "classroom": 9999}, "classroom"),
            (
                "PUT",
                f"/api/v1/students/{self.nida.id}/",
                {"first_name": "N"},
                "last_name",
            ),
        ]
        for method, path, body, field in cases:
            with self.subTest(method=method, path=path, body=body):
                status, errors = self.api(method, path, body)
                self.assertEqual(status, 400, errors)
                self.assertIn(field, errors)

    def test_unknown_ids_are_404(self):
        for resource in RESOURCES:
            for method, body in (
                ("GET", None),
                ("PUT", {}),
                ("PATCH", {}),
                ("DELETE", None),
            ):
                with self.subTest(resource=resource, method=method):
                    status, _ = self.api(method, f"/api/v1/{resource}/9999/", body)
                    self.assertEqual(status, 404)

    def test_deleting_a_classroom_keeps_its_people(self):
        status, _ = self.api("DELETE", f"/api/v1/classrooms/{self.room_7_1.id}/")
        self.assertEqual(status, 204)
        _, nida = self.api("GET", f"/api/v1/students/{self.nida.id}/")
        self.assertIsNone(nida["classroom"])
        _, somchai = self.api("GET", f"/api/v1/teachers/{self.somchai.id}/")
        self.assertEqual([c["id"] for c in somchai["classrooms"]], [self.room_7_2.id])

    def test_deleting_a_school_deletes_its_classrooms_only(self):
        status, _ = self.api("DELETE", f"/api/v1/schools/{self.satit.id}/")
        self.assertEqual(status, 204)
        self.assertCountEqual(self.list_ids("classrooms", {}), {self.room_1_1.id})
        self.assertCountEqual(
            self.list_ids("teachers", {}), {self.somchai.id, self.malee.id}
        )
        self.assertCountEqual(
            self.list_ids("students", {}), {self.nida.id, self.krit.id, self.ploy.id}
        )
        _, somchai = self.api("GET", f"/api/v1/teachers/{self.somchai.id}/")
        self.assertEqual(somchai["classrooms"], [])
