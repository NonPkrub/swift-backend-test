from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apis.models import Classroom, School, Student, Teacher


class AuthenticatedTestCase(APITestCase):
    list_url = ""

    def setUp(self):
        user = User.objects.create_user(username="tester")
        self.client.force_authenticate(user=user)

    def list_ids(self, params):
        response = self.client.get(reverse(self.list_url), params)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return [row["id"] for row in response.data]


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

    def test_browsable_api_has_a_login_page(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse("rest_framework:login"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_page_opened_directly_lands_on_the_api(self):
        # Without ?next=, Django sends a fresh login to /accounts/profile/ (a 404).
        self.client.force_authenticate(user=None)
        User.objects.create_user(username="grader", password="pw")
        response = self.client.post(
            reverse("rest_framework:login"), {"username": "grader", "password": "pw"}
        )
        self.assertRedirects(
            response, reverse("v1:api-root"), fetch_redirect_response=False
        )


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


class TeacherApiTests(AuthenticatedTestCase):
    list_url = "v1:teacher-list"

    def setUp(self):
        super().setUp()
        self.school = School.objects.create(name="Satit", short_name="SATIT")
        self.other_school = School.objects.create(name="Triam", short_name="TU")
        self.room_7_1 = Classroom.objects.create(school=self.school, grade=7, room=1)
        self.room_7_2 = Classroom.objects.create(school=self.school, grade=7, room=2)
        self.other_room = Classroom.objects.create(
            school=self.other_school, grade=1, room=1
        )
        # Teaches two rooms of the same school.
        self.somchai = Teacher.objects.create(
            first_name="Somchai", last_name="Jaidee", gender="male"
        )
        self.somchai.classrooms.set([self.room_7_1, self.room_7_2])
        self.malee = Teacher.objects.create(
            first_name="Malee", last_name="Srisuk", gender="female"
        )
        self.malee.classrooms.set([self.other_room])

    def test_create_with_classroom_ids(self):
        response = self.client.post(
            reverse("v1:teacher-list"),
            {
                "first_name": "Anan",
                "last_name": "Dee",
                "gender": "other",
                "classrooms": [self.room_7_1.id, self.other_room.id],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        teacher = Teacher.objects.get(id=response.data["id"])
        self.assertEqual(
            set(teacher.classrooms.all()), {self.room_7_1, self.other_room}
        )

    def test_create_without_classrooms(self):
        response = self.client.post(
            reverse("v1:teacher-list"),
            {"first_name": "Anan", "last_name": "Dee", "gender": "male"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["classrooms"], [])

    def test_list(self):
        self.assertEqual(set(self.list_ids({})), {self.somchai.id, self.malee.id})

    def test_retrieve_lists_classrooms(self):
        response = self.client.get(reverse("v1:teacher-detail", args=[self.somchai.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "Somchai")
        self.assertEqual(response.data["gender"], "male")
        self.assertCountEqual(
            response.data["classrooms"],
            [
                {
                    "id": self.room_7_1.id,
                    "school": self.school.id,
                    "grade": 7,
                    "room": 1,
                },
                {
                    "id": self.room_7_2.id,
                    "school": self.school.id,
                    "grade": 7,
                    "room": 2,
                },
            ],
        )

    def test_update(self):
        response = self.client.put(
            reverse("v1:teacher-detail", args=[self.somchai.id]),
            {
                "first_name": "Somsak",
                "last_name": "Jaidee",
                "gender": "male",
                "classrooms": [self.other_room.id],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.somchai.refresh_from_db()
        self.assertEqual(self.somchai.first_name, "Somsak")
        self.assertEqual(list(self.somchai.classrooms.all()), [self.other_room])

    def test_partial_update(self):
        response = self.client.patch(
            reverse("v1:teacher-detail", args=[self.somchai.id]),
            {"last_name": "Rakdee"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.somchai.refresh_from_db()
        self.assertEqual(self.somchai.last_name, "Rakdee")
        self.assertEqual(self.somchai.classrooms.count(), 2)

    def test_delete(self):
        response = self.client.delete(
            reverse("v1:teacher-detail", args=[self.somchai.id])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Teacher.objects.filter(id=self.somchai.id).exists())
        self.assertTrue(Classroom.objects.filter(id=self.room_7_1.id).exists())

    def test_filter_by_school_lists_each_teacher_once(self):
        self.assertEqual(self.list_ids({"school": self.school.id}), [self.somchai.id])

    def test_filter_by_classroom(self):
        self.assertEqual(
            self.list_ids({"classroom": self.other_room.id}), [self.malee.id]
        )

    def test_filter_by_first_name(self):
        self.assertEqual(self.list_ids({"first_name": "somc"}), [self.somchai.id])

    def test_filter_by_last_name(self):
        self.assertEqual(self.list_ids({"last_name": "SRI"}), [self.malee.id])

    def test_filter_by_gender(self):
        self.assertEqual(self.list_ids({"gender": "female"}), [self.malee.id])

    def test_invalid_gender_returns_400(self):
        response = self.client.post(
            reverse("v1:teacher-list"),
            {"first_name": "Anan", "last_name": "Dee", "gender": "robot"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("gender", response.data)

    def test_deleting_classroom_keeps_teacher_without_it(self):
        self.client.delete(reverse("v1:classroom-detail", args=[self.room_7_1.id]))
        self.assertEqual(list(self.somchai.classrooms.all()), [self.room_7_2])

    def test_classroom_detail_lists_teachers(self):
        response = self.client.get(
            reverse("v1:classroom-detail", args=[self.room_7_1.id])
        )
        self.assertEqual(
            response.data["teachers"],
            [
                {
                    "id": self.somchai.id,
                    "first_name": "Somchai",
                    "last_name": "Jaidee",
                    "gender": "male",
                }
            ],
        )

    def test_school_detail_counts_each_teacher_once(self):
        response = self.client.get(reverse("v1:school-detail", args=[self.school.id]))
        self.assertEqual(response.data["classroom_count"], 2)
        self.assertEqual(response.data["teacher_count"], 1)


class StudentApiTests(AuthenticatedTestCase):
    list_url = "v1:student-list"

    def setUp(self):
        super().setUp()
        self.school = School.objects.create(name="Satit", short_name="SATIT")
        self.other_school = School.objects.create(name="Triam", short_name="TU")
        self.room_7_1 = Classroom.objects.create(school=self.school, grade=7, room=1)
        self.other_room = Classroom.objects.create(
            school=self.other_school, grade=1, room=1
        )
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
            classroom=self.other_room,
        )

    def test_create_with_classroom(self):
        response = self.client.post(
            reverse("v1:student-list"),
            {
                "first_name": "Ploy",
                "last_name": "Sukjai",
                "gender": "female",
                "classroom": self.room_7_1.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["classroom"], self.room_7_1.id)

    def test_create_without_classroom(self):
        response = self.client.post(
            reverse("v1:student-list"),
            {"first_name": "Ploy", "last_name": "Sukjai", "gender": "other"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIsNone(Student.objects.get(id=response.data["id"]).classroom)

    def test_list(self):
        self.assertEqual(set(self.list_ids({})), {self.nida.id, self.krit.id})

    def test_retrieve_shows_classroom(self):
        response = self.client.get(reverse("v1:student-detail", args=[self.nida.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["first_name"], "Nida")
        self.assertEqual(
            response.data["classroom"],
            {"id": self.room_7_1.id, "school": self.school.id, "grade": 7, "room": 1},
        )

    def test_retrieve_without_classroom_shows_null(self):
        student = Student.objects.create(
            first_name="Ploy", last_name="Sukjai", gender="female"
        )
        response = self.client.get(reverse("v1:student-detail", args=[student.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["classroom"])

    def test_update(self):
        response = self.client.put(
            reverse("v1:student-detail", args=[self.nida.id]),
            {
                "first_name": "Nida",
                "last_name": "Rakthai",
                "gender": "female",
                "classroom": self.other_room.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.nida.refresh_from_db()
        self.assertEqual(
            (self.nida.last_name, self.nida.classroom), ("Rakthai", self.other_room)
        )

    def test_partial_update_can_unassign_classroom(self):
        response = self.client.patch(
            reverse("v1:student-detail", args=[self.nida.id]),
            {"classroom": None},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.nida.refresh_from_db()
        self.assertIsNone(self.nida.classroom)
        self.assertEqual(self.nida.first_name, "Nida")

    def test_delete(self):
        response = self.client.delete(reverse("v1:student-detail", args=[self.nida.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Student.objects.filter(id=self.nida.id).exists())
        self.assertTrue(Classroom.objects.filter(id=self.room_7_1.id).exists())

    def test_filter_by_school(self):
        self.assertEqual(self.list_ids({"school": self.school.id}), [self.nida.id])

    def test_filter_by_classroom(self):
        self.assertEqual(
            self.list_ids({"classroom": self.other_room.id}), [self.krit.id]
        )

    def test_filter_by_first_name(self):
        self.assertEqual(self.list_ids({"first_name": "NID"}), [self.nida.id])

    def test_filter_by_last_name(self):
        self.assertEqual(self.list_ids({"last_name": "saeli"}), [self.krit.id])

    def test_filter_by_gender(self):
        self.assertEqual(self.list_ids({"gender": "male"}), [self.krit.id])

    def test_invalid_gender_returns_400(self):
        response = self.client.post(
            reverse("v1:student-list"),
            {"first_name": "Ploy", "last_name": "Sukjai", "gender": "girl"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("gender", response.data)

    def test_deleting_classroom_keeps_students_unassigned(self):
        self.client.delete(reverse("v1:classroom-detail", args=[self.room_7_1.id]))
        self.nida.refresh_from_db()
        self.assertIsNone(self.nida.classroom)

    def test_classroom_detail_lists_students(self):
        response = self.client.get(
            reverse("v1:classroom-detail", args=[self.room_7_1.id])
        )
        self.assertEqual(
            response.data["students"],
            [
                {
                    "id": self.nida.id,
                    "first_name": "Nida",
                    "last_name": "Boonmee",
                    "gender": "female",
                }
            ],
        )

    def test_school_detail_counts_students(self):
        Student.objects.create(
            first_name="Ploy",
            last_name="Sukjai",
            gender="female",
            classroom=self.room_7_1,
        )
        # Two teachers in the same room must not multiply the student count.
        for name in ("Somchai", "Malee"):
            teacher = Teacher.objects.create(
                first_name=name, last_name="Kru", gender="other"
            )
            teacher.classrooms.add(self.room_7_1)
        response = self.client.get(reverse("v1:school-detail", args=[self.school.id]))
        self.assertEqual(response.data["student_count"], 2)


class QueryCountTests(AuthenticatedTestCase):
    """Each list and detail runs a fixed number of queries, however many rows exist.

    Every resource has five rows linked to each other, so an N+1 (one extra query
    per row) would add at least five queries and break the pinned count.
    """

    def setUp(self):
        super().setUp()
        schools = [
            School.objects.create(name=f"School {i}", short_name=f"S{i}")
            for i in range(5)
        ]
        classrooms = [
            Classroom.objects.create(school=school, grade=7, room=1)
            for school in schools
        ]
        for i in range(5):
            teacher = Teacher.objects.create(
                first_name=f"Teacher {i}", last_name="Kru", gender="male"
            )
            teacher.classrooms.set(classrooms)
            Student.objects.create(
                first_name=f"Student {i}",
                last_name="Dek",
                gender="female",
                classroom=classrooms[0],
            )
        self.first_ids = {
            "school": schools[0].id,
            "classroom": classrooms[0].id,
            "teacher": Teacher.objects.first().id,
            "student": Student.objects.first().id,
        }

    def test_list_query_counts(self):
        cases = [
            ("school", 1),
            ("classroom", 1),  # classrooms (school is just the school_id column)
            ("teacher", 2),  # teachers + one prefetch of all their classrooms
            ("student", 1),  # students (classroom is just the classroom_id column)
        ]
        for resource, queries in cases:
            with self.subTest(resource), self.assertNumQueries(queries):
                response = self.client.get(reverse(f"v1:{resource}-list"))
                self.assertEqual(len(response.data), 5)

    def test_detail_query_counts(self):
        cases = [
            ("school", 1),  # school with three COUNTs from annotate()
            ("classroom", 3),  # classroom, then its teachers, then its students
            ("teacher", 2),  # teacher + prefetch classrooms
            ("student", 1),  # student JOIN classroom (select_related)
        ]
        for resource, queries in cases:
            url = reverse(f"v1:{resource}-detail", args=[self.first_ids[resource]])
            with self.subTest(resource), self.assertNumQueries(queries):
                response = self.client.get(url)
                self.assertEqual(response.status_code, status.HTTP_200_OK)


class ContentNegotiationTests(APITestCase):
    """What real clients get: curl/Postman send Accept: */*, a browser asks for HTML."""

    def setUp(self):
        self.client.force_authenticate(user=User.objects.create_user(username="tester"))
        self.school = School.objects.create(name="Satit", short_name="SATIT")

    def test_api_client_gets_json_and_a_real_204(self):
        response = self.client.get(reverse("v1:school-list"), HTTP_ACCEPT="*/*")
        self.assertEqual(response["Content-Type"], "application/json")
        url = reverse("v1:school-detail", args=[self.school.id])
        response = self.client.delete(url, HTTP_ACCEPT="*/*")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_browser_still_gets_the_browsable_api(self):
        response = self.client.get(
            reverse("v1:school-list"), HTTP_ACCEPT="text/html,*/*;q=0.8"
        )
        self.assertTrue(response["Content-Type"].startswith("text/html"))


class ManualTestScriptTests(AuthenticatedTestCase):
    """MANUAL_TEST.md backend steps 5-13, replayed in order through the API."""

    def post(self, resource, body):
        response = self.client.post(reverse(f"v1:{resource}-list"), body, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        return response.data["id"]

    def get(self, resource, pk):
        response = self.client.get(reverse(f"v1:{resource}-detail", args=[pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data

    def test_steps_5_to_13(self):
        sk = self.post(
            "school",
            {"name": "โรงเรียนสวนกุหลาบวิทยาลัย", "short_name": "SK", "address": "Bangkok"},
        )
        tu = self.post("school", {"name": "Triam Udom Suksa", "short_name": "TU"})
        room1 = self.post("classroom", {"school": sk, "grade": 10, "room": 1})
        room2 = self.post("classroom", {"school": sk, "grade": 10, "room": 2})
        room3 = self.post("classroom", {"school": tu, "grade": 7, "room": 1})
        somchai = self.post(
            "teacher",
            {
                "first_name": "สมชาย",
                "last_name": "ใจดี",
                "gender": "male",
                "classrooms": [room1, room2],
            },
        )
        anong = self.post(
            "teacher",
            {
                "first_name": "Anong",
                "last_name": "Srisuk",
                "gender": "female",
                "classrooms": [room1, room3],
            },
        )
        nida = self.post(
            "student",
            {
                "first_name": "Nida",
                "last_name": "Chai",
                "gender": "female",
                "classroom": room1,
            },
        )
        lone = self.post(
            "student", {"first_name": "Lone", "last_name": "Wolf", "gender": "male"}
        )

        # Step 9: SK's counts.
        school = self.get("school", sk)
        self.assertEqual(
            (
                school["classroom_count"],
                school["teacher_count"],
                school["student_count"],
            ),
            (2, 2, 1),
        )

        # Step 12, which runs before step 13.
        response = self.client.patch(
            reverse("v1:teacher-detail", args=[somchai]),
            {"classrooms": [room2]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.client.put(
            reverse("v1:student-detail", args=[lone]),
            {
                "first_name": "Lone",
                "last_name": "Wolf",
                "gender": "male",
                "classroom": room2,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Step 13: delete classroom 1; Nida is unassigned, Anong keeps only room 3.
        response = self.client.delete(reverse("v1:classroom-detail", args=[room1]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertIsNone(self.get("student", nida)["classroom"])
        self.assertEqual(
            [c["id"] for c in self.get("teacher", anong)["classrooms"]], [room3]
        )
