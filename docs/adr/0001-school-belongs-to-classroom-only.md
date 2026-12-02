# School belongs to Classroom only

Only a Classroom stores its School; a Teacher's or Student's School is derived through their Classroom(s), so "filter teachers by school" means "teaches at least one room there" (distinct). We chose this over also giving Teacher/Student a direct School because two copies of the same fact can disagree and need extra validation, and the spec gives people only name, surname and gender.

## Consequences

- A Teacher with no Classrooms, or a Student whose Classroom was removed, has no School.
- Deleting a Classroom unassigns its Students (`SET_NULL`) rather than deleting them; deleting a School deletes its Classrooms.
