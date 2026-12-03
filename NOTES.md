# Backend notes

Decisions a reviewer should know. Each one says what was chosen and why.

## Part 1: logic tests

### Thai number reading: when 1 is read เอ็ด
- เอ็ด is used only when a higher digit sits in the **same group below ล้าน**: 11 สิบเอ็ด, 101 หนึ่งร้อยเอ็ด, 1,000,101 หนึ่งล้านหนึ่งร้อยเอ็ด.
- When nothing sits before the 1 in its group, it stays หนึ่ง: **1,000,001 = หนึ่งล้านหนึ่ง**.
- Why: the code reads the millions and the rest as two separate groups with the same function, so each group follows the same rule. The common rule ("any units 1 above 10 is เอ็ด") would give หนึ่งล้านเอ็ด instead. Both forms are in everyday use, and I found no Royal Institute ruling that settles it. Switching would change one condition.

### Bad input returns a message, never raises
The docstrings show errors as return values (`input = -1` → `number can not less than 0`), so every bad input returns a string in that style. The messages marked "mine" are not in a docstring.

| Exercise | Input | Message |
| --- | --- | --- |
| Tailing zeros | negative | `number can not be negative` (docstring) |
| Max index | empty list | `list can not blank` (docstring) |
| Thai | below 0 | `number can not less than 0` (docstring) |
| Thai | above 10,000,000 | `number can not more than 10000000` (mine, the docstring gives the range) |
| Roman | below 0 | `number can not less than 0` (docstring) |
| Roman | 0 | `number can not be zero` (mine) |
| Roman | above 3999 | `number can not more than 3999` (mine) |

### Max index: ties
If the largest value appears twice, the **first** index wins: `[4, 9, 9]` → `1`. The loop replaces the answer only on a strictly bigger value (`>`), never on an equal one. This matches what `list.index(max(...))` would return.

### Roman: 1 to 3999
Roman numerals have no zero, and standard numerals stop at 3999 (MMMCMXCIX). 4000 would need a bar over a letter, which plain text can't show. So 0 and anything above 3999 return a message.

## Part 4: REST API

### Grade numbering
A Classroom's grade is one number from 1 to 12: ป.1-6 = 1-6 and ม.1-6 = 7-12. One number sorts and filters simply, and validation rejects anything outside 1-12 with a 400. Room is the number after the slash (the ทับ), 1 or more. School, grade and room together are unique, and a School's short name is unique.

### A Teacher's or Student's School comes through their Classroom (ADR 0001)
Only Classroom stores a School. "Teachers at school X" means "teaches at least one classroom in X", so that filter joins through classrooms and uses `distinct=True`: a teacher with two rooms in the same school would otherwise be listed twice. The student filter needs no `distinct`, because a student has at most one classroom. I did not give Teacher and Student their own School field: two copies of the same fact can disagree, and the spec gives people only name, surname and gender. Full reasoning: `docs/adr/0001-school-belongs-to-classroom-only.md`.

### Deleting: CASCADE vs SET_NULL
- Deleting a **School** deletes its Classrooms (`CASCADE`). A classroom can't exist without a school.
- Deleting a **Classroom** keeps its Students and sets their classroom to empty (`SET_NULL`). Removing a room must not delete people.
- Deleting a Classroom removes it from its Teachers (many-to-many). The Teachers stay.

### Login: kept the starter's IsAuthenticated
The starter requires a logged-in user for every endpoint (`IsAuthenticated`), and I kept it. A school-records API should not be public. Basic and session login both work. I added DRF's own login pages at `/api-auth/` (one line in `exam_app/urls.py`) so the browsable API shows a **Log in** link. A login opened at `/api-auth/login/` directly lands on `/api/v1/` (`LOGIN_REDIRECT_URL`), not Django's default `/accounts/profile/`, which this project doesn't route. There are no custom auth endpoints.

### No pagination
The spec doesn't ask for it, so lists return every row. With a school-sized dataset that's fine. Adding it later is two settings (`DEFAULT_PAGINATION_CLASS` and `PAGE_SIZE`).

