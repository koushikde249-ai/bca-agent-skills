# BCA Agent Skills

Eight study and lab skills for Bengali and English speakers. Version 1.3.0, MIT license.

Select a skill by name, or copy the full folder of each skill you want into your agent's local skills directory. Keep its SKILL.md and references and scripts together.

| Skill | Example request |
| --- | --- |
| java-lab-helper | Write and test a Java program that checks for a prime number. |
| php-mysql-debugger | Explain why my PHP login form sends headers too early. |
| sql-lab-helper | Show an unmatched row with LEFT JOIN using temporary tables. |
| syllabus-tutor | My unit covers keys and joins. Teach one topic at a time in Bengali. |
| exam-preparation | Make a 10-mark mock test on my uploaded unit. Wait for my answers. |
| viva-practice | বাংলায় DBMS ভাইভা নাও। একবারে একটি প্রশ্ন করো। |
| smart-study-coordinator | Teach keys, then run an oral quiz and plan a review. |
| study-notes-generator | Create cited revision notes from my supplied chapter. |

Supply course materials for syllabus-specific work. Use redacted examples and disposable databases. Execution requires a suitable local runtime and permission to run commands. Check which examples your agent actually executed.

## Private progress

Study skills work without storage. On your own local machine, from the folder of syllabus-tutor, exam-preparation, viva-practice or smart-study-coordinator, use Python 3.9+ with SQLite. Replace `python3` with `py -3` on Windows. Skip this feature in remote sessions.

```sh
python3 scripts/progress.py enable --consent
python3 scripts/progress.py record "Keys" --completed
python3 scripts/progress.py record "Joins" --weak --score 3 5 --revision 2027-01-15
python3 scripts/progress.py show
python3 scripts/progress.py plan
python3 scripts/progress.py notebook
python3 scripts/progress.py export --all
```

All four use the same local history in `~/.bca-agent-skills/`. Records and JSON exports are unencrypted. Keep them out of chats and shared folders. Use `reset --confirm` to clear history or `delete --confirm` to remove the database and disable tracking. Delete exported copies separately.

Review the coordinator’s references for the optional notebook and incomplete MAKAUT profile. Supply official material for each term. The notes reference explains checked text quotations, Markdown, HTML and optional local PDF printing. Hosts control which skills can be invoked. The installer and setup doctor live in the source repository.
