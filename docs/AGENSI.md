# BCA Agent Skills

Six study and lab skills for Bengali and English speakers. Version 1.2.0, MIT license.

Select a skill by name, or copy the full folder of each skill you want into your agent's local skills directory. Keep its SKILL.md and any scripts together.

| Skill | Example request |
| --- | --- |
| java-lab-helper | Write and test a Java program that checks for a prime number. |
| php-mysql-debugger | Explain why my PHP login form sends headers too early. |
| sql-lab-helper | Show an unmatched row with LEFT JOIN using temporary tables. |
| syllabus-tutor | My unit covers keys and joins. Teach one topic at a time in Bengali. |
| exam-preparation | Make a 10-mark mock test on my uploaded unit. Wait for my answers. |
| viva-practice | বাংলায় DBMS ভাইভা নাও। একবারে একটি প্রশ্ন করো। |

Supply course materials for syllabus-specific work. Use redacted examples and disposable databases. Execution requires a suitable local runtime and permission to run commands. Check which examples your agent actually executed.

## Private progress

Study skills work without storage. On your own local machine, from the folder of any study skill, use Python 3.9+ with SQLite. Replace `python3` with `py -3` on Windows. Skip this feature in remote sessions.

```sh
python3 scripts/progress.py enable --consent
python3 scripts/progress.py record "Keys" --completed
python3 scripts/progress.py record "Joins" --weak --score 3 5 --revision 2027-01-15
python3 scripts/progress.py show
python3 scripts/progress.py export
```

All three use the same local history in `~/.bca-agent-skills/`. Records and JSON exports are unencrypted. Keep them out of chats and shared folders. Use `reset --confirm` to clear history or `delete --confirm` to remove the database and disable tracking. Delete exported copies separately.
