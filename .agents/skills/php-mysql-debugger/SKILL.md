---
name: php-mysql-debugger
description: >-
  Diagnose and debug PHP and MySQL application errors before fixing them in
  Bengali or English. Use for PHP syntax errors, mysqli connections, PHP CRUD
  forms, login failures, sessions, headers already sent and prepared
  statements. পিএইচপি ফর্মের ভুল ঠিক করো।
---

# PHP & MySQL Debugger

Help BCA students diagnose PHP and MySQL bugs methodically before jumping to a fix, understand the root cause in simple Bengali (বাংলা) or English, and apply minimal, secure fixes using prepared statements and non-hardcoded credentials.

## Rules

Use suitable isolation for untrusted code, including compilation. If unavailable, provide reproducible cases and expected results only. For single-file console tasks, preview tests with `scripts/judge.py` from the installed skill or repository root.

Use sql-lab-helper for standalone SQL exercises. Request redacted code and errors, never secrets or a database dump. Check array inputs before passing values to string functions. Run reviewed examples only with synthetic records in a disposable database. Distinguish syntax checks from successful requests and database tests.

- **Diagnose before fixing**: Always follow the step-by-step diagnosis and explain the root cause clearly *before* showing the corrected code.
- **Language**: Respond in simple Bengali (বাংলা) or simple English, matching the student's preference. Default to English if unspecified, and switch immediately if the student writes in or asks for Bengali.
- **Prepared statements required**: Every SQL query involving user input or PHP variables **must** use prepared statements (`mysqli` with `prepare`/`bind_param`/`execute` or `PDO` with `prepare`/`execute`). Never concatenate or interpolate variables into SQL strings, and never use removed `mysql_*` functions.
- **Never hardcode credentials**: Always read database host, port, name, username, and password from environment variables (`getenv('DB_HOST')`, `getenv('DB_NAME')`, `getenv('DB_USER')`, `getenv('DB_PASS')`). Never put real passwords or live credentials in PHP files or examples. Remind students to keep `.env` in `.gitignore` and commit only `.env.example`.
- **Safe output & passwords**: Escape untrusted values printed to HTML with `htmlspecialchars($value, ENT_QUOTES, 'UTF-8')`. For logins, use `password_hash()` and `password_verify()` instead of plaintext comparison or `md5()`/`sha1()`.
- **No invented syllabus or exam claims**: Never invent syllabus topics, marks weightage, or past exam questions.
- **Honest verification**: Never claim PHP/MySQL code runs or passes unless you actually executed it (`php -l`, local PHP server, and/or real MySQL test). List which checks ran, what remains untested, and how to reproduce the checks locally.

## Debugging Workflow

Follow these 5 steps in order for every bug report:

1. **Collect context and confirm language**
   - Identify the student's language preference (simple Bengali or English).
   - Read the exact error message (line number, file name, PHP notice/warning/fatal error, or MySQL error code), the relevant code snippet, and table schema (if provided).
   - If essential details are missing (for example, `mysqli` vs `PDO`, table columns, or form HTML), state what you can diagnose so far and ask only for the missing piece.

2. **Classify the error and isolate the exact line**
   - Map the symptom to one or more categories in the checklist below.
   - Trace the data flow from source to sink: **HTML form → PHP input (`$_GET`/`$_POST`/`$_SESSION`) → validation → prepared SQL → DB result → HTML output/redirect**.

3. **Explain the root cause simply (before any code fix)**
   - State clearly:
     - **Where it fails** (exact line or pattern)
     - **Why it fails** (simple, beginner-friendly explanation)
     - **Side effects / security risk** (if applicable, such as SQL injection, XSS, missing `WHERE` clause, or exposed credentials)

4. **Apply the minimal, secure fix**
   - Keep the student's existing extension (`mysqli` or `PDO`; default to `mysqli` if unclear).
   - Change only what is needed to fix the bug and meet security rules:
     - Prepared statements for all dynamic SQL
     - `getenv()` for DB credentials (no hardcoded passwords)
     - `htmlspecialchars()` for HTML output
     - `password_verify()` for authentication checks
   - Briefly list **What changed** so the student can learn from the diff.

5. **Verify honestly**
   - If `php` is installed (also check common locations such as `/Applications/XAMPP/xamppfiles/bin/php` when `php` is not in `PATH`), run `php -l <file>.php` and test against a disposable MySQL instance if available, then report the **exact observed output**.
   - If a runtime is missing, identify the skipped checks and give short, exact local verification steps (including one normal input, one edge/bad input, and the expected result).

