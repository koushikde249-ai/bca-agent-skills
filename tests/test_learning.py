from contextlib import closing
from datetime import date
import json
import os
import sqlite3
import unittest
from unittest.mock import patch

from scripts import doctor, install, notes, progress, routing, validate_skills
from test_tools import LocalCLI


def descriptions():
    return dict(validate_skills.parse_frontmatter(dict(install.payload(name))["SKILL.md"].decode(), name)
                for name in install.SKILLS)


class RoutingTests(unittest.TestCase):
    def test_requested_output_and_ambiguity(self):
        desc = descriptions()
        for prompt, expected in (
            ("Java lab viva", "viva-practice"),
            ("Make flashcards on INNER JOIN", "study-notes-generator"),
            ("Fix PHP CRUD with a LEFT JOIN", "php-mysql-debugger"),
            ("Prepare Java lab then viva", "smart-study-coordinator"),
            ("জাভা প্রোগ্রাম তারপর ভাইভা", "smart-study-coordinator"),
            ("Java lab or standalone SQL?", None),
            ("Viva or mock test?", None),
            ("Java", None),
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(routing.route(prompt, desc), expected)


class ReviewTests(unittest.TestCase):
    def test_progression_failure_and_recovery(self):
        def attempt(day, score=9):
            return dict(topic="SQL", recorded=f"2028-02-{day:02}", score=score, total=10)
        attempts = [attempt(18), attempt(18), attempt(19), attempt(22), attempt(23)]
        for count, days, due in ((1, 1, "19"), (2, 1, "19"), (3, 3, "22"),
                                 (4, 7, "29"), (5, 7, "29")):
            item, = progress.schedule(attempts[:count], [])
            self.assertEqual((item["interval"], item["due"]), (days, "2028-02-" + due))
        attempts.append(attempt(25, 1))
        item, = progress.schedule(attempts, [])
        self.assertEqual(item["mastery"], 50)
        self.assertTrue(item["weak"])
        self.assertEqual(item["due"], "2028-02-26")
        item, = progress.schedule(attempts + [attempt(26)], [])
        self.assertFalse(item["weak"])
        self.assertEqual(item["due"], "2028-02-29")

    def test_override_and_plan_priorities(self):
        base = dict(recorded="2027-12-31", completed=True)
        items = progress.schedule([dict(base, topic="A"), dict(base, topic="B", weak=True),
                                   dict(base, topic="C", revision="2028-01-10")], [])
        result = progress.plan(items, date(2028, 1, 1), 1, 1)
        self.assertEqual(result["sessions"][0]["topic"], "B")
        self.assertEqual(result["deferred"], ["A"])
        self.assertIsNone(items[0]["mastery"])


class PrivateHistory(LocalCLI):
    def legacy(self, version=0):
        self.folder.mkdir(mode=0o700)
        path = self.folder / "bca-progress.sqlite3"
        path.touch(mode=0o600)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""CREATE TABLE study (
                topic TEXT NOT NULL, completed INTEGER NOT NULL, weak INTEGER NOT NULL,
                score REAL, total REAL, revision TEXT, recorded TEXT NOT NULL)""")
            db.execute("INSERT INTO study VALUES ('Keys',1,0,1,2,NULL,'2020-02-28')")
            db.execute(f"PRAGMA user_version = {version}")
        return path

    def test_legacy_read_then_transactional_upgrade(self):
        path = self.legacy()
        original = path.read_bytes()
        self.assertEqual(json.loads(self.progress("due"))[0]["due"], "2020-02-29")
        self.progress("record", "Oops", "--score", "5", "4", success=False)
        self.assertEqual(original, path.read_bytes())
        self.progress("record", "Keys", "--score", "5", "5")
        self.assertEqual(json.loads(self.progress("summary"))[0]["mastery"], 75)
        self.assertEqual(json.loads(self.progress("show"))[0]["score"], 1)
        with closing(sqlite3.connect(path)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT count(*) FROM mistakes").fetchone()[0], 0)

    def test_unknown_database_preserved(self):
        path = self.legacy(99)
        original = path.read_bytes()
        for cmd in ("reset", "delete"):
            self.progress(cmd, "--confirm", success=False)
        self.assertEqual(path.read_bytes(), original)

    def test_notebook_consent_and_erasure(self):
        args = ("mistake", "Joins", "NULL = 0", "Unknown", "Try IS NULL")
        for cmd in ("due", "summary", "notebook", "plan"):
            self.progress(cmd, success=False)
        self.progress(*args, "--consent", success=False)
        self.progress("enable", "--c", success=False)
        self.assertFalse(self.folder.exists())
        self.progress("enable", "--consent")
        self.progress(*args, success=False)
        self.progress("mistake", "X", "bad\nline", "fix", "try", "--consent", success=False)
        for _ in range(2):
            self.progress(*args, "--consent")
        row, = json.loads(self.progress("notebook"))
        self.assertEqual((row["count"], row["correction"]), (2, "Unknown"))
        self.assertEqual(json.loads(self.progress("due")), [])
        self.progress("plan", "--days", "0", success=False)
        result = json.loads(self.progress("plan"))
        self.assertEqual(result["sessions"][0]["action"], "Try IS NULL")
        self.progress("export", "--all")
        export, = self.folder.glob("*.json")
        self.assertEqual(len(json.loads(export.read_text(encoding="utf-8"))["mistakes"]), 2)
        if os.name == "posix":
            self.assertFalse(export.stat().st_mode & 0o077)
        self.progress("reset", "--confirm")
        self.assertEqual(json.loads(self.progress("notebook")), [])
        self.progress("delete", "--confirm")
        self.assertEqual(list(self.folder.iterdir()), [export])

    def test_private_prompt_requires_all_fields(self):
        self.progress("enable", "--consent")
        self.progress("mistake", "--consent", stdin="A\n", success=False)
        self.progress("mistake", "A", "--consent", success=False)
        self.assertEqual(json.loads(self.progress("notebook")), [])
        output = self.progress("mistake", "--consent", stdin="SQL\nMisconception\nRule\nTry again\n")
        self.assertNotIn("Misconception", output)
        self.assertEqual(json.loads(self.progress("notebook"))[0]["exercise"], "Try again")

    def test_unsafe_storage_refused(self):
        path = self.legacy()
        try:
            os.link(path, self.project / "copy")
        except OSError:
            self.skipTest("No hard link permission")
        self.progress("delete", "--confirm", success=False)
        self.assertTrue(path.exists())


class LearningTools(LocalCLI):
    def test_doctor_missing_and_installed(self):
        with patch.object(doctor.shutil, "which", return_value=None), patch("sys.argv", ["doctor"]), \
                patch("builtins.print") as output:
            doctor.main()
        self.assertIn("Add the JDK", str(output.call_args_list))
        report = self.cli("doctor.py")
        self.assertEqual(report.count("absent."), 12)
        self.assertFalse(list(self.project.iterdir()))
        self.install("--skills", "study-notes-generator")
        self.assertIn(f"1/{len(install.SKILLS)}", self.cli("doctor.py"))

    def test_missing_or_wrong_page(self):
        sources = {"ইউনিট.txt": ["One", "দুই and a\nline"]}
        ref = dict(file="ইউনিট.txt", quote="দুই and a line", page=2)
        self.assertEqual(notes.evidence(ref, sources)[1], "ইউনিট.txt, p. 2")
        for change in ({"file": "Wrong.txt"}, {"quote": "One"}, {"page": 1},
                       {"page": 0}, {"page": True}, {"page": None}, {"page": 3}):
            with self.assertRaises(ValueError):
                notes.evidence(dict(ref, **change), sources)
        with self.assertRaises(ValueError):
            notes.render(dict(title="No syllabus", facts=[], generated=[]), {})
        with self.assertRaises(ValueError):
            notes.evidence(dict(ref, page=1), {"ইউনিট.txt": ["দুই and a line"]})

    def test_installed_export(self):
        self.install("--skills", "study-notes-generator")
        folder = self.project / ".agents/skills/study-notes-generator"
        draft = self.project / "draft.json"
        data = dict(title="কী", facts=[dict(file="unit.txt", page=2, quote="<script>")],
                    generated=["Example <b>"])
        draft.write_text(json.dumps(data), encoding="utf-8")
        source = self.project / "unit.txt"
        source.write_text("Other\f<script>", encoding="utf-8")
        helper = folder / "scripts/notes.py"
        self.cli(helper, "md", draft, success=False)
        md = self.cli(helper, "md", draft, source)
        self.assertLess(md.index("unit.txt, p. 2"), md.index("Generated explanations"))
        self.assertNotIn("<script>", md)
        out = self.project / "out.html"
        self.cli(helper, "html", draft, source, "--output", out)
        html = out.read_text(encoding="utf-8")
        self.assertIn("কী", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<b>", html)
        self.cli(helper, "html", draft, source, "--output", out, success=False)

    def test_profile_requires_checked_source_and_real_date(self):
        template = install.ROOT / ".agents/skills/smart-study-coordinator/references/makaut-bca.json"
        self.assertIn("Incomplete", self.cli("notes.py", "profile", template))
        self.assertEqual(json.loads(template.read_text())["subjects"], [])
        ref = dict(file="fixture.txt", quote="Edition A, Term I, Sample 2027-02-28")
        row = dict(semester="Term I", subject="Sample", course_source=ref, term_source=ref,
                   edition_source=ref, exam_kind="official", exam_source=ref, exam_date="2027-02-28")
        data = dict(university="Example", program="Demo", edition="Edition A",
                    status="incomplete", subjects=[row])
        sources = {"fixture.txt": [ref["quote"]]}
        with self.assertRaises(ValueError):
            notes.profile(data, sources)
        row["official_source_checked"] = True
        self.assertIn("1 subject", notes.profile(data, sources))
        self.assertFalse(notes.supports("Term I", "Term II"))
        self.assertFalse(notes.supports("BCA 101", "BCA 1010"))
        for changes in ({"subject": "Invented"}, {"exam_date": "2027-02-29"},
                        {"exam_date": "2027-02-27"}, {"semester": "Term V"}):
            with self.assertRaises(ValueError):
                notes.profile(dict(data, subjects=[dict(row, **changes)]), sources)
