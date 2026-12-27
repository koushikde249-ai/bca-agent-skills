# bca-agent-skills

Open-source agent skills designed to help BCA students learn, debug, and prepare for lab exams and vivas—in simple Bengali (বাংলা) or English.

## What's Included

Each skill lives in `.agents/skills/<name>/SKILL.md`:

| Skill | Purpose |
| :--- | :--- |
| [`java-lab-helper`](.agents/skills/java-lab-helper/SKILL.md) | Explain the approach, write clean single-file Java lab programs, compile/test them with `javac`/`java`, and report real observed output. |
| [`php-mysql-debugger`](.agents/skills/php-mysql-debugger/SKILL.md) | Diagnose PHP/MySQL bugs step by step before fixing—covering syntax errors, DB connections, SQL queries, forms, sessions, and CRUD using prepared statements and env-based credentials. |
| [`viva-practice`](.agents/skills/viva-practice/SKILL.md) | Act as a BCA viva examiner across Java, PHP, MySQL, OOP, DBMS, and your provided syllabus—one adaptive question at a time, simple Bengali/English feedback, ideal English answer, ending with score and revision plan. |
| [`syllabus-tutor`](.agents/skills/syllabus-tutor/SKILL.md) | Teach from your uploaded syllabus one topic at a time in detailed Bengali or English (analogies, examples, code explanations, practice questions), waiting for `"Next Topic"` before continuing. |
| [`exam-preparation`](.agents/skills/exam-preparation/SKILL.md) | Analyze uploaded syllabus and genuine previous-year papers into topic priorities, model papers, mock tests, answer keys, and revision plans—clearly tagging verified past questions vs predictions. |
| [`sql-lab-helper`](.agents/skills/sql-lab-helper/SKILL.md) | Teach and verify standalone SQL queries, joins, aggregation, subqueries, normalization (`1NF`–`BCNF`), and DB practicals using isolated temporary test databases. |

### Which Skill Should I Use?

- **Writing/testing a Java program** → `java-lab-helper`
- **Debugging a PHP + MySQL app/form/session** → `php-mysql-debugger`
- **Learning standalone SQL queries or normalization** → `sql-lab-helper`
- **Learning your uploaded syllabus slowly, topic by topic** → `syllabus-tutor`
- **Analyzing past papers / building mock written exams & revision plans** → `exam-preparation`
- **Practicing an interactive oral viva (1 question at a time)** → `viva-practice`

## Core Rules Across All Skills

- **Simple Bengali or English**: Matches the student's preferred language.
- **No invented syllabus or exam questions**: Asks you for your syllabus, notes, or code instead of making them up.
- **Honest verification**: Never claims code compiles or works unless it was actually run (and clearly states what could not be run).
- **Safe PHP/MySQL**: All PHP SQL queries use prepared statements (`mysqli` or `PDO`), and database credentials come from environment variables (`getenv()`) instead of hardcoded passwords.

## Supported Agents

These skills follow the open `.agents/skills/<name>/SKILL.md` layout (YAML frontmatter with `name` and `description`, plus markdown instructions):

- **Google Antigravity** — automatically discovers workspace skills in `.agents/skills/*/SKILL.md` (with progressive disclosure).
- **Other SKILL.md-compatible coding agents** — any agent or CLI that supports workspace skills under `.agents/skills/` (or allows referencing `SKILL.md` directly in instructions).

## Install

### Option 1: Clone this repository as your workspace

```bash
git clone https://github.com/koushikde249-ai/bca-agent-skills.git
cd bca-agent-skills
```

Open the folder in Antigravity so `.agents/skills/*/SKILL.md` is auto-discovered.

### Option 2: Copy skills into your own project

```bash
cp -r bca-agent-skills/.agents /path/to/your-project/
```

To install only one skill, copy its subfolder (for example, `.agents/skills/java-lab-helper/`).

## Usage & Examples

Once the skills are in your workspace's `.agents/skills/` folder, ask naturally:

- **`java-lab-helper`**
  - English: *"Write a Java lab program to check whether a string is a palindrome and test it."*
  - Bengali: *"একটি সংখ্যা even না odd চেক করার Java program লেখো এবং সহজ বাংলায় বোঝাও।"*
- **`php-mysql-debugger`**
  - SQL/search: *"My PHP + MySQL search breaks on `O'Brien` and returns all rows on `' OR '1'='1`. Diagnose it and fix it with prepared statements."*
  - Syntax (Bengali): *"আমার PHP code-এ `unexpected variable "$name"` error আসছে। সহজ বাংলায় কারণ বোঝাও ও ঠিক করো।"*
  - Sessions/auth: *"My login page shows `headers already sent` for `session_start()`. Explain the root cause step by step and fix it safely."*
  - CRUD: *"My `update.php` overwrites all rows instead of one student. Diagnose and fix it."*
- **`viva-practice`**
  - By topic & Bengali feedback: *"Take my Java and OOP viva in simple Bengali feedback mode, starting easy and giving ideal English answers."*
  - From a lab program: *"Ask me viva questions on my `PrimeCheck.java` program, one at a time."*
  - From syllabus notes: *"Here are my DBMS unit notes: [paste]. Run a 5-question viva with follow-ups and give me my score and revision plan at the end."*
- **`syllabus-tutor`**
  - *"Here is my uploaded syllabus: [paste]. Teach me in detailed Bengali one topic at a time and wait for Next Topic."*
- **`exam-preparation`**
  - *"Analyze my uploaded DBMS syllabus and genuine 2024–2025 papers. Give me topic priorities, a 20-mark model paper tagging verified past questions vs predictions, and a 3-day revision plan."*
- **`sql-lab-helper`**
  - *"Teach INNER JOIN vs LEFT JOIN, GROUP BY/HAVING, and 3NF normalization using an isolated test database, and show the actual output rows."*

## Validate Skills Locally

Run the zero-dependency Python standard-library validator after adding or editing any skill:

```bash
python3 scripts/validate_skills.py
```

It checks YAML frontmatter, directory naming, required sections, relative Markdown links, static secrets/PII/PHP-security rules, and trigger-routing separation across all 6 skills.

## Limitations

- **Local runtimes are required for live execution**: Compiling/running Java needs a JDK (`javac`/`java`); linting/running PHP and testing MySQL queries needs PHP and MySQL/MariaDB (for example, XAMPP). When a tool or DB server is unavailable, skills instruct the agent to report that clearly instead of guessing.
- **Not a substitute for your university syllabus**: Skills never invent official syllabus topics, marks weightage, or previous-year questions—always paste your own syllabus or lab sheet for targeted prep.
- **Prompt-based skills**: Behavior depends on the host AI agent following `SKILL.md` instructions; always review generated code before submitting labs or deploying apps.

## Troubleshooting

- **Skill not activating**: Make sure the repo root (the folder containing `.agents/`) is opened as your workspace root, and start a fresh chat session.
- **macOS `Unable to locate a Java Runtime` on `/usr/bin/java`**: Check `/Library/Java/JavaVirtualMachines/` (for example, `/Library/Java/JavaVirtualMachines/jdk-27.jdk/Contents/Home/bin/javac`) and export `JAVA_HOME` or add its `bin/` directory to `PATH`.
- **`php` or `mysql` not found in terminal (macOS XAMPP)**: Use `/Applications/XAMPP/xamppfiles/bin/php` and `/Applications/XAMPP/xamppfiles/bin/mysql` directly, or add `/Applications/XAMPP/xamppfiles/bin` to `PATH`.
- **`Can't connect to local server through socket '.../mysql.sock'`**: Start MySQL/MariaDB in the XAMPP Control Panel before running live database tests.
- **Bengali characters look garbled in MySQL**: Use `utf8mb4` on both your database/table collation and `$conn->set_charset('utf8mb4')`.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release notes.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the [MIT License](LICENSE).
