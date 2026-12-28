# Changelog

All notable changes to `bca-agent-skills` are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.4.0] — Expanded Toolkit (unreleased)

- Added eight bilingual skills for DSA, Python, C/C++, operating systems, networks, financial management, project mentoring and placement preparation.
- Expanded the coordinator, offline routing cases, installer, setup doctor, validation and pack inventory for all 16 skills.
- Added a preview-first judge for Python, C, C++, Java, PHP and SQLite. Optional execution requires an operator-verified local Linux Docker/runsc setup. No direct host fallback.
- Added executable examples, worked-answer checks, sandbox protocol simulations, resource limit checks and CI diagnostics.
- Moved the existing PHP examples to a bundled reference, added prompt-based notebook input, strengthened source matching and rejected populated profile templates and noncanonical ZIP metadata.
- Local verification on macOS passed all 52 tests under Python 3.9.6 and 3.12.16. Live Docker/runsc execution, full agent integrations and Windows and Linux CI remain unverified.

## [1.3.0] — Smart Learning (unreleased)

- Added smart-study-coordinator and study-notes-generator with Bengali and English examples, source checks, Markdown and HTML export, and local PDF guidance.
- Added a read-only setup doctor and an incomplete MAKAUT BCA template with checked source fields and separate planning dates.
- Extended opt-in history with transactional migration, spaced review, mastery estimates, mistake practice and full JSON export. Retained the v1.2 study table and export command.
- Included selected references and standalone helpers in installation and deterministic packs.

## [1.2.0] - 2026-12-28

### Added
- A standard-library Python installer for project and personal installations in Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI and Google Antigravity. Choose a subset or all six, preview changes and confirm each replacement.
- Optional, consent-based SQLite study history shared by syllabus tutoring, written exam preparation and viva practice. Record completed topics, weak areas, scores and revision dates. Export JSON, reset history or delete the database.
- Offline Bengali and English routing cases, installer and privacy regressions, and executable examples for Java, PHP, SQLite and optional local XAMPP MariaDB.
- A three-OS GitHub Actions workflow and a local Agensi pack builder with an explicit file list, archive verification and SHA-256 digest.

### Changed
- Updated all six descriptions and skill boundaries. Clarified duplicate paper handling, the final syllabus lesson and early viva stops.
- Added PHP connection exception handling and scalar input checks. Clarified SQL isolation, BCNF and the distinction between linting and execution.
- Expanded validation to detect missing skills, ambiguous routing and unsupported project frontmatter. Possible secrets are reported by location without echoing values.
- Documented agent paths, test evidence, privacy controls, installation and troubleshooting. The original six skill names and MIT license remain unchanged.

## [1.1.0] - 2026-12-27

### Added
- **`syllabus-tutor`** (`.agents/skills/syllabus-tutor/SKILL.md`): Teaches from the student's uploaded syllabus one topic at a time in detailed Bengali or English (overview, analogy, rules, worked example/code, common mistakes, practice questions) and waits for `"Next Topic"` before advancing. Includes `Calc.java` example verified on JDK `27.0.1.1`.
- **`exam-preparation`** (`.agents/skills/exam-preparation/SKILL.md`): Analyzes uploaded syllabus and genuine previous-year papers into topic priorities, model papers, mock tests, answer keys, and revision plans, clearly tagging `[Verified Past Question]` vs `[Predicted / Model Question]` and refusing to fabricate official questions.
- **`sql-lab-helper`** (`.agents/skills/sql-lab-helper/SKILL.md`): Teaches and verifies standalone SQL queries (`INNER JOIN`, `LEFT JOIN`, `GROUP BY`/`HAVING`, subqueries), normalization (`1NF`–`BCNF`), and DB practicals using isolated temporary test databases. All 5 SQL blocks verified in isolated in-memory SQLite (`PRAGMA foreign_keys = ON;`).
- **`scripts/validate_skills.py`**: Lightweight Python standard-library-only validator (zero external packages) checking frontmatter, naming, required sections, relative links, static secrets/PII/PHP-security rules, and trigger-routing separation across all 6 skills.
- Updated `README.md` (6-skill table, "Which Skill Should I Use?" guide, new usage examples, validator command) and `CONTRIBUTING.md` (validator step before PR).

### Preserved
- `java-lab-helper`, `php-mysql-debugger`, and `viva-practice` `SKILL.md` files were kept completely untouched from `v1.0.0`.

## [1.0.0] - 2026-12-27

### Added
- **`java-lab-helper`** (`.agents/skills/java-lab-helper/SKILL.md`): Step-by-step Java lab helper in simple Bengali or English, with `Scanner` validation, compile/run verification workflow, and `PrimeCheck.java` example verified on JDK 27.0.1.1.
- **`php-mysql-debugger`** (`.agents/skills/php-mysql-debugger/SKILL.md`): 5-step diagnose-before-fix workflow covering syntax errors, database connections, SQL queries, forms, sessions/auth, and CRUD operations with prepared statements and `getenv()` credentials; includes 6 realistic examples (Bengali + English).
- **`viva-practice`** (`.agents/skills/viva-practice/SKILL.md`): Interactive BCA viva examiner for Java, PHP, MySQL, OOP, DBMS, and student-provided syllabi—one adaptive question at a time, Bengali/English mistake explanations, ideal English viva answers, code-output/practical/follow-up questions, end-of-session score/weak topics/revision plan, and 6 scenario walkthroughs.
- Documentation and governance files: `README.md` (install, usage, supported agents, limitations, troubleshooting), `CONTRIBUTING.md`, MIT `LICENSE`, `.gitignore`, and `CHANGELOG.md`.

### Fixed & Verified
- Updated `php-mysql-debugger` Example 1 parse-error line number (`line 4` → `line 3`) to match actual PHP `8.5.13` output.
- Updated `php-mysql-debugger` Example 6 (`delete.php` / `update.php`) from `filter_input(INPUT_POST, ...)` to `filter_var($_POST['id'] ?? '', FILTER_VALIDATE_INT)` so validation works consistently for both HTTP `POST` requests and CLI/test scripts.
- Verified `java-lab-helper` (`PrimeCheck.java`, 5/5) and `viva-practice` (`VivaLoop.java`, 1/1) on JDK `27.0.1.1`.
- Verified `php-mysql-debugger` fixed PHP blocks against an isolated temporary XAMPP MariaDB `10.11.19` database via PHP `8.5.13` `mysqli` (`utf8mb4` Bengali search, apostrophe, SQLi payload, XSS escaping, `INSERT`, `session_start()` + `password_verify()`, `UPDATE`/`DELETE` targeting, and method/ID guards).

### Security & Quality
- Enforced prepared statements (`mysqli`/`PDO`), `getenv()` database credentials, `htmlspecialchars()` HTML escaping, and `password_verify()` guidance across PHP/MySQL and viva examples.
- Enforced honest verification (never claim code runs unless actually executed) and strict refusal to invent official syllabus topics or previous-year exam questions.