### URLs and serializers
- URLs are plural, from a DRF router: `/api/v1/schools/`, `/classrooms/`, `/teachers/`, `/students/`. The `v1` prefix leaves room for a future version.
- Every URL ends with a slash. A `GET` without it is redirected (301). A `POST`, `PUT`, `PATCH` or `DELETE` without it cannot be redirected without losing its body, so Django's debug mode (`APPEND_SLASH`, on in the starter) answers with an error page instead. Seen in the bug hunt; left as Django's default rather than changing the router.
- Each resource has a **list** serializer and a **detail** serializer. Lists and writes use plain ids (a teacher's `classrooms: [1, 2]`). The detail adds what the spec asks to see: school counts, a classroom's teachers and students, a teacher's classrooms, a student's classroom.
- Updates follow DRF's defaults, because the spec only says "update". Sending `classrooms` replaces a teacher's whole list (`[]` clears it); it never appends. A `PUT` must send every required field, but an optional one it leaves out (a teacher's `classrooms`, a student's `classroom`, a school's `address`) keeps its current value. To clear a field, send it empty or `null`.

### Query efficiency
Every list and detail runs a fixed number of queries, however many rows there are. `QueryCountTests` in `apis/tests.py` builds five linked rows of each model and pins the counts with `assertNumQueries`:

| Endpoint | List | Detail | How |
| --- | :---: | :---: | --- |
| schools | 1 | 1 | detail: `annotate(Count(..., distinct=True))` puts the three counts in the same query |
| classrooms | 1 | 3 | detail: classroom + one query for its teachers + one for its students |
| teachers | 2 | 2 | `prefetch_related("classrooms")`: one query for the teachers, one for all their classrooms |
| students | 1 | 1 | `select_related("classroom")`: the classroom comes in the same query (a JOIN) |

Without the prefetch, the teacher list ran 6 queries for 5 teachers (one per teacher), and the test caught it. On a single detail page, prefetching gives the same count as lazy loading, because one object needs one query per relation either way. So the classroom detail has no prefetch: it would add a line without saving a query. The test pins its count of 3.

`distinct=True` in the counts matters: a school's teachers are reached through classrooms, so a teacher in two rooms would otherwise be counted twice.

### Tests and tooling
- `tests/test_logic.py` unit-tests Part 1 and the Part 3 demo with the standard library's `unittest` (`python -m unittest discover -s tests -v` from `backend/`): every docstring example and edge case, as named, table-driven tests. The exercise folders start with a digit, so each `main.py` is loaded by its file path; the idempotency demo is loaded fresh for every test, because it keeps its payments in module-level state. The `assert` block at the bottom of each `main.py` stays, so one exercise can still be run and checked on its own.
- Two API test files. `apis/tests.py` uses DRF's in-process test client: CRUD, every filter, every detail field, validation, query counts. `apis/test_e2e.py` starts the real app on a free port (`LiveServerTestCase`) and sends real HTTP requests with Basic auth through Python's `urllib`, the way curl or Postman would, so it also covers the network stack, authentication headers and content negotiation. Three choices in it:
  - `host = "127.0.0.1"`: on Windows, `localhost` tries IPv6 first and waits about 2 s per request before falling back.
  - A test-only MD5 password hasher (`override_settings`): Basic auth hashes the password on every request, and Django's real hasher is slow on purpose. This took the file from about 65 s to 2 s. It applies to these tests only.
  - Filter results are checked with `assertCountEqual`, which counts duplicates, so a filter that returns a row twice fails.
- JSON is the first renderer (the starter listed the browsable HTML renderer first). With HTML first, curl and Postman (`Accept: */*`) got the HTML page, and a delete answered `200` instead of `204`, because the HTML renderer rewrites 204 to 200. Browsers still get the browsable page because they ask for `text/html`. `ContentNegotiationTests` pins both.
- `ruff.toml` ignores `RUF012`, because Django and DRF declare `Meta.fields` as plain class-level lists by design. It also skips `apis/migrations`, because Django generates those. The starter didn't pass ruff as shipped, so I formatted it first, in a commit of its own that changes no behaviour.

## Review notes: kept on purpose

A pre-ship review raised these. Each was weighed and left as it is:
- Each viewset repeats `if self.action == "retrieve": return <Detail>Serializer`. It is DRF's documented way to pick a serializer per action, and four short copies are easier to read than a shared mixin.
- `first_name`, `last_name` and `gender` are listed in several serializers and filters. The models share them through the abstract `Person` base; the explicit field lists keep each API shape readable on its own.
- `apis/admin.py` is the starter's empty file. The admin site is not part of the brief.
- `StudentViewSet` uses `select_related("classroom")` for every action, so the list also joins the classroom table it does not show. The list is still one query, and limiting the join to the detail page would add a branch to save nothing measurable.
- The starter's files were reformatted by ruff, in their own commit, so the real changes stay easy to find.

## Production notes

This runs as Swift shipped it: a local dev setup. These are the known gaps and what production would change. Nothing here was changed in code, so the project still clones and runs as given.

### Django 5.0.4 is pinned and has known security fixes after it
- The brief pins `requirements.txt`, so Django stays at 5.0.4. Later 5.0.x releases fixed security issues, for example:
  - [5.0.7](https://www.djangoproject.com/weblog/2024/jul/09/security-releases/): directory traversal in `Storage.save()`, username enumeration by timing, `urlize` denial-of-service.
  - [5.0.8](https://www.djangoproject.com/weblog/2024/aug/06/security-releases/): SQL injection in `QuerySet.values()` / `values_list()` on JSON fields, `floatformat` memory exhaustion.
  - [5.0.9](https://www.djangoproject.com/weblog/2024/sep/03/security-releases/), [5.0.11](https://www.djangoproject.com/weblog/2025/jan/14/security-releases/), [5.0.14](https://www.djangoproject.com/weblog/2025/apr/02/security-releases/).
- This code uses none of `urlize`, `floatformat`, `values()` / `values_list()`, `JSONField` or `GenericIPAddressField` (searched).
- One does reach this project: CVE-2025-27556, a denial-of-service in Django's `LoginView` on Windows. The browsable API's `/api-auth/login/` uses that view.
- Production: upgrade to a supported Django release (5.0.14 is the last 5.0.x release found), then rerun the tests.

### `manage.py check --deploy` reports 7 warnings
All come from the starter's dev settings:
- `DEBUG = True` (W018) and an empty `ALLOWED_HOSTS` (W020).
- A `django-insecure-` `SECRET_KEY` committed in `settings.py` (W009). It is the starter's dev key, so nothing real leaks, but production reads a long random key from an environment variable.
- No HTTPS hardening: `SECURE_HSTS_SECONDS` (W004), `SECURE_SSL_REDIRECT` (W008), `SESSION_COOKIE_SECURE` (W012), `CSRF_COOKIE_SECURE` (W016).
- Related: Basic auth sends the password with every request, so it is only safe over HTTPS.

### Two simultaneous duplicate creates: the second gets a 500
- A normal duplicate `short_name` gets a clean `400` from the serializer's unique check.
- If two requests with the same `short_name` both pass that check before either saves, the database's unique constraint rejects the second, and it answers `500` instead of `400`. DRF's exception handler only converts its own exceptions, `Http404` and `PermissionDenied`, so `IntegrityError` is not turned into a 400. Reproduced by saving a rival school between validation and save.
- The data stays correct: the database constraint still blocks the duplicate. Only the status code is wrong. The same race applies to Classroom's unique (school, grade, room).
- Not fixed on purpose: it needs two requests at the same moment. Production fix: a custom exception handler that maps `IntegrityError` to `400`, with a test that forces the race.

### Also not done for a local exam
- No rate limiting (pagination: see "No pagination" above). Production: DRF throttles (`AnonRateThrottle`, `UserRateThrottle`).
