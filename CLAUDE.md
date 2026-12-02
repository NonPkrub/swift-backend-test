# Backend exam

Progress and session log for this half: @PROGRESS.md. Update it before stopping.
Brief + rubric: `README.md` /20: logic **2** · DB concept **5** · API concept **5** · Django REST **8**. Part 4 spec: `4_rest_api/api_exam.md`.

# Gotchas
- Python must be 3.10 (`.python-version`). The system Python is 3.14, and Django 5.0.4 won't run on it. Always use `.venv/Scripts/python`.
- Parts 2 and 3 questions are **images** in `assets/` (q_acid, q_indexing, q_idempotency, q_data_format). Open the image before answering. Answers go under `## Response Section`.
- Keep each `class Solution` and its method signatures exactly as given, and follow each docstring's error text (e.g. `number can not less than 0`).
- Pinned `requirements.txt`: don't upgrade Django/DRF/django-filter.

# Decisions
- Logic files end with an `if __name__ == "__main__":` assert block: docstring examples plus edges (0, negatives, upper bound). Trailing zeros of n! = count factors of 5, never build the factorial.
- Concept answers: short and structured, with a concrete example each. ACID must split what the DB guarantees from what the app must do. Idempotency needs a runnable Python example (idempotency key). Indexing and JSON vs Protobuf need both pros and cons.
- Django: Teacher↔Classroom is M2M, Student→Classroom is FK, Classroom→School is FK. Gender is `TextChoices`. Separate list/detail serializers where the detail needs extra fields. Counts via `annotate(Count(..., distinct=True))`. Nested lists via `prefetch_related` (no N+1). `django_filter` FilterSets; teacher/student `school` filters go through classroom. `ModelViewSet`s in `apis/views/v1/` on a DRF router at `/api/v1/`.
- Tests in `apis/tests.py` (`APITestCase`): CRUD per resource, each filter, each detail field. End-to-end tests over real HTTP in `apis/test_e2e.py` (`LiveServerTestCase`); see NOTES "Tests and tooling".
