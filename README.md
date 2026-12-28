<p align="center">
  <img src="https://geeduzbsatvodnlijqfs.supabase.co/storage/v1/object/public/product-media/1b955d31-2f04-46f3-9cbc-152b25553443/1798400958442.png" width="104" height="104" alt="BCA Agent Skills logo">
</p>

<h1 align="center">BCA Agent Skills</h1>

<p align="center">
  <strong>Practise coding labs, prepare for exams and rehearse your viva in English or বাংলা.</strong>
</p>

<p align="center">
  <a href="https://github.com/koushikde249-ai/bca-agent-skills/releases/latest"><img alt="Latest GitHub release" src="https://img.shields.io/github/v/release/koushikde249-ai/bca-agent-skills?color=087e91"></a>
  <a href="https://github.com/koushikde249-ai/bca-agent-skills/actions/workflows/test.yml"><img alt="GitHub Actions validation and tests" src="https://github.com/koushikde249-ai/bca-agent-skills/actions/workflows/test.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/koushikde249-ai/bca-agent-skills?color=087e91"></a>
  <a href="https://www.python.org/downloads/"><img alt="Installer requires Python 3.9 or later" src="https://img.shields.io/badge/Python-3.9%2B-306998"></a>
  <a href="https://github.com/koushikde249-ai/bca-agent-skills"><img alt="GitHub stars" src="https://img.shields.io/github/stars/koushikde249-ai/bca-agent-skills?color=d69e2e"></a>
</p>

<p align="center">
  <a href="https://github.com/koushikde249-ai/bca-agent-skills/releases/latest"><img alt="Download Latest Release" src="https://img.shields.io/badge/Download_Latest_Release-087e91?style=for-the-badge&amp;logo=github&amp;logoColor=white"></a>
</p>

<p align="center">
  <a href="#installation">Install</a> · <a href="#six-skills">Skills</a> · <a href="#demo">Demo</a> · <a href="#compatibility">Compatibility</a> · <a href="#study-progress">Study progress</a> · <a href="https://www.agensi.io/skills/bca-agent-skills-coding-viva-exam-prep">Agensi</a>
</p>

BCA Agent Skills gives your AI coding assistant six free, open-source teaching guides for **Bachelor of Computer Applications (BCA)** coursework. Each `SKILL.md` file tells the assistant how to approach a task, when to pause for your answer and how to report what it actually tested.

Bring a lab problem, a syllabus or a past paper. You can ask for a hint before the solution, work through one topic at a time or practise explaining your own code aloud.

## Installation

### 1. Download and extract

