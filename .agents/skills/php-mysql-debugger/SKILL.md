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

## Debugging Examples

The database snippets assume a configured `$conn` and mysqli with mysqlnd. In strict mode catch `mysqli_sql_exception` at the request boundary, log only a safe error code and return a generic error. Disable display of errors outside local development.

### Example 1: Syntax Error (Missing Semicolon / Unexpected Variable)

**Input**
> My PHP script crashes with `Parse error: syntax error, unexpected variable "$name" on line 3`. Explain why in simple Bengali and fix it.
>
> ```php
> <?php
> $greeting = "Hello"
> $name = trim($_GET['name'] ?? 'Student');
> echo htmlspecialchars($greeting . " " . $name, ENT_QUOTES, 'UTF-8');
> ```

**Expected Output**
- **কোথায় ও কেন সমস্যা হয়েছে (Root Cause):** PHP error বলছে line 3 (`$name`), কিন্তু আসল ভুল **line 2**-এ। `"Hello"`-এর শেষে semicolon (`;`) নেই, তাই PHP পরের line-এর `$name`-কে একই statement-এর অংশ ভেবে parse error দিচ্ছে।
- **Fix:** Line 2-এর শেষে `;` যোগ করুন:
  ```php
  <?php
  $greeting = "Hello";
  $name = trim($_GET['name'] ?? 'Student');
  echo htmlspecialchars($greeting . " " . $name, ENT_QUOTES, 'UTF-8');
  ```
- **Verification note:** Real PHP `8.5.13` `php -l` confirmed the buggy snippet fails on line 3 (`unexpected variable "$name"`) and the fixed snippet passes with `No syntax errors detected`. Run `php -l greet.php` locally after editing.

### Example 2: Database Connection (Hardcoded Credentials & Wrong Error Handling)

**Input**
> My `db.php` fails to connect in MySQL, prints the database password inside a `die()` message, and breaks Bengali text. Fix it safely without hardcoding credentials.
>
> ```php
> <?php
> $conn = new mysqli("localhost", "root", "<redacted>", "bca_lab");
> if ($conn->connect_error) {
>     die("Failed connecting with password <redacted>: " . $conn->connect_error);
> }
> ```

**Expected Output**
- **Root Cause:**
  1. **Hardcoded credentials** expose database access details inside source code.
  2. **Unsafe error output (`die(...)`)** leaks sensitive details directly to the browser.
  3. **Missing `utf8mb4` charset** causes Bengali or emoji characters to turn into garbled text (`???`).
- **Fix (`db.php`):**
  ```php
  <?php
  $host = getenv('DB_HOST') ?: '';
  $port = (int) (getenv('DB_PORT') ?: 3306);
  $user = getenv('DB_USER') ?: '';
  $pass = getenv('DB_PASS');
  $name = getenv('DB_NAME') ?: '';

  if ($host === '' || $user === '' || $pass === false || $name === '') {
      error_log('Database environment variables are missing.');
      http_response_code(500);
      exit('Database configuration error.');
  }

  mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
  try {
      $conn = new mysqli($host, $user, $pass, $name, $port);
      $conn->set_charset('utf8mb4');
  } catch (mysqli_sql_exception $e) {
      error_log('MySQL connection failed. Code ' . $e->getCode());
      http_response_code(500);
      exit('Could not connect to database.');
  }
  ```
- **Local setup:** Set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, and `DB_NAME` in your environment (or load from an untracked `.env` file listed in `.gitignore`). Keep only empty placeholders in `.env.example`.

### Example 3: SQL Query & Search (Apostrophe Crash & SQL Injection)

**Input**
> Searching `O'Brien` causes a SQL syntax error, `' OR '1'='1` returns every student, and opening the page without `?name=` shows an undefined array key warning.
>
> ```php
> <?php
> $name = $_GET['name'];
> $sql = "SELECT id, name, course FROM students WHERE name = '$name'";
> $result = $conn->query($sql);
> while ($row = $result->fetch_assoc()) {
>     echo $row['name'] . " - " . $row['course'] . "<br>";
> }
> ```

**Expected Output**
- **Root Cause:**
  1. Direct string interpolation (`'$name'`) lets quotes like `O'Brien` break SQL syntax and lets `' OR '1'='1` alter the query logic (**SQL injection**).
  2. Reading `$_GET['name']` without a fallback causes an undefined key warning when `name` is absent.
  3. Printing `$row['name']` / `$row['course']` without `htmlspecialchars()` risks HTML injection/XSS.
