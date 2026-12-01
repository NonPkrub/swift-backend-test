# Backend progress

The log for this half. It ships with the backend repo. Read it at the start of a session and update it before stopping: rewrite **Now**, tick **Done**, and add one **Log** line, newest first.

## Now
- Next: Thai number reading, Roman numerals, then the written answers for Parts 2 and 3.
- Tickets: `.scratch/backend-exam/issues/` in the workspace (01-09). Spec: `.scratch/backend-exam/spec.md`.

## Done
- [x] Part 1 `find_tailing_zeroes`: counts factors of 5, never builds n!; 0 → 0, negative → docstring message.
- [x] Part 1 `find_max_index`: one pass, first max wins; empty → docstring message.
- [ ] Part 1 `number_to_thai`
- [ ] Part 1 `number_to_roman`
- [ ] Part 2 ACID, indexing
- [ ] Part 3 idempotency, JSON vs Protobuf
- [ ] Part 4 School, Classroom, Teacher, Student APIs, plus query-count tests, README and NOTES

## Decided
- Each logic file ends with an `if __name__ == "__main__":` assert block (docstring examples plus edges).
- Bad input returns a message string in the docstring's style; nothing raises.
- Thai: 0-10,000,000 inclusive. เอ็ด only after a higher digit in the same group below ล้าน (1,000,001 = หนึ่งล้านหนึ่ง).
- Roman: 1-3999; 0 → `number can not be zero`; above 3999 → `number can not more than 3999`.
- Parts 2 and 3 are answered in Thai, with technical terms in English.
- Django: Classroom is the only owner of School (ADR 0001). Deleting a Classroom sets students' classroom to NULL; deleting a School cascades to its classrooms.

## Log
- 12-01: Python 3.10.20 venv (uv) with Django 5.0.4, DRF 3.15.1, django-filter 24.2 and ruff. Tailing zeros and max index done test-first.
