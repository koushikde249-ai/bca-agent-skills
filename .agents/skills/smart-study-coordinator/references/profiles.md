# University and semester scope

Start from [the MAKAUT template](makaut-bca.json) only if the student selects it. It contains **no verified curriculum**. Keep profiles session-only unless the student chooses a private local file. Never bundle a student's copy. Use a separate profile for each university, program and edition.

Ask for the student-provided official syllabus and relevant page. Compare the issuing institution, program, edition, term and subject against the original. If anything conflicts, leave that row out and request the missing evidence. Keep coverage marked incomplete. Never infer missing semesters, course codes, dates or marks.

Add the exact `edition` string at the top level. Within `subjects` add one row per subject with these fields.

| Key | Meaning |
| --- | --- |
| `semester`, `subject` | Exact printed term and subject strings |
| `term_source`, `course_source`, `edition_source` | Each is an evidence object with `file`, a short exact `quote` including the value, and `page` if paginated |
| `official_source_checked` | Set true only after verifying the official document and matching its scope |
| `exam_date`, `exam_kind` | Optional ISO date. Use `personal` for a study target. Use `official` only after checking the issued timetable and adding `exam_source` with subject and ISO date together. Omit unsupported formats. |

Use `python3 scripts/notes.py profile my-course.json syllabus.txt timetable.txt` with only the relevant local text files. Preserve page breaks with a form feed between pages. The check compares excerpts, not authority. For PDFs inspect the actual pages manually. Apply only rows matching the student's edition and term. Use personal dates solely for planning.