- **Fix (`search.php`, `mysqli` prepared statement):**
  ```php
  <?php
  $name = is_string($_GET['name'] ?? null) ? trim($_GET['name']) : '';

  if ($name === '') {
      echo "Please enter a student name.";
      exit;
  }

  $stmt = $conn->prepare("SELECT id, name, course FROM students WHERE name = ?");
  if (!$stmt) {
      error_log("Prepare failed: " . $conn->error);
      echo "Database error. Please try again later.";
      exit;
  }

  $stmt->bind_param("s", $name);
  if (!$stmt->execute()) {
      error_log("Execute failed: " . $stmt->error);
      $stmt->close();
      echo "Database error. Please try again later.";
      exit;
  }

  $result = $stmt->get_result();
  if ($result->num_rows === 0) {
      echo "No student found.";
  } else {
      while ($row = $result->fetch_assoc()) {
          $safeName = htmlspecialchars($row['name'], ENT_QUOTES, 'UTF-8');
          $safeCourse = htmlspecialchars($row['course'], ENT_QUOTES, 'UTF-8');
          echo $safeName . " - " . $safeCourse . "<br>";
      }
  }

  $stmt->close();
  ```
- **What to verify locally:** `php -l search.php`; open without `?name=`, with `?name=O'Brien` (no SQL error), with `?name=' OR '1'='1` (must print `No student found.`), and with a real name.

### Example 4: Form Handling (`POST` vs `GET` & Validation)

**Input**
> My registration form submits, but PHP prints `Undefined array key "email"` and saves empty rows.
>
> ```html
> <form method="post" action="register.php">
>   <input type="text" name="student_email">
>   <button type="submit">Save</button>
> </form>
> ```
> ```php
> <?php
> $email = $_GET['email'];
> $stmt = $conn->prepare("INSERT INTO students (email) VALUES (?)");
> $stmt->bind_param("s", $email);
> $stmt->execute();
> ```

**Expected Output**
- **Root Cause:**
  1. The form sends data with `method="post"`, but PHP reads `$_GET`.
  2. The HTML input is named `student_email`, but PHP looks for `email`.
  3. There is no request-method check or server-side email validation before `INSERT`, so empty/invalid rows get saved.
- **Fix (`register.php`):**
  ```php
  <?php
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
      http_response_code(405);
      exit('Invalid request method.');
  }

  $email = is_string($_POST['student_email'] ?? null) ? trim($_POST['student_email']) : '';
  if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
      exit('Please enter a valid email address.');
  }

  $stmt = $conn->prepare("INSERT INTO students (email) VALUES (?)");
  if (!$stmt) {
      error_log("Prepare failed: " . $conn->error);
      exit('Database error.');
  }

  $stmt->bind_param("s", $email);
  if (!$stmt->execute()) {
      error_log("Execute failed: " . $stmt->error);
      $stmt->close();
      exit('Could not save student.');
  }

  $stmt->close();
  echo "Student saved.";
  ```
- **Tip:** For production forms, also add a CSRF token in `$_SESSION` and redirect after `POST` (PRG) to avoid duplicate inserts on refresh.

### Example 5: Sessions & Login (`headers already sent` & Plaintext Password)

**Input**
> My login page throws `Warning: session_start(): Session cannot be started after headers have already been sent` and logs users in by comparing plaintext passwords.
>
> ```php
> <html><body>
> <?php
> session_start();
> $u = $_POST['username'];
> $p = $_POST['password'];
> $stmt = $conn->prepare("SELECT id, password FROM users WHERE username = ?");
> $stmt->bind_param("s", $u);
> $stmt->execute();
> $user = $stmt->get_result()->fetch_assoc();
> if ($user && $user['password'] === $p) {
>     $_SESSION['user_id'] = $user['id'];
>     header("Location: dashboard.php");
> }
> ```

**Expected Output**
- **Root Cause:**
  1. `<html><body>` is sent before `session_start()` and `header("Location: ...")`, so HTTP headers are already sent and both calls fail.
  2. Comparing `$user['password'] === $p` checks plaintext passwords instead of verifying a hash with `password_verify()`.
  3. Missing `session_regenerate_id(true)` leaves the session vulnerable to session fixation, and missing `exit;` lets code continue after redirect.
  4. Missing `$_POST` guards cause undefined key warnings on direct visits.
