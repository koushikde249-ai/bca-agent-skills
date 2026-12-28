# BCA Agent Skills

Six free, open-source skills for Bachelor of Computer Applications students. Learn from your own syllabus, practise a viva, prepare for written exams or debug a lab assignment in English or বাংলা.

[**v1.2.0**](https://github.com/koushikde249-ai/bca-agent-skills/releases/tag/v1.2.0) · [MIT license](LICENSE) · [Changes](CHANGELOG.md) · [Contributor guide](CONTRIBUTING.md)

## Quick start

1. Download and extract the repository ZIP, or clone the repository with Git. Open a terminal in the folder containing this README and `scripts`.
2. Run the installer with Python 3.9 or later. It needs no package manager, account, network connection or API key.
3. Enter the agent name, choose an existing project folder or type `user` for all local projects, then select skill numbers such as `1 6` or type `all`.
4. Open the **target project** in your agent and start a fresh session. Try a prompt from the table below.

**macOS or Linux**

```sh
python3 scripts/install.py
```

**Windows PowerShell**

```powershell
py -3 scripts/install.py
```

**বাংলায় শুরু করুন** — ফোল্ডার খুলে উপরের কমান্ড চালান। এজেন্টের নাম, প্রজেক্টের ফোল্ডার এবং স্কিলের নম্বর দিন। সবগুলো নিতে `all` লিখুন। পুরোনো ফাইল রাখতে Enter চাপুন। পড়াশোনার তথ্য সংরক্ষণ শুরুতে বন্ধ থাকে।

To preview a specific installation, replace the example folder with your project folder. Remove `--dry-run` to install. On Windows, substitute `py -3` for `python3` in the remaining commands.

```sh
python3 scripts/install.py --agent codex --project "../My Lab" --skills java-lab-helper viva-practice --dry-run
python3 scripts/install.py --agent claude --user --skills all
```

The installer copies only the selected instructions and any bundled progress helper. Identical files stay unchanged. Each differing file requires its own **yes**. Enter, no or closed input skips that file and yields a nonzero exit code. Review the per-file log after a partial install. Linked directories inside the chosen destination are refused. No agent configuration is edited.

Prefer a manual setup? Copy each selected folder from `.agents/skills/` into a destination below. For local tracking, also copy [progress.py](scripts/progress.py) into `scripts/` inside each selected study skill. The [Agensi pack guide](docs/AGENSI.md) covers the preassembled folders. If your agent already reads this checkout's `.agents/skills/`, you can use it directly.

## Choose a skill

| Skill | Try asking |
| --- | --- |
| [java-lab-helper](.agents/skills/java-lab-helper/SKILL.md) | Write a Java lab program to check for primes. Test 1, 17 and invalid input. Show the output you actually observed. |
| [php-mysql-debugger](.agents/skills/php-mysql-debugger/SKILL.md) | My PHP search fails on O'Brien. Explain why and fix my mysqli query using prepared statements. |
| [sql-lab-helper](.agents/skills/sql-lab-helper/SKILL.md) | Using a temporary database, compare INNER JOIN and LEFT JOIN for a student with no marks. |
| [syllabus-tutor](.agents/skills/syllabus-tutor/SKILL.md) | আমার সিলেবাসে Method Overloading আর Overriding আছে। বাংলায় একবারে একটি বিষয় পড়াও। “Next Topic” না বলা পর্যন্ত অপেক্ষা করো। |
| [exam-preparation](.agents/skills/exam-preparation/SKILL.md) | My unit covers keys and normalization. Give me a 10-mark mock test and wait for my answers before grading. |
| [viva-practice](.agents/skills/viva-practice/SKILL.md) | DBMS নিয়ে তিনটি ভাইভা প্রশ্ন করো। একবারে একটি করে জিজ্ঞেস করো। শেষে নম্বর আর দুর্বল বিষয়গুলো জানাও। |

Use the PHP debugger for application bugs and the SQL helper for standalone queries. For oral practice choose viva, even when the subject is Java. A tutor lesson pauses for questions. Exam preparation labels practice questions separately from questions found in uploaded papers. Share only redacted code and course materials you can share. Review generated answers and check which commands the agent actually ran.

## Compatibility and installation paths

These are local directories relative to your project or your home folder (`~`). The agent links point to official documentation checked on 28 December 2026. A shared directory can make the same skill visible to multiple agents. Prefer one copy per skill.

| Agent and installer name | Project | Personal | Agent test status |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) · `claude` | `.claude/skills` | `~/.claude/skills` | Untested |
| [Codex](https://developers.openai.com/codex/skills) · `codex` | `.agents/skills` | `~/.agents/skills` | Partially tested |
| [Cursor](https://cursor.com/docs/context/skills) · `cursor` | `.cursor/skills` | `~/.cursor/skills` | Untested |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) · `copilot` | `.github/skills` | `~/.copilot/skills` | Untested |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) · `gemini` | `.gemini/skills` | `~/.gemini/skills` | Untested |
| [Google Antigravity](https://antigravity.google/docs/skills/) · `antigravity` | `.agents/skills` | `~/.gemini/config/skills` | Untested |

- **Verified** requires observed discovery and a successful task in that agent. No full agent run is claimed for this release.
- **Partially tested** means limited direct evidence. On macOS, Codex CLI 0.180.0-alpha.5.1 listed all six as enabled repository skills in a fresh test project through `skills/list`. No model was invoked.
- **Untested** means the agent itself was not exercised. The installer was tested against temporary project and home folders for every row on macOS. The [Windows and Linux CI jobs](https://github.com/koushikde249-ai/bca-agent-skills/actions/runs/52207071432) passed.

The skills use the [Agent Skills specification](https://agentskills.io/specification). Availability depends on your agent version, trust settings and session type. Personal installs on your computer may be unavailable to hosted agents. The project is free. Your chosen agent may have its own pricing.

## Optional study history

Tracking starts **off**. The tutor, exam and viva skills work without it. To opt in, run these commands yourself in the repository root or inside an installed study skill folder on your own computer. The example dates and marks are illustrative.

```sh
python3 scripts/progress.py status
python3 scripts/progress.py enable --consent
python3 scripts/progress.py record "Keys" --completed
python3 scripts/progress.py record "Joins" --weak --score 1.5 3 --revision 2027-01-15
python3 scripts/progress.py show
python3 scripts/progress.py export
```

Each record appends a dated observation. Revision dates are for your next review. New entries preserve earlier scores. For example, after a viva, ask for a practice plan for the weak topics you choose. An agent should confirm the exact entry before recording it. Keep private history out of remote model sessions.

All three helpers share one **unencrypted** SQLite file at `~/.bca-agent-skills/bca-progress.sqlite3`. Export creates a new JSON file alongside it. No sync or telemetry is built in. Keep this directory out of cloud backups if you need strictly local storage. Avoid names, IDs, answers and credentials. The repository ignores these filenames and the pack builder excludes them.

| To do this | Run locally |
| --- | --- |
| Clear all entries and keep tracking enabled | `python3 scripts/progress.py reset --confirm` |
| Remove the database and disable tracking | `python3 scripts/progress.py delete --confirm` |

Exports are independent backups. Remove them separately if you want to erase all copies. Removing the skill folders alone keeps your history.

## Troubleshooting

- **Python command missing** — Install [Python 3](https://www.python.org/downloads/) with SQLite support. Check `python3 --version` or `py -3 --version`. Use a UTF-8 terminal for Bengali text.
- **No skill appears** — Check for exactly `<destination>/<skill-name>/SKILL.md`. Open the target project, check workspace trust and skills settings, then restart the agent. Try naming the skill explicitly. Check for duplicates in personal folders and shared aliases.
- **Installer skipped a file** — Back up your changes before answering yes. A linked path needs a real directory. Use a writable project instead of administrator privileges.
- **Java, PHP or SQL unavailable** — Check `javac -version`, `java -version` and `php -v`. On macOS, check `/Library/Java/JavaVirtualMachines/` and `/Applications/XAMPP/xamppfiles/bin/php`. SQLite differs from MySQL. Use disposable data, prepared statements and `utf8mb4` for Bengali text in MySQL.
- **Tracking disabled or unreadable** — Confirm the current OS user and `status`. Back up a damaged file before repair. Repeating `enable` will never overwrite it.

## Development

```sh
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for test coverage, skipped runtimes and the ZIP layout.
