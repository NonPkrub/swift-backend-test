# Backend progress

The log for this half. It ships with the backend repo. Read it at the start of a session and update it before stopping: rewrite **Now**, tick **Done**, and add one **Log** line, newest first.

## Now
- Parts 1-3 done (tickets 01-04), incl. the candidate's read-aloud check on ACID and indexing.
- **Backend complete** (tickets 01-09). 74 tests (62 API + 12 end-to-end over real HTTP), constant query counts pinned per endpoint, README run steps verified in a fresh clone of the split, NOTES covers every decision. Bug hunt 12-02: two rounds clean; the grader walkthrough found one login redirect bug (fixed) and five README gaps (fixed). `split/backend` must be re-split to carry these commits. Next for this half: pre-ship review (ship/02) on Friday.
- Tickets: `.scratch/backend-exam/issues/` in the workspace. Spec: `.scratch/backend-exam/spec.md`.

## Done
- [x] Part 1 `find_tailing_zeroes`: counts factors of 5, never builds n!; 0 → 0, negative → docstring message.
- [x] Part 1 `find_max_index`: one pass, first max wins; empty → docstring message.
- [x] Part 1 `number_to_thai`: two groups (millions, rest) read by one function; 0-10,000,000
- [x] Part 1 `number_to_roman`: greedy over a 13-entry table with the subtractive pairs; 1-3999
- [x] Part 2 ACID, indexing (SQL claims checked with EXPLAIN on a scratch Postgres)
- [x] Part 3 idempotency (runnable `3_api_concept/1_idempotency/main.py`), JSON vs Protobuf
- [x] Part 4 School, Classroom, Teacher, Student APIs at `/api/v1/{schools,classrooms,teachers,students}/` (CRUD, filters, nested detail, counts)
- [x] Part 4 query-count tests, README run steps, NOTES (ticket 09)

## Decided
- Each logic file ends with an `if __name__ == "__main__":` assert block (docstring examples plus edges).
- Bad input returns a message string in the docstring's style; nothing raises.
- Thai: 0-10,000,000 inclusive. เอ็ด only after a higher digit in the same group below ล้าน (1,000,001 = หนึ่งล้านหนึ่ง).
- Roman: 1-3999; 0 → `number can not be zero`; above 3999 → `number can not more than 3999`.
- Parts 2 and 3 are answered in Thai, with technical terms in English.
- Django: Classroom is the only owner of School (ADR 0001). Deleting a Classroom sets students' classroom to NULL; deleting a School cascades to its classrooms.

## Log
- 12-02: grader walkthrough. Fresh clone of `split/backend`, README run steps 1-6 on Windows (uv, Git Bash, PowerShell), then a live `runserver` driven with curl + Basic auth: 85 requests over every endpoint, filter, PUT/PATCH and both deletes, all matching api_exam.md; session login with CSRF; all 9 browsable pages. README gained five notes: a no-uv install, `winpty` for `createsuperuser` in Git Bash, the JSON-only browsable form, Thai bodies from Git Bash curl via a file, stopping the server before step 4.
- 12-02: bug: a login opened at `/api-auth/login/` without `?next=` landed on `/accounts/profile/` (404 debug page). `LOGIN_REDIRECT_URL = "v1:api-root"`; test `test_login_page_opened_directly_lands_on_the_api` (4098310).
- 12-02: bug hunt round 2 clean. Browsable HTML on all 9 pages, Thai names through URL-encoded filters, empty details (0 counts, [] lists), length limits (400), read-only fields ignored on write, session login + CSRF (403 without token). PUT/PATCH semantics recorded in NOTES (spec says only "update").
- 12-02: bug hunt round 1 clean. Spec walked endpoint by endpoint against real responses; 404 on unknown and overflow ids, 400 on bad filter ids/genders, SET_NULL/CASCADE, M2M replace. Part 1 cross-checked by brute force (tailing zeros vs real n! 0-299, max index vs list.index(max), Roman round-trip 1-3999, 22 hand-worked Thai readings). e2e grew to 12 table-driven tests covering every spec endpoint (6230dec); a test-only MD5 hasher took it from 65 s to 2 s; filter results compared as lists so a missing distinct fails (mutation-checked).
- 12-01 night: e2e harness: `apis/test_e2e.py` (LiveServerTestCase + stdlib urllib, real HTTP + Basic auth). One smoke test (401, create, list, delete 204). `host = 127.0.0.1` cut it from 11.2 s to 3.2 s (Windows localhost tries IPv6 first). Full e2e cases are for 12-02.
- 12-01 night: NOTES gained Production notes (Django CVEs after 5.0.4, 7 `check --deploy` warnings, the duplicate-create race that answers 500). Researched and reproduced; the race is noted, not fixed (user's call).
- 12-01 night: blast radius. Starter lint-fix proven AST-identical (only unused imports dropped). Found and fixed (test-first): HTML renderer listed first made curl/Postman get HTML and a delete answer 200; JSON is now first, browsers still get the browsable page.
- 12-01 night: ticket 09. Query counts pinned (each proven to fail with its optimisation removed); DRF login pages at /api-auth/ for the browsable API; removed the classroom-detail prefetch (saved no query on a single object).
- 12-01 night: candidate walked through ACID and indexing (/teach) and confirmed they can explain both aloud; ticket 03 closed.
- 12-01 night: tickets 05-08 done test-first. Starter ruff-formatted first (it failed lint as shipped). Tests send `Accept: application/json` (the browsable renderer comes first and masks 204s). `ruff.toml` ignores RUF012 (Django `Meta.fields`) and skips migrations. Student school filter has no `distinct` (one classroom per student, so no duplicate rows).
- 12-01 night: tickets 01-04 done. Thai and Roman test-first; Thai 1,000,001 = หนึ่งล้านหนึ่ง kept and recorded in NOTES.md (common rule would say เอ็ด). Parts 2-3 answered in Thai with English terms.
- 12-01: Python 3.10.20 venv (uv) with Django 5.0.4, DRF 3.15.1, django-filter 24.2 and ruff. Tailing zeros and max index done test-first.