- **Fix (`login.php`):**
  ```php
  <?php
  session_start();

  if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
      http_response_code(405);
      exit('Invalid request method.');
  }

  $username = is_string($_POST['username'] ?? null) ? trim($_POST['username']) : '';
  $password = is_string($_POST['password'] ?? null) ? $_POST['password'] : '';
  if ($username === '' || $password === '') {
      exit('Username and password are required.');
  }

  $stmt = $conn->prepare("SELECT id, password_hash FROM users WHERE username = ?");
  if (!$stmt) {
      error_log("Prepare failed: " . $conn->error);
      exit('Database error.');
  }

  $stmt->bind_param("s", $username);
  if (!$stmt->execute()) {
      error_log("Execute failed: " . $stmt->error);
      $stmt->close();
      exit('Database error.');
  }
  $user = $stmt->get_result()->fetch_assoc();
  $stmt->close();

  if ($user && password_verify($password, $user['password_hash'])) {
      session_regenerate_id(true);
      $_SESSION['user_id'] = $user['id'];
      header("Location: dashboard.php");
      exit;
  }

  echo "Invalid username or password.";
  ```
- **Note:** Store passwords during registration using `password_hash($plainPassword, PASSWORD_DEFAULT)` in a `password_hash` column (e.g., `VARCHAR(255)`). If your table uses a different column name, match the `SELECT` and array key to that column.

### Example 6: CRUD Update/Delete Safety (Missing `WHERE` & Unvalidated ID)

**Input**
> Clicking "Delete" calls `delete.php?id=...`, and once an empty `id` or typo risked deleting wrong rows. Also `update.php` updates all students instead of just one.
>
> ```php
> <?php
> $id = $_GET['id'];
> $conn->query("DELETE FROM students WHERE id = $id");
> ```
> ```php
> <?php
> $course = $_POST['course'];
> $conn->query("UPDATE students SET course = '$course'");
> ```

**Expected Output**
- **Root Cause:**
  1. `delete.php` accepts a destructive action over `GET`, never validates that `id` is a positive integer, and interpolates `$id` directly into SQL.
  2. `update.php` has **no `WHERE` clause** (so every row in `students` gets overwritten) and interpolates `$course` directly into SQL.
- **Fix (`delete.php` and `update.php`):**
  ```php
  <?php
  // delete.php
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
      http_response_code(405);
      exit('Use POST to delete.');
  }

  $id = filter_var($_POST['id'] ?? '', FILTER_VALIDATE_INT);
  if ($id === false || $id <= 0) {
      exit('Invalid student ID.');
  }

  $stmt = $conn->prepare("DELETE FROM students WHERE id = ?");
  if (!$stmt) {
      error_log("Prepare failed: " . $conn->error);
      exit('Database error.');
  }

  $stmt->bind_param("i", $id);
  $stmt->execute();
  $deleted = $stmt->affected_rows;
  $stmt->close();

  echo $deleted > 0 ? "Student deleted." : "No student found with that ID.";
  ```
  ```php
  <?php
  // update.php
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
      http_response_code(405);
      exit('Use POST to update.');
  }

  $id = filter_var($_POST['id'] ?? '', FILTER_VALIDATE_INT);
  $course = is_string($_POST['course'] ?? null) ? trim($_POST['course']) : '';
  if ($id === false || $id <= 0 || $course === '') {
      exit('Valid student ID and course are required.');
  }

  $stmt = $conn->prepare("UPDATE students SET course = ? WHERE id = ?");
  if (!$stmt) {
      error_log("Prepare failed: " . $conn->error);
      exit('Database error.');
  }

  $stmt->bind_param("si", $course, $id);
  $stmt->execute();
  $stmt->close();

  echo "Update request completed.";
  ```
- **Note:** On `UPDATE`, MySQL reports `affected_rows === 0` if the new `course` matches the existing value, so check record existence separately if you need to distinguish "not found" from "unchanged".

## Verification Reminder

- PHP (`php -l`), Apache/built-in server, and MySQL/MariaDB are **not** guaranteed to be available in every environment.
- Always state honestly whether each fix was actually run or only statically reviewed.