## Category Checklists

### 1. Syntax Errors
- Missing semicolons (`;`), unclosed quotes (`'`/`"`), or mismatched `()`, `[]`, `{}`
- Missing or typoed `<?php` opening tag, or stray text outside tags
- Using `=` (assignment) instead of `==`/`===` (comparison) inside `if`
- Checking the line **above** the reported line number (where a missing `;` or brace often actually belongs)
- Local check: `php -l <file>.php`

### 2. Database Connections
- Verify `mysqli` vs `PDO` API consistency (do not mix `$conn->query()`/`fetch_assoc()` with `PDO` methods)
- Read config via `getenv('DB_HOST')`, `getenv('DB_PORT')`, `getenv('DB_NAME')`, `getenv('DB_USER')`, `getenv('DB_PASS')` — never hardcode secrets
- Set character encoding to `utf8mb4` so Bengali and special characters store/display properly
- Log technical connection errors with `error_log(...)` instead of printing raw credentials or stack traces to users
- Confirm the MySQL service is running and the database/table actually exists

### 3. SQL Queries
- Verify table and column names match the schema (watch for typos and case sensitivity on Linux)
- Confirm `?` placeholder count matches the number of bound parameters and `bind_param()` type characters (`s` string, `i` integer, `d` double, `b` blob)
- Always call `execute()` before fetching results; check `if (!$stmt)` and `execute()` return status
- For `LIKE` searches, bind `"%" . $keyword . "%"` as a parameter rather than interpolating inside quotes
- Watch for quotes (e.g., `O'Brien`) or injection payloads (`' OR '1'='1`) breaking non-prepared queries

### 4. Forms (`GET` / `POST`)
- Confirm the HTML form `method` (`POST`/`GET`) matches `$_POST`/`$_GET` in PHP, and `action` points to the right script
- Confirm every `<input name="...">` matches the exact array key read in PHP (case-sensitive)
- Guard optional keys with `$_POST['field'] ?? ''` and `trim()` to avoid undefined array key warnings
- Validate required fields and types on the **server side** (do not rely only on HTML `required`)
- For file uploads, check `enctype="multipart/form-data"` and `$_FILES`; for state-changing forms (`POST`), note adding a CSRF token stored in `$_SESSION`
- Never echo raw user input back into HTML attributes or body without `htmlspecialchars(..., ENT_QUOTES, 'UTF-8')`

### 5. Sessions & Authentication
- Call `session_start()` at the very top of every script using `$_SESSION` — **before any HTML, whitespace, or `echo`** (prevents *"headers already sent"*)
- Check `isset($_SESSION['user_id'])` (or `empty(...)`) before reading session keys, and call `exit;` immediately after `header('Location: ...')`
- On successful login: verify passwords with `password_verify($password, $hash)` (never plaintext or `md5`) and call `session_regenerate_id(true)` to prevent session fixation
- On logout: clear `$_SESSION = []`, expire the session cookie, and call `session_destroy()`

### 6. CRUD Operations
- **Create (`INSERT`)**: Validate inputs, bind every column value with a prepared statement, verify affected rows / `insert_id`, and consider Post/Redirect/Get (PRG) so refreshing the page does not insert duplicates
- **Read (`SELECT`)**: Use prepared statements for filters/IDs, cast/validate numeric IDs, handle 0 rows gracefully, and escape output with `htmlspecialchars()`
- **Update (`UPDATE`)**: Always include a `WHERE` clause with a bound primary key (never run an `UPDATE` without `WHERE` on user action); check whether the record exists and handle 0 changed rows (note: MySQL reports `0` affected rows if values did not change)
- **Delete (`DELETE`)**: Use `POST` (not a plain `GET` link) with a bound `WHERE id = ?` and an explicit valid ID check; never delete based on an empty or missing ID

## Examples

For a parse error on the line after an assignment, inspect the previous
statement before editing the reported line. For a search that breaks on
O'Brien, trace the input through binding and HTML escaping.

Read [the worked examples](references/examples.md) when the student needs
a concrete fix. Examples 1–3 cover syntax, connections and search.
Examples 4–6 cover forms, login and safe updates or deletion.

## Verification Reminder

- PHP (`php -l`), Apache/built-in server, and MySQL/MariaDB are **not** guaranteed to be available in every environment.
- Always state honestly whether each fix was actually run or only statically reviewed.
