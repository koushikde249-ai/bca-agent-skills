import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts import install, package

ROOT = install.ROOT


class LocalCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.project = self.home / "My lab"
        self.project.mkdir()
        self.folder = self.home / ".bca-agent-skills"
        self.env = dict(os.environ, USERPROFILE=tmp.name, HOME=tmp.name, PYTHONUTF8="1")

    def cli(self, script, *args, stdin="", success=True):
        result = subprocess.run([sys.executable, ROOT / "scripts" / script, *args],
                                env=self.env, cwd=self.project, timeout=15,
                                input=stdin, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def install(self, *args, **kwargs):
        return self.cli("install.py", "--project", self.project, "--agent", "codex", *args, **kwargs)

    def progress(self, *args, **kwargs):
        return self.cli("progress.py", *args, **kwargs)


class InstallTests(LocalCLI):
    def test_all_destinations(self):
        paths = {
            "claude": (".claude", ".claude"), "cursor": (".cursor", ".cursor"),
            "codex": (".agents", ".agents"), "copilot": (".github", ".copilot"),
            "gemini": (".gemini", ".gemini"), "antigravity": (".agents", ".gemini/config"),
        }
        for agent, (local, personal) in paths.items():
            with self.subTest(agent=agent):
                target = self.project / agent
                target.mkdir()
                self.cli("install.py", "--project", target, "--agent", agent, "--skills", "all")
                self.cli("install.py", "--user", "--agent", agent, "--skills", "all")
                for folder in (target / local / "skills", self.home / personal / "skills"):
                    self.assertEqual({p.name for p in folder.iterdir()}, set(install.SKILLS))
                    for skill in install.SKILLS:
                        md = folder / skill / "SKILL.md"
                        self.assertEqual(md.read_bytes(), (ROOT / ".agents/skills" / skill / "SKILL.md").read_bytes())
                        self.assertEqual((md.parent / "scripts/progress.py").exists(), skill in install.STUDY)
                        for relative, content in install.payload(skill):
                            self.assertEqual((md.parent / relative).read_bytes(), content)
        self.assertFalse(self.folder.exists())

    def test_interactive_subset(self):
        self.cli("install.py", stdin=f"claude\n{self.project}\n1 6\n")
        self.assertEqual({p.parent.name for p in self.project.rglob("SKILL.md")},
                         {"java-lab-helper", "viva-practice"})

    def test_dry_run_and_invalid_input(self):
        self.install("--skills", "all", "--dry-run")
        self.install("--skills", "../../other", success=False)
        self.install("--skills", "all", "viva-practice", success=False)
        self.assertFalse(list(self.project.iterdir()))

    def test_each_overwrite_requires_consent(self):
        self.install("--skills", "viva-practice")
        folder = self.project / ".agents/skills/viva-practice"
        md, helper = folder / "SKILL.md", folder / "scripts/progress.py"
        extra = folder / "notes.txt"
        for file in (md, helper, extra):
            file.write_text("keep")
        self.install("--skills", "viva-practice", success=False)
        self.assertEqual(md.read_text(), "keep")
        self.install("--skills", "viva-practice", stdin="no\nyes\n", success=False)
        self.assertEqual(md.read_text(), "keep")
        self.assertEqual(helper.read_bytes(), (ROOT / "scripts/progress.py").read_bytes())
        self.install("--skills", "viva-practice", stdin="yes\n")
        self.assertEqual(extra.read_text(), "keep")
        self.assertEqual(self.install("--skills", "viva-practice").count("Unchanged"), 2)

    def test_linked_directory(self):
        try:
            (self.project / ".agents").symlink_to(self.home, target_is_directory=True)
        except OSError:
            self.skipTest("Cannot create directory symlinks")
        self.install("--skills", "all", stdin="yes\n", success=False)
        self.assertFalse((self.home / "skills").exists())


class ProgressTests(LocalCLI):
    def test_no_implicit_storage(self):
        self.progress("status")
        for args in (["enable"], ["record", "Keys", "--weak"], ["show"], ["export"],
                     ["delete", "--confirm"], ["reset", "--confirm"]):
            self.progress(*args, success=False)
        self.assertFalse(self.folder.exists())

    def test_shared_history_and_lifecycle(self):
        self.install("--skills", *install.STUDY)
        self.progress("enable", "--consent")
        for name, flags in zip(install.STUDY, (["--completed"], ["--weak", "--revision", "2028-02-29"],
                                             ["--score", "1.5", "2"])):
            self.cli(self.project / ".agents/skills" / name / "scripts/progress.py", "record", "ডেটাবেস", *flags)
        for args in (["enable", "--consent"], ["reset"], ["delete"]):
            self.progress(*args, success=False)
        entries = json.loads(self.progress("show"))
        self.assertEqual(len(entries), 3)
        self.assertTrue(entries[0]["completed"])
        self.assertEqual(entries[0]["topic"], "ডেটাবেস")
        self.assertTrue(entries[1]["weak"])
        self.assertEqual(entries[1]["revision"], "2028-02-29")
        self.assertEqual((entries[2]["score"], entries[2]["total"]), (1.5, 2))
        for _ in range(2):
            self.progress("export")
        exports = list(self.folder.glob("bca-progress-*.json"))
        self.assertEqual(len(exports), 2)
        self.progress("reset", "--confirm")
        self.assertEqual(json.loads(self.progress("show")), [])
        self.progress("delete", "--confirm")
        self.assertEqual(set(self.folder.iterdir()), set(exports))
        self.assertEqual(json.loads(exports[0].read_text(encoding="utf-8")), entries)
        self.progress("record", "Keys", "--weak", success=False)

    def test_invalid_entries(self):
        self.progress("enable", "--consent")
        for arguments in (["Keys"], [" ", "--completed"], ["A", "--revision", "2027-02-29"],
                          ["A", "--score", "0", "0"], ["A", "--score", "1", "inf"],
                          ["A", "--score", "nan", "2"], ["A", "--score", "5", "4"]):
            self.progress("record", *arguments, success=False)
        self.assertEqual(json.loads(self.progress("show")), [])


class PackagingTests(LocalCLI):
    def test_allowlist_and_integrity(self):
        target = self.home / "pack.zip"
        digest = package.build(target)
        self.assertEqual(digest, package.build(self.home / "second.zip"))
        expected = {"LICENSE", "README.md"} | {name + "/SKILL.md" for name in install.SKILLS}
        expected.update(name + "/scripts/progress.py" for name in install.STUDY)
        expected.update(name + "/scripts/judge.py" for name in (
            "java-lab-helper", "php-mysql-debugger", "sql-lab-helper", "dsa-tutor", "python-lab-helper", "c-cpp-lab-helper"))
        expected.update({
            "php-mysql-debugger/references/examples.md",
            "smart-study-coordinator/references/review.md",
            "smart-study-coordinator/references/profiles.md",
            "smart-study-coordinator/references/makaut-bca.json",
            "smart-study-coordinator/scripts/notes.py",
            "study-notes-generator/scripts/notes.py",
            "study-notes-generator/references/formats.md",
        })
        with zipfile.ZipFile(target) as z:
            self.assertEqual(set(z.namelist()), expected)
            self.assertEqual(z.read("LICENSE"), (ROOT / "LICENSE").read_bytes())
        with zipfile.ZipFile(target, "a") as z:
            z.writestr("bca-progress-fake.json", "[]")
        with self.assertRaises(ValueError):
            package.build(target)

    def test_excludes_unlisted_files(self):
        import shutil
        clone = self.project
        for directory in (".agents", "scripts", "docs"):
            shutil.copytree(ROOT / directory, clone / directory)
        shutil.copyfile(ROOT / "LICENSE", clone / "LICENSE")
        (clone / ".agents/skills/java-lab-helper/.env").write_text("private")
        (clone / "scripts/bca-progress-sample.json").write_text("private")
        original = package.manifest()
        with patch.object(install, "ROOT", clone):
            self.assertEqual(package.manifest(), original)
            template = clone / ".agents/skills/smart-study-coordinator/references/makaut-bca.json"
            template.write_text('{"subjects": ["private"]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "blank MAKAUT"):
                package.manifest()

    def test_unexpected_metadata_rejected(self):
        target = self.home / "pack.zip"
        package.build(target)
        with zipfile.ZipFile(target, "a") as archive:
            archive.comment = b"extra private data"
        with self.assertRaises(ValueError):
            package.build(target)