Open the [latest release](https://github.com/koushikde249-ai/bca-agent-skills/releases/latest) and choose **Source code (zip)** under **Assets** for the installer. Extract it, then open a terminal in the folder containing `README.md` and `scripts/`. A Git clone works too.

The separate [v1.2.0 skill pack](https://github.com/koushikde249-ai/bca-agent-skills/releases/download/v1.2.0/bca-agent-skills-v1.2.0-agensi.zip) contains ready-to-copy skill folders for [manual installation](docs/AGENSI.md).

### 2. Run the installer

Use [Python 3.9 or later](https://www.python.org/downloads/). The installer runs offline with the Python standard library and needs no account or API key.

| Platform | Terminal command |
| --- | --- |
| Windows PowerShell | `py -3 scripts/install.py` |
| macOS Terminal | `python3 scripts/install.py` |
| Linux terminal | `python3 scripts/install.py` |

### 3. Choose your agent and skills

Enter an [agent name](#compatibility), then the path to an **existing project folder** or `user` for all local projects. Type skill numbers such as `1 6` or enter `all`. Open the target project in your agent and start a fresh session.

**বাংলায় শুরু করুন** — আপনার এজেন্টের নাম, প্রজেক্টের ফোল্ডার এবং স্কিলের নম্বর দিন। সবগুলো নিতে `all` লিখুন। পুরোনো ফাইল রাখতে Enter চাপুন। তারপর নতুন চ্যাটে বাংলায় প্রশ্ন করুন।

<details>
<summary><strong>Preview changes, choose individual skills or install manually</strong></summary>

Replace the example path with your project folder. Remove `--dry-run` to install. Throughout this guide, Windows users can replace `python3` with `py -3`.

```sh
python3 scripts/install.py --agent codex --project "../My Lab" --skills java-lab-helper viva-practice --dry-run
```

To install all six for your local Claude Code user, run the following command.

```sh
python3 scripts/install.py --agent claude --user --skills all
```

The installer copies only the selected instructions and bundled helpers. It leaves identical files and agent settings alone. Replacing a changed file requires a separate **yes** each time. Enter, no or closed input skips the file and returns a nonzero exit code. Check the log for partial installs. Linked paths inside the destination are refused.

For manual setup from source, copy the selected folders from `.agents/skills/` into the directory listed under [Compatibility](#compatibility). For tracking, also copy [progress.py](scripts/progress.py) into `scripts/` inside each selected study skill. Agents that already discover this checkout's `.agents/skills/` can use it directly.

</details>

## Six skills

Pick the skill that matches what you want to do. For example, use the Java helper to test a program and viva practice to rehearse explaining it.

| Skill | What you can practise | Example prompt |
| --- | --- | --- |
| [java-lab-helper](.agents/skills/java-lab-helper/SKILL.md) | Write and test Java programs | Check whether a number is prime. Test 1, 17 and invalid input. Show what actually ran. |
| [php-mysql-debugger](.agents/skills/php-mysql-debugger/SKILL.md) | Trace PHP form, session and MySQL errors | My search breaks on O'Brien. Explain why and fix my mysqli query with a prepared statement. |
| [sql-lab-helper](.agents/skills/sql-lab-helper/SKILL.md) | Explore SQL joins, queries and normalization | Show me which students disappear from an INNER JOIN and why. |
| [syllabus-tutor](.agents/skills/syllabus-tutor/SKILL.md) | Learn one topic at a time from your syllabus | আমার সিলেবাসে Overloading আর Overriding আছে। প্রথমটি বাংলায় বোঝাও। “Next Topic” বলা পর্যন্ত অপেক্ষা করো। |
| [exam-preparation](.agents/skills/exam-preparation/SKILL.md) | Analyse past papers or take a written mock test | Give me a 10-mark test on keys and normalization. Wait for my answers before grading. |
| [viva-practice](.agents/skills/viva-practice/SKILL.md) | Rehearse oral answers and review weak areas | DBMS নিয়ে তিনটি ভাইভা প্রশ্ন করো। একবারে একটি করে জিজ্ঞেস করো। শেষে নম্বর আর দুর্বল বিষয়গুলো জানাও। |

**English and বাংলা** work across all six skills. You can also ask for feedback in Bengali and a short English answer to practise saying aloud.

## Demo

**Why is Priya missing from my marks report?**

> Use a temporary database to compare INNER JOIN and LEFT JOIN. Include a student who has no marks yet.

The [SQL helper’s sample schema and queries](.agents/skills/sql-lab-helper/SKILL.md) ran in an in-memory SQLite 3.54.0 database with foreign keys enabled. These are the observed results.

| Query | Rows | What happened to Priya? |
| --- | ---: | --- |
| `INNER JOIN` | 4 | Only Amina and Rahul had matching marks. |
| `LEFT JOIN` | 5 | Priya appeared as `103, Priya, NULL, NULL`. |

The left join keeps every student. The two `NULL` values mean there is no matching subject or score. A missing mark is different from a score of zero.

**Try a follow-up** — “How would I list only students who have no marks yet?”

## Compatibility

The [Agent Skills format](https://agentskills.io/specification) lets you use the same instructions in different tools. Agent names link to official documentation. Project paths start at the project root. Personal paths start in your home folder (`~`).

| Agent | Installer name | Project | Personal | Agent testing |
| --- | --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `.claude/skills` | `~/.claude/skills` | Untested |
| [Codex](https://developers.openai.com/codex/skills) | `codex` | `.agents/skills` | `~/.agents/skills` | Partial · discovery |
| [Cursor](https://cursor.com/docs/context/skills) | `cursor` | `.cursor/skills` | `~/.cursor/skills` | Untested |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `copilot` | `.github/skills` | `~/.copilot/skills` | Untested |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini` | `.gemini/skills` | `~/.gemini/skills` | Untested |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `antigravity` | `.agents/skills` | `~/.gemini/config/skills` | Untested |

- **Installer verified** — The [v1.2.0 CI jobs](https://github.com/koushikde249-ai/bca-agent-skills/actions/runs/52207586848) passed on Linux, macOS and Windows. Tests use temporary project and home folders for all six destinations.
- **Agent discovery partially tested** — On macOS, Codex CLI `0.180.0-alpha.5.1` listed all six project skills as enabled via `skills/list`. This check made no model calls.
- **Untested** — The other five agents were not run. No end-to-end agent session has been verified for this release.

Discovery depends on agent version, workspace trust and session type. Shared paths can expose one skill to several agents. Keep one copy per skill where possible. Hosted sessions may lack access to personal installs.

## Study progress

**Off by default.** Syllabus Tutor, Exam Preparation and Viva Practice work without tracking. If you opt in, you can record completed topics, weak areas, practice scores and your next revision date.

Run these commands yourself on your own computer, from the repository root or an installed study skill folder. The scores and dates below are examples.

```sh
python3 scripts/progress.py status
python3 scripts/progress.py enable --consent
python3 scripts/progress.py record "Keys" --completed
python3 scripts/progress.py record "Joins" --weak --score 1.5 3 --revision 2027-01-15
python3 scripts/progress.py show
python3 scripts/progress.py export
```

Each entry preserves earlier scores. All three skills share one **unencrypted** SQLite database at `~/.bca-agent-skills/bca-progress.sqlite3`. Export creates a separate JSON copy beside it.

| Privacy control | Local command |
| --- | --- |
| Clear history and keep tracking enabled | `python3 scripts/progress.py reset --confirm` |
| Delete the database and disable tracking | `python3 scripts/progress.py delete --confirm` |

Delete exports separately to remove all copies. Uninstalling skills leaves history intact. The tracker has no built-in sync or telemetry. Git ignores the records and the release pack excludes them. Keep the folder outside cloud backups for strictly local storage. Confirm each entry before saving and keep names, IDs, credentials and private records out of remote chats.

## FAQ

**Do I need a paid subscription?**<br>
The skills and installer are free under the [MIT license](LICENSE). You need a compatible AI assistant to use the skills. Its pricing and account requirements may vary.

**Can I prepare without past papers?**<br>
Yes. Share your syllabus or unit list for a practice test. Exam Preparation distinguishes model questions from questions found in papers you supply. It cannot verify exam frequency without those papers.

**Will the assistant run my code?**<br>
That depends on available runtimes and permissions. Ask which commands ran and what output was observed. Review generated code, redact sensitive details and share only materials you have permission to use.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Python missing or Bengali text garbled | Check `python3 --version` or `py -3 --version`. Install Python with SQLite support and use a UTF-8 terminal. |
| Skill missing | Check `<destination>/<skill-name>/SKILL.md`, workspace trust, skill settings and duplicate copies. Restart the agent in the target project and name the skill explicitly. |
| File skipped | Back up edits before answering yes. Choose a real, writable folder instead of a linked path or administrator privileges. |
| Java or PHP unavailable | Try `javac -version`, `java -version` and `php -v`. On macOS check `/Library/Java/JavaVirtualMachines/` and `/Applications/XAMPP/xamppfiles/bin/php`. |
| SQL results differ | Check the database dialect. SQLite and MySQL differ. Use disposable data, prepared statements and `utf8mb4` for Bengali in MySQL. |
| Progress unreadable | Confirm the OS user and run `status`. Back up a damaged file before repair. Repeating `enable` will never overwrite it. |

## Help improve BCA Agent Skills

[Star the repository](https://github.com/koushikde249-ai/bca-agent-skills) if it helps you study. [Report a bug](https://github.com/koushikde249-ai/bca-agent-skills/issues/new) with your OS, agent version, a redacted prompt and the expected and actual results.

To contribute, fork the repository, create a feature branch and follow the [contributor guide](CONTRIBUTING.md). Bengali examples, reproducible lab exercises and agent compatibility reports are welcome. Run these checks before opening a pull request.

```sh
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

[Release v1.2.0](https://github.com/koushikde249-ai/bca-agent-skills/releases/tag/v1.2.0) · [All releases](https://github.com/koushikde249-ai/bca-agent-skills/releases) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)
