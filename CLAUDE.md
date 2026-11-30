# Backend exam (Python 3.10)

Brief + rubric: `README.md` /20: logic **2** · DB concept **5** · API concept **5** · Django REST **8**.
Python is pinned to 3.10 (`.python-version`); Django 5.0.4 won't run on the system Python 3.14. Always use `.venv/Scripts/python`.

## Part 1: `1_logic_test/<task>/main.py`
- Keep the given `class Solution` and method signatures exactly. Follow each file's docstring (input range, error message text such as `number can not less than 0`).
- Add an `if __name__ == "__main__":` block of `assert`s: docstring examples + edges (0, negatives, upper bound, e.g. 10_000_000 for Thai; เอ็ด/ยี่ rules).
- Readable and efficient (rubric). Trailing zeros of n! = count factors of 5, never compute the factorial.

## Parts 2 + 3: concept answers
- Questions are images in `assets/` (q_acid, q_indexing, q_idempotency, q_data_format). Answer under `## Response Section` in each `README.md`; don't touch the Question part.
- ACID: explain A/C/I/D **and** split what the DB guarantees vs what the application must do. Indexing: benefits **and** costs. Idempotency: meaning in REST + a runnable Python example (idempotency key). JSON vs Protocol Buffers: differences, pros and cons.
- Short, structured, concrete examples. Written for the candidate to defend verbally.

## Part 4: `4_rest_api/` (Django + DRF + django-filter)
Spec: `4_rest_api/api_exam.md`. Must use serializers **and** `django_filter`.
- Models (`apis/models.py`): School(name, short_name, address) · Classroom(school FK, grade, room) · Teacher(first_name, last_name, gender, classrooms M2M) · Student(first_name, last_name, gender, classroom FK). Gender as `TextChoices`.
- Serializers (`apis/serializers.py`): separate list and detail serializers where detail needs more (school counts, classroom teachers + students, teacher classrooms, student classroom).
- Filters (`apis/filters.py`): FilterSets per spec. Teacher/student `school` filters go through the classroom relation.
- Views: `ModelViewSet`s in `apis/views/v1/` (school/classroom/teacher/student), registered with a DRF router under `/api/v1/`.
- Querysets: `annotate(Count(..., distinct=True))` for counts, `select_related`/`prefetch_related` for nested lists. No N+1.
- Pin versions from `requirements.txt`; don't upgrade Django/DRF. Add `django_filters` + `rest_framework` to `INSTALLED_APPS`.
- Tests in `apis/tests.py` (`APITestCase`): CRUD happy path per resource + each filter + each detail field.

## Commands (from `backend/`)
`.venv/Scripts/python 4_rest_api/manage.py makemigrations apis` · `... migrate` · `... test apis` · `... runserver`
