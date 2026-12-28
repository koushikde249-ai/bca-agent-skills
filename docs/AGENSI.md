# BCA Agent Skills

16 study, career and lab skills for Bengali and English speakers. Version 1.4.0, MIT license.

Select a skill by name, or copy the full folder of each skill you want into your agent's local skills directory. Keep its SKILL.md, references and scripts together.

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
| dsa-tutor | Trace binary search with repeated values. |
| python-lab-helper | পাইথন প্রোগ্রামের ভুল বোঝাও। |
| c-cpp-lab-helper | Explain a C pointer or C++ container error. |
| operating-systems-tutor | Check my round robin timeline. |
| computer-networks-tutor | Explain IPv4 subnetting using a /26. |
| financial-management-tutor | Show the calculation for working capital. |
| college-project-mentor | Plan a two-week library project demo. |
| placement-preparation | Interview me about my actual project contributions. |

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

## Code judge

From a Java, PHP, SQL, DSA, Python or C/C++ skill folder run `python3 scripts/judge.py python` to preview sample cases. Replace `python` with `java`, `php`, `sql`, `c` or `cpp` as appropriate. Use `--cases cases.json` for 3–20 objects in a JSON list. Each needs `kind` (normal, boundary or invalid), `stdin` and `expected` strings. Include all three kinds. Java uses Main and SQLite uses fixture SQL as input with JSON arrays as output.

Each exact stdout match earns one point. A final newline is optional. Never execute untrusted code in chat or directly on a host. The optional runner requires an operator-verified local Linux Docker daemon with gVisor and a trusted local image. See the repository's docs/JUDGE.md before using it. With no verified sandbox keep the preview and no score.

## Pack contents

The local builder creates `dist/bca-agent-skills-v1.4.0-agensi.zip` with 16 skill folders, five reference files, four progress helpers, two notes helpers, six judge helpers, this README and the MIT license. Rebuild with `python3 scripts/package.py` from source and compare the printed SHA-256 digest. Keep private files outside the pack. Local checks do not establish marketplace acceptance.
