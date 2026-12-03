# Backend progress

How this half was built, in order. Decisions with their reasons are in `NOTES.md`; how to run everything is in `README.md`.

## Status
- All four parts are done: Part 1 logic tests, Part 2 database concepts, Part 3 API concepts, Part 4 REST API.
- 74 tests: 62 API tests through DRF's test client and 12 end-to-end tests over real HTTP. Every Part 1 file and the Part 3 demo also check themselves when run.
- Query counts are pinned per endpoint, so lists do not grow an extra query per row.
- The README run steps were checked in a fresh clone on Windows (uv, Git Bash and PowerShell).

## Done
- [x] Part 1 `find_tailing_zeroes`: counts factors of 5, never builds n!; 0 → 0, negative → docstring message.
- [x] Part 1 `find_max_index`: one pass, first max wins; empty → docstring message.
- [x] Part 1 `number_to_thai`: two groups (millions, rest) read by one function; 0-10,000,000.
- [x] Part 1 `number_to_roman`: greedy over a 13-entry table with the subtractive pairs; 1-3999.
- [x] Part 2 ACID and indexing (SQL claims checked with `EXPLAIN` on a scratch PostgreSQL).
- [x] Part 3 idempotency (runnable `3_api_concept/1_idempotency/main.py`) and JSON vs Protocol Buffers.
- [x] Part 4 School, Classroom, Teacher and Student APIs at `/api/v1/{schools,classrooms,teachers,students}/`: CRUD, filters, nested detail, counts.
- [x] Part 4 query-count tests, end-to-end tests, README run steps, NOTES.

## Decided
- Each logic file ends with an `if __name__ == "__main__":` assert block (docstring examples plus edges).
- Bad input returns a message string in the docstring's style; nothing raises.
- Thai: 0-10,000,000 inclusive. เอ็ด only after a higher digit in the same group below ล้าน (1,000,001 = หนึ่งล้านหนึ่ง).
- Roman: 1-3999; 0 → `number can not be zero`; above 3999 → `number can not more than 3999`.
- Parts 2 and 3 are answered in Thai, with technical terms in English.
- Classroom is the only model that stores a School (`docs/adr/0001-school-belongs-to-classroom-only.md`). Deleting a Classroom sets its students' classroom to null; deleting a School deletes its classrooms.

## Log
- 12-04: `tests/test_logic.py`, a `unittest` file for Part 1 and the Part 3 demo (7 tests, every docstring example and edge case); README and NOTES name the command. Proven to fail when `IV` is removed from the Roman table (4 gave `IIII`, 1994 gave `MCMXCIIII`).
- 12-02: pre-ship review. Spec review against the brief, the API spec and the question images found nothing missing or wrong. Standards review: the two test-helper copies were merged, the end-to-end test choices are now in NOTES, and the findings kept on purpose are listed in NOTES with reasons.
- 12-02: fresh-clone walkthrough. README steps on Windows, then a live server driven with curl and Basic auth: 85 requests over every endpoint, filter, PUT/PATCH and both deletes, all matching `api_exam.md`; session login with CSRF; all 9 browsable pages. The README gained five notes (an install without uv, `winpty` for `createsuperuser` in Git Bash, the JSON-only browsable form, sending Thai bodies from a file in Git Bash, stopping the server before the tests).
- 12-02: bug fixed. A login opened at `/api-auth/login/` without `?next=` went to `/accounts/profile/`, a 404. `LOGIN_REDIRECT_URL` now points at the API root; `test_login_page_opened_directly_lands_on_the_api` covers it.
- 12-02: two bug-hunting rounds, both clean. Every endpoint walked against real responses; 404 on unknown and overflow ids; 400 on bad filter values; SET_NULL and CASCADE; M2M replace on update. Part 1 cross-checked by brute force (trailing zeros against real n! for 0-299, max index against `list.index(max)`, every Roman numeral 1-3999 round-tripped, 22 Thai readings worked by hand). The end-to-end tests grew to cover every endpoint; a test-only password hasher took them from 65 s to 2 s.
- 12-01: end-to-end test harness added (`LiveServerTestCase` and `urllib`). Pinning the host to `127.0.0.1` cut it from 11.2 s to 3.2 s.
- 12-01: NOTES gained Production notes: Django security fixes after 5.0.4, the 7 `check --deploy` warnings, and the duplicate-create race that answers 500 (reproduced, documented, not fixed).
- 12-01: bug fixed. With the HTML renderer listed first, curl and Postman got HTML and a delete answered 200. JSON is now first; browsers still get the browsable page.
- 12-01: query counts pinned, each proven to fail with its optimisation removed. DRF's login pages added at `/api-auth/`.
- 12-01: School, Classroom, Teacher and Student APIs built test-first. The starter was ruff-formatted first, because it failed lint as shipped.
- 12-01: Parts 1-3 done. Thai and Roman written test-first; Parts 2 and 3 answered in Thai with English terms.
- 12-01: Python 3.10 venv (uv) with Django 5.0.4, DRF 3.15.1, django-filter 24.2 and ruff. Trailing zeros and max index done test-first.
