<a name="top"></a>

<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/assets/hero-mobile.svg">
    <img src="docs/assets/hero.svg" width="100%" alt="BCA Agent Skills — From your first program to your final viva. The open book and code logo sits beneath a cyan star.">
  </picture>
</p>

<p align="center">
  <strong>16 study skills in English and বাংলা</strong><br>
  Turn your AI coding assistant into a tutor for labs, exams and interviews.
</p>

<p align="center">
  <a href="#installation"><img src="docs/assets/install.svg" height="40" alt="Install"></a>
  <a href="https://github.com/koushikde249-ai/bca-agent-skills/releases/latest"><img src="docs/assets/release.svg" height="40" alt="Latest release"></a>
  <a href="https://github.com/koushikde249-ai/bca-agent-skills/issues/new?title=Student%20feedback%20%E2%80%94%20"><img src="docs/assets/feedback.svg" height="40" alt="Student feedback"></a>
  <a href="CONTRIBUTING.md"><img src="docs/assets/contribute.svg" height="40" alt="Contribute"></a>
</p>

<p align="center">
  <a href="#skill-catalogue">Skills</a> · <a href="#demo">Demos</a> · <a href="#study-progress">Progress</a> · <a href="#compatibility">Agents</a>
</p>

## Installation

[**Download v1.4.0 source**](https://github.com/koushikde249-ai/bca-agent-skills/archive/refs/tags/v1.4.0.zip), extract it and open a terminal in the folder containing `scripts/`. The installer runs offline with [Python 3.9+](https://www.python.org/downloads/).

**Windows PowerShell**

```powershell
py -3 scripts/install.py
```

**macOS and Linux**

```sh
python3 scripts/install.py
```

Choose your [agent](#compatibility), enter an existing project folder or `user` for all projects, then select skill numbers or `all`. Start a fresh session in your agent.

**Manual install** — [Download the 16-skill pack](https://github.com/koushikde249-ai/bca-agent-skills/releases/download/v1.4.0/bca-agent-skills-v1.4.0-agensi.zip). Extract it and copy each complete skill folder, including its scripts and references, to your [agent’s skills directory](#compatibility).

<details>
<summary><strong>বাংলায় ইনস্টল করার নিয়ম</strong></summary>

সোর্স ফাইলটি ডাউনলোড করে আনজিপ করুন। `scripts/` যে ফোল্ডারে আছে, সেখানে টার্মিনাল খুলে উপরের কমান্ডটি চালান। এজেন্টের নাম, প্রজেক্টের ফোল্ডার আর স্কিলের নম্বর দিন। সবগুলো নিতে `all` লিখুন। পুরোনো ফাইল রাখতে Enter চাপুন। এবার নতুন চ্যাটে বাংলায় প্রশ্ন করুন।

</details>

<details>
<summary><strong>Preview changes, install a subset or check your setup</strong></summary>

Replace `../My Lab` with an existing folder. In Windows PowerShell, replace `python3` with `py -3` throughout this guide.

```sh
python3 scripts/doctor.py --project "../My Lab"
python3 scripts/install.py --agent codex --project "../My Lab" --skills python-lab-helper viva-practice --dry-run
```

The doctor checks paths and reports missing tools without installing software or connecting to a database. Remove `--dry-run` to install the selected skills. For a personal Claude Code installation with all skills, run

```sh
python3 scripts/install.py --agent claude --user --skills all
```

The installer leaves identical files and agent settings alone. It refuses linked paths inside the destination and asks for **yes** before each replacement. Enter, no or closed input skips that file and returns a nonzero exit code. Check the log for a partial installation. Agents that discover `.agents/skills/` in this checkout can use the skills directly.

</details>

## How a study session works

Bring a lab problem or a syllabus excerpt. The [Smart Study Coordinator](.agents/skills/smart-study-coordinator/SKILL.md) can guide you through several activities in one conversation.

```mermaid
flowchart TD
    A([Learn a topic]) --> B[Try a lab]
    A --> C[Take a viva]
    B --> D([Review mistakes])
    C --> D
    D -->|Retry| A
    classDef learn fill:#112342,stroke:#3dd5e5,color:#f4fbff
    classDef practise fill:#d9f7fb,stroke:#228da9,color:#0c2442
    classDef review fill:#eae4ff,stroke:#8973de,color:#241748
    class A learn
    class B,C practise
    class D review
```

> **Try this in Bengali**<br>
> SQL JOIN বাংলায় বোঝাও। তারপর একটা অনুশীলন দাও। আমার উত্তর দেখে একটা করে ভাইভা প্রশ্ন করো।

Your assistant controls which skills it loads. The coordinator can suggest your next review date, but it cannot schedule reminders.

## Skill catalogue

Choose a skill by the task you want to practise. Each link opens the skill’s instructions and examples.

### <img src="docs/assets/study.svg" width="26" height="26" align="absmiddle" alt=""> &nbsp;Study and revision

- [**Smart Study Coordinator**](.agents/skills/smart-study-coordinator/SKILL.md) — Plan a lesson, lab and recall session around one topic.
- [**Syllabus Tutor**](.agents/skills/syllabus-tutor/SKILL.md) — Work through your unit list at your pace. Say “Next Topic” to advance.
- [**Study Notes Generator**](.agents/skills/study-notes-generator/SKILL.md) — Turn a chapter into cited notes, flashcards or 2-, 5- and 10-mark answers.
- [**Exam Preparation**](.agents/skills/exam-preparation/SKILL.md) — Analyse past papers or sit a written mock before seeing the answers.
- [**Viva Practice**](.agents/skills/viva-practice/SKILL.md) — Answer one oral question at a time and get feedback on weak areas.

### <img src="docs/assets/lab.svg" width="26" height="26" align="absmiddle" alt=""> &nbsp;Programming labs

- [**Python**](.agents/skills/python-lab-helper/SKILL.md) — Trace exceptions, list mutations and input handling.
- [**C and C++**](.agents/skills/c-cpp-lab-helper/SKILL.md) — Find pointer, lifetime and array bounds errors.
- [**Java**](.agents/skills/java-lab-helper/SKILL.md) — Explain compiler errors and check console programs against edge cases.
- [**SQL**](.agents/skills/sql-lab-helper/SKILL.md) — Compare joins, aggregates and normalized schemas on disposable data.
- [**PHP and MySQL**](.agents/skills/php-mysql-debugger/SKILL.md) — Debug forms, sessions and prepared statements.

### <img src="docs/assets/core.svg" width="26" height="26" align="absmiddle" alt=""> &nbsp;Core subjects

- [**Data Structures and Algorithms**](.agents/skills/dsa-tutor/SKILL.md) — Trace a search and derive its time and space costs.
- [**Operating Systems**](.agents/skills/operating-systems-tutor/SKILL.md) — Draw scheduling timelines and track page faults.
- [**Computer Networks**](.agents/skills/computer-networks-tutor/SKILL.md) — Calculate subnets and follow packets through protocol layers.
- [**Financial Management**](.agents/skills/financial-management-tutor/SKILL.md) — Work through cash flows, NPV and working capital.

### <img src="docs/assets/career.svg" width="26" height="26" align="absmiddle" alt=""> &nbsp;Projects and placements

- [**College Project Mentor**](.agents/skills/college-project-mentor/SKILL.md) — Scope a project, plan its tests and prepare a working demo.
- [**Placement Preparation**](.agents/skills/placement-preparation/SKILL.md) — Turn real project work into résumé bullets and interview answers.

## Demo

### SQL · Why did Priya disappear?

> Compare INNER JOIN and LEFT JOIN. Include a student who has no marks yet.

The [sample SQL lab](.agents/skills/sql-lab-helper/SKILL.md) ran in an in-memory SQLite database with foreign keys enabled. The [regression test](tests/test_examples.py) checks these results.

| Query | Rows | Result |
| --- | ---: | --- |
| `INNER JOIN` | 4 | Only Amina and Rahul have matching marks. |
| `LEFT JOIN` | 5 | Priya stays in the report with two `NULL` values. |

A missing mark is different from a score of zero. **Try next** — How would you list only students with no marks?

### Python · What happens at the boundary?

> Square an integer from 0 through 100. Print Invalid for anything outside that range.

The [Python example](.agents/skills/python-lab-helper/SKILL.md) passed all six [sample cases](tests/test_toolkit.py). Each input below was tested separately.

| Input | Output | What it checks |
| --- | --- | --- |
| `7` | `49` | Normal input |
| `0` | `0` | Lower bound |
| `100` | `10000` | Upper bound |
| `101` | `Invalid` | Above the limit |
| `abc` | `Invalid` | Text input |
| End of input | `Invalid` | Missing value |

### বাংলা · পরীক্ষার আগে রিভিশন

> আমার দেওয়া অধ্যায় থেকে ৫ নম্বরের একটা নমুনা উত্তর আর তিনটে ফ্ল্যাশকার্ড বানাও। বইয়ের তথ্যের পাশে ফাইলের নাম ও পৃষ্ঠা দাও। নিজের তৈরি উদাহরণ আলাদা করে দেখাও।

Attach the chapter for source-specific work. The [notes guide](.agents/skills/study-notes-generator/references/formats.md) covers checking quotations, Mermaid mind maps, worked problems, Markdown and HTML exports, and local PDF printing where available. Verify the original document and page numbers separately.

The [MAKAUT BCA profile](.agents/skills/smart-study-coordinator/references/profiles.md) is **incomplete**. Supply your official syllabus and semester. Personal study targets stay separate from verified exam dates.

## Code judge

Preview the Python exercise above with

```sh
python3 scripts/judge.py python
```

The default preview lists inputs, expected outputs and limits. **It runs no submission and awards no score.** The [judge guide](docs/JUDGE.md) explains custom cases for Python, Java, C, C++, PHP CLI and SQLite.

Optional execution requires a dedicated Linux Docker host with a verified gVisor runtime and an audited local image. The judge has no direct host fallback. Live sandbox execution remains unverified.

## Study progress

**Off by default.** The coordinator, syllabus tutor, exam preparation and viva skills can share local progress with your consent. Reviews start at 1, 3 and 7 days. A weak result brings a topic back sooner. See the [review guide](.agents/skills/smart-study-coordinator/references/review.md) for scoring and scheduling.

<details>
<summary><strong>Enable tracking, record a mistake and plan your next review</strong></summary>

Run these commands on your own computer from the repository root or an installed study skill. The database at `~/.bca-agent-skills/bca-progress.sqlite3` and any JSON exports are **unencrypted**. Keep them outside shared or synced folders and remote chats. There is no built-in telemetry or sync.

```sh
python3 scripts/progress.py status
python3 scripts/progress.py enable --consent
python3 scripts/progress.py record "Keys" --completed
python3 scripts/progress.py record "Joins" --weak --score 1.5 3
python3 scripts/progress.py mistake --consent
python3 scripts/progress.py notebook
python3 scripts/progress.py due
python3 scripts/progress.py plan --days 3 --limit 2
python3 scripts/progress.py summary
```

Confirm each entry before saving. Enter mistakes at the prompts to keep them out of shell history. Add `--revision YYYY-MM-DD` to a record to set its next review date.

</details>

<details>
<summary><strong>Upgrade, export or delete local records</strong></summary>

Back up the closed database before upgrading all helper copies together. The first write migrates v1.2 history in a transaction and preserves the study table. Older helpers cannot clear the new notebook with reset.

Use `python3 scripts/progress.py` with the following commands.

| Command | Effect |
| --- | --- |
| `show` | Display study records |
| `export` | Save the original study-only JSON list |
| `export --all` | Save study and mistake histories |
| `reset --confirm` | Clear both histories and stay enabled |
| `delete --confirm` | Remove the database and disable tracking |

Delete exports separately. Uninstalling the skills leaves history intact.

</details>

## Compatibility

<a href="https://github.com/koushikde249-ai/bca-agent-skills/actions/runs/52243060354"><img src="docs/assets/ci.svg" height="26" alt="v1.4.0 checks passed on Windows, macOS and Linux"></a>

The installer targets six tools that use the [Agent Skills format](https://agentskills.io/specification). Project paths start at the project root. Personal paths start in your home directory.

<details>
<summary><strong>Agent names and installation directories</strong></summary>

| Agent | Installer name | Project | Personal |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `.claude/skills` | `~/.claude/skills` |
| [Codex](https://developers.openai.com/codex/skills) | `codex` | `.agents/skills` | `~/.agents/skills` |
| [Cursor](https://cursor.com/docs/context/skills) | `cursor` | `.cursor/skills` | `~/.cursor/skills` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `copilot` | `.github/skills` | `~/.copilot/skills` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini` | `.gemini/skills` | `~/.gemini/skills` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `antigravity` | `.agents/skills` | `~/.gemini/config/skills` |

Discovery depends on the host version, workspace trust and session. Shared paths may expose a skill to multiple agents. Keep one copy per skill where possible. Hosted sessions may lack access to personal installs.

</details>

**Release checks** — Windows, macOS and Linux built identical v1.4.0 ZIPs. CI skipped the optional XAMPP integration and, on Windows, the POSIX pipe test. All 52 tests passed locally on macOS with Python 3.9.6 and 3.12.16, including XAMPP MariaDB.

The suite covers temporary installs, reviewed examples and 61 offline routing cases. Full host integrations remain unverified. The earlier Codex discovery check covered the original six v1.2 skills only.

## FAQ

<details>
<summary><strong>Do I need a paid subscription?</strong></summary>

BCA Agent Skills is free under the [MIT license](LICENSE). Your assistant may have its own account or pricing requirements.

</details>

<details>
<summary><strong>Can I prepare without past papers?</strong></summary>

Yes. Share your syllabus or unit list for a practice test. The exam skill distinguishes model questions from past questions found in supplied papers. It cannot verify exam frequency without those papers.

</details>

<details>
<summary><strong>Will the assistant run my code?</strong></summary>

Ask which commands actually ran and what was observed. Untrusted submissions require [suitable isolation](#code-judge). Share only redacted material you have permission to use.

</details>

## Troubleshooting

<details>
<summary><strong>Check missing skills, runtimes or unreadable progress</strong></summary>

- **Missing skill** — Check the target folder for `SKILL.md`, workspace trust, settings and duplicate copies. Restart the agent and name the skill explicitly.
- **Skipped file** — Back up edits before confirming a replacement. Choose a real, writable folder.
- **Python or বাংলা text** — Check `python3 --version` or `py -3 --version`. Use Python with SQLite support and a UTF-8 terminal.
- **Java or PHP** — Try `javac -version`, `java -version` and `php -v`. Check your JDK and the XAMPP bin directory if applicable.
- **SQL results** — Check the dialect. Use disposable data, prepared statements and `utf8mb4` for Bengali in MySQL.
- **Progress** — Confirm the OS user and run `status`. Back up damaged files before repair. Repeating `enable` will never overwrite history.

</details>

## Help improve BCA Agent Skills

**[Share student feedback](https://github.com/koushikde249-ai/bca-agent-skills/issues/new?title=Student%20feedback%20%E2%80%94%20)** · Tell us which skill you used, what you expected and where you got stuck. Issues are public. Remove names, IDs, marks and credentials before posting.

**[Contribute an example](CONTRIBUTING.md)** · Bengali explanations, reproducible lab exercises and host compatibility reports are welcome. Include your agent version and OS when [reporting a bug](https://github.com/koushikde249-ai/bca-agent-skills/issues/new).

[Latest release](https://github.com/koushikde249-ai/bca-agent-skills/releases/latest) · [Changelog](CHANGELOG.md) · [Pack guide](docs/AGENSI.md) · [Agensi](https://www.agensi.io/skills/bca-agent-skills-coding-viva-exam-prep) · [MIT license](LICENSE) · [Back to top](#top)
