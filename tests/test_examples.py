"""Exercise the actual Markdown examples in disposable local workspaces."""
from contextlib import closing, contextmanager
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import tempfile
import textwrap
import time
import unittest

SKILLS = Path(__file__).resolve().parents[1] / ".agents" / "skills"
XAMPP = Path("/Applications/XAMPP/xamppfiles")
PHP = shutil.which("php") or (str(XAMPP / "bin/php") if (XAMPP / "bin/php").exists() else None)


def skill(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def blocks(text, lang):
    text = re.sub(r"^> ?", "", text, flags=re.M)
    return [textwrap.dedent(code) for code in re.findall(
        r"^[ ]*```" + lang + r"\n(.*?)^[ ]*```", text, re.S | re.M)]


def php_guide():
    return (SKILLS / "php-mysql-debugger/references/examples.md").read_text(encoding="utf-8")


def php_examples():
    examples = php_guide().split("### Example ")[1:]
    return [code for ex in examples for code in blocks(ex.split("**Expected Output**")[1], "php")]


def run(command, directory, stdin="", **kwargs):
    return subprocess.run(command, input=stdin, text=True, encoding="utf-8", cwd=directory,
                          capture_output=True, timeout=30, **kwargs)


class Examples(unittest.TestCase):
    @unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "JDK missing")
    def test_java(self):
        tasks = (
            ("java-lab-helper", "PrimeCheck", {
                "17": "17 is a prime number.", "1": "1 is not a prime number.",
                "12": "12 is not a prime number.", "2147483647": "2147483647 is a prime number.",
                "abc": "Invalid input. Please enter a whole number.",
                "": "Invalid input. Please enter a whole number.",
                "2147483648": "Invalid input. Please enter a whole number."}),
            ("syllabus-tutor", "Calc", {"": "5\n9"}),
            ("viva-practice", "VivaLoop", {"": "12"}),
        )
        for name, cls, cases in tasks:
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as tmp:
                code, = blocks(skill(name), "java")
                Path(tmp, cls + ".java").write_text(code, encoding="utf-8")
                result = run(["javac", "-encoding", "UTF-8", cls + ".java"], tmp)
                self.assertEqual(result.returncode, 0, result.stderr)
                for value, output in cases.items():
                    result = run(["java", "-cp", ".", cls], tmp, value)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    prefix = "Enter a number: " if cls == "PrimeCheck" else ""
                    self.assertEqual(result.stdout.strip(), prefix + output)

    def test_sql(self):
        schema, inner, left, aggregate, above = blocks(skill("sql-lab-helper"), "sql")
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(schema)
            rows = [(101, "Amina", "DBMS", 85), (101, "Amina", "Java", 90),
                    (102, "Rahul", "DBMS", 70), (102, "Rahul", "Java", 65)]
            self.assertEqual(db.execute(inner).fetchall(), [r[:2] + ("BCA",) + r[2:] for r in rows])
            self.assertEqual(db.execute(left).fetchall(), rows + [(103, "Priya", None, None)])
            self.assertEqual(db.execute(aggregate).fetchall(), [("Amina", 2, 87.5)])
            self.assertEqual(db.execute(above).fetchall(), [("Amina", "Java", 90), ("Amina", "DBMS", 85)])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO students VALUES (104, 'Sample', 99)")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO marks VALUES (5, 101, 'DBMS', 101)")

    @unittest.skipUnless(PHP, "PHP missing")
    def test_php(self):
        examples = php_examples()
        self.assertEqual(len(examples), 7)
        with tempfile.TemporaryDirectory() as tmp:
            for code in examples:
                result = run([PHP, "-l"], tmp, code)
                self.assertEqual(result.returncode, 0, result.stderr)
            broken = blocks(php_guide(), "php")[0]
            self.assertNotEqual(run([PHP, "-l"], tmp, broken).returncode, 0)
            result = run([PHP], tmp, examples[0].replace("<?php", "<?php $_GET['name'] = '<বাংলা>';"))
            self.assertEqual(result.stdout, "Hello &lt;বাংলা&gt;")
            for i, response in [(3, "Invalid request method."), (4, "Invalid request method."),
                                (5, "Use POST to delete."), (6, "Use POST to update.")]:
                result = run([PHP, "-d", "session.save_path=" + tmp], tmp,
                             examples[i].replace("<?php", "<?php $_SERVER['REQUEST_METHOD']='GET';"))
                self.assertEqual(result.stdout, response)


@contextmanager
def mariadb(folder):
    """Start a fresh socket-only XAMPP instance. Never use a running service."""
    data = str(folder / "data")
    socket = str(folder / "lab.sock")
    options = ["--no-defaults", "--basedir=" + str(XAMPP), "--datadir=" + data]
    run([str(XAMPP / "bin/mariadb-install-db"), *options, "--skip-test-db", "--auth-root-authentication-method=normal"], folder, check=True)
    with subprocess.Popen([str(XAMPP / "sbin/mariadbd"), *options, "--skip-networking",
                           "--socket=" + socket, "--pid-file=" + str(folder / "lab.pid"),
                           "--log-error=" + str(folder / "lab.log"), "--tmpdir=" + str(folder)],
                          cwd=folder) as server:
        try:
            client = [str(XAMPP / "bin/mariadb"), "--no-defaults", "--protocol=socket",
                      "--socket=" + socket, "--user=root", "--batch", "--skip-column-names"]
            for _ in range(150):
                if server.poll() is not None:
                    raise RuntimeError((folder / "lab.log").read_text()[-1200:])
                if Path(socket).exists() and run(client, folder, "SELECT 1").returncode == 0:
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError(run(client, folder, "SELECT 1").stderr or "Disposable MariaDB timed out")
            yield client, socket
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()


@unittest.skipUnless((XAMPP / "sbin/mariadbd").is_file() and (XAMPP / "bin/php").is_file(),
                     "Optional macOS XAMPP integration unavailable")
class DatabaseExamples(unittest.TestCase):
    def test_mysqli(self):
        with tempfile.TemporaryDirectory(dir="/private/tmp") as tmp, mariadb(Path(tmp)) as (client, socket):
            def sql(query):
                return run(client, tmp, query, check=True).stdout.strip()

            sql("""CREATE DATABASE lab CHARACTER SET utf8mb4;
                USE lab;
                CREATE TABLE students (id INT AUTO_INCREMENT PRIMARY KEY, name TEXT, course TEXT, email TEXT);
                INSERT INTO students(name,course) VALUES ('O''Brien','<BCA>'), ('বাংলা','BCA');
                CREATE TABLE users (id INT PRIMARY KEY, username TEXT, password_hash TEXT);""")
            _, connect, search, register, login, delete, update = php_examples()

            def execute(code, setup):
                result = run([str(XAMPP / "bin/php"), "-d", "mysqli.default_socket=" + socket,
                              "-d", "session.save_path=" + tmp], tmp,
                             connect + "\n$_SERVER['REQUEST_METHOD']='POST';\n" + setup + "\n" + code[5:],
                             env=dict(DB_HOST="localhost", DB_USER="root", DB_PASS="", DB_NAME="lab"))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                return result.stdout

            self.assertEqual(execute(search, ""), "Please enter a student name.")
            self.assertEqual(execute(search, "$_GET['name']=[];"), "Please enter a student name.")
            self.assertEqual(execute(register, "$_POST['student_email']=[];"), "Please enter a valid email address.")
            self.assertEqual(execute(login, "$_POST=['username'=>'sample','password'=>[]];"),
                             "Username and password are required.")
            self.assertEqual(execute(search, """$_GET['name']="O'Brien";"""), "O&#039;Brien - &lt;BCA&gt;<br>")
            self.assertEqual(execute(search, "$_GET['name']='বাংলা';"), "বাংলা - BCA<br>")
            self.assertEqual(execute(register, "$_POST['student_email']='demo'.'@'.'example.invalid';"), "Student saved.")
            self.assertEqual(sql("SELECT COUNT(*) FROM lab.students"), "3")
            self.assertEqual(execute(update, "$_POST=['id'=>1,'course'=>'BBA'];"), "Update request completed.")
            self.assertEqual(sql("SELECT course FROM lab.students WHERE id<=2 ORDER BY id"), "BBA\nBCA")
            self.assertEqual(execute(delete, "$_POST['id']=0;"), "Invalid student ID.")
            self.assertEqual(execute(delete, "$_POST['id']=1;"), "Student deleted.")
            self.assertEqual(sql("SELECT id FROM lab.students ORDER BY id"), "2\n3")
            self.assertEqual(execute(login, """
                $p = bin2hex(random_bytes(16));
                $stmt = $conn->prepare("INSERT INTO users VALUES (1, 'sample', ?)");
                $stmt->execute([password_hash($p, PASSWORD_DEFAULT)]);
                $_POST = ['username'=>'sample', 'password'=>$p];
                register_shutdown_function(function() {echo $_SESSION['user_id'] ?? 'none';});
            """), "1")
