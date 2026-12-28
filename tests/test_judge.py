"""Exercise the judge protocol without running submissions on the host."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from scripts import judge
from test_tools import LocalCLI

IMAGE = "sha256:" + "a" * 64
CID = "b" * 64
INFO = dict(OSType="linux", Runtimes={"runsc": {}}, MemoryLimit=True, SwapLimit=True,
            PidsLimit=True, CpuCfsQuota=True)
HOST = dict(Runtime="runsc", NetworkMode="none", ReadonlyRootfs=True, Privileged=False,
            CapDrop=["ALL"], SecurityOpt=["no-new-privileges=true"], NanoCpus=1_000_000_000,
            PidsLimit=48, Memory=384 * 1024 * 1024, MemorySwap=384 * 1024 * 1024)
SPEC = dict(Image=IMAGE, Config=dict(User="65534:65534"), HostConfig=HOST)
INSPECT = json.dumps(dict(Id=IMAGE, Config={}))
STATE = json.dumps(dict(Status="exited", ExitCode=0, Error=""))


class JudgeTests(LocalCLI):
    def test_previews_and_installation(self):
        with patch.object(subprocess, "Popen", side_effect=AssertionError):
            for lang in judge.PROGRAMS:
                preview = judge.judge(lang, judge.SAMPLE)
                self.assertIsNone(preview["score"])
                self.assertEqual(preview["status"], "preview")
                self.assertEqual(preview["maximum"], 6)
        self.install("--skills", "python-lab-helper")
        helper = self.project / ".agents/skills/python-lab-helper/scripts/judge.py"
        cases = self.project / "cases.json"
        cases.write_text(json.dumps(judge.SAMPLE), encoding="utf-8")
        self.assertEqual(json.loads(self.cli(helper, "python", "--cases", cases))["cases"], judge.SAMPLE)
        self.cli(helper, "python", "--run", "demo.py", success=False)

    def test_trusted_sql_fixture_driver(self):
        sql = "SELECT CASE WHEN n BETWEEN 0 AND 100 THEN n*n ELSE 'Invalid' END FROM inputs;"
        (self.project / "main.sql").write_text(sql, encoding="utf-8")
        for case in judge.SQL_SAMPLE:
            result = subprocess.run([sys.executable, "-I", "-c", judge.SQL_DRIVER],
                                    cwd=self.project, text=True, input=case["stdin"],
                                    capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, case["expected"])
        self.assertEqual(json.loads(self.cli("judge.py", "sql"))["cases"], judge.SQL_SAMPLE)

    def test_invalid_cases(self):
        for cases in ([], judge.SAMPLE[:3], judge.SAMPLE * 4,
                      judge.SAMPLE + [dict(judge.SAMPLE[0], expected=7)],
                      judge.SAMPLE + [dict(judge.SAMPLE[0], stdin="x" * 8193)],
                      judge.SAMPLE + [dict(judge.SAMPLE[0], command="other")]):
            with self.assertRaises(ValueError):
                judge.validate(cases)

    def test_no_isolation_never_reads_or_runs_source(self):
        with patch.object(sys, "platform", "darwin"), patch.object(judge, "read_file") as read, \
                patch.object(subprocess, "Popen") as launch:
            report = judge.judge("python", judge.SAMPLE, self.project / "demo.py", IMAGE)
            self.assertEqual(report["status"], "unverified")
            self.assertEqual(report["cases"], judge.SAMPLE)
            self.assertIsNone(report["score"])
            read.assert_not_called()
            launch.assert_not_called()

    def test_scores_and_feedback(self):
        case = judge.SAMPLE[0]
        self.assertTrue(judge.assess(case, 0, "49\r\n", "")["passed"])
        self.assertFalse(judge.assess(case, 0, "49 \n", "")["passed"])
        self.assertIn("Compilation", judge.assess(case, 120, "", "error")["feedback"])
        for status in ("memory limit", "output limit", "time limit", 1):
            self.assertFalse(judge.assess(case, status, "49", "")["passed"])
        with patch.object(judge, "Sandbox") as runner:
            runner.return_value.run.side_effect = [(0, c["expected"], "") for c in judge.SAMPLE[:-1]] + [(0, "", "")]
            report = judge.judge("php", judge.SAMPLE, Path(__file__), IMAGE)
            self.assertEqual(report["score"], 5)
            self.assertIn("EOF", report["cases"][-1]["feedback"])
            runner.return_value.run.side_effect = [(0, "49", ""), judge.Unavailable("No result")]
            report = judge.judge("python", judge.SAMPLE, Path(__file__), IMAGE)
            self.assertEqual(report["status"], "incomplete")
            self.assertIsNone(report["score"])

    @unittest.skipIf(os.name == "nt", "Pipe selectors apply to the POSIX runner")
    def test_actual_pipe_limits_on_fixed_trusted_commands(self):
        def launch(code):
            return judge.bounded([sys.executable, "-I", "-c", code], b"hello")
        self.assertEqual(launch("import sys; print(sys.stdin.read())"), (0, "hello\n", ""))
        self.assertEqual(launch("import sys; sys.stderr.write('x'*70000)")[0], "output limit")
        with patch.object(judge, "WALL_SECONDS", 0.1):
            self.assertEqual(launch("import time; time.sleep(3)")[0], "time limit")


@patch.object(sys, "platform", "linux")
@patch.object(Path, "is_file", return_value=True)
class SandboxProtocol(unittest.TestCase):
    def test_disabled_guards(self, _):
        for change in ({"Runtimes": {"runc": {}}}, {"PidsLimit": False}, {"MemoryLimit": False}):
            with patch.object(judge.Sandbox, "control", return_value=json.dumps(dict(INFO, **change))):
                with self.assertRaises(judge.Unavailable):
                    judge.Sandbox(IMAGE, "config")
        with self.assertRaises(judge.Unavailable):
            judge.Sandbox("latest", "config")
        with patch.object(judge.Sandbox, "control", side_effect=[
                json.dumps(INFO), json.dumps(dict(Id=IMAGE, Config={"Volumes": {"/home": {}}}))]):
            with self.assertRaises(judge.Unavailable):
                judge.Sandbox(IMAGE, "config")

    def test_command_and_cleanup(self, _):
        with patch.object(judge.Sandbox, "control", side_effect=[
                json.dumps(INFO), INSPECT, CID, json.dumps(SPEC), STATE, CID]) as control, \
                patch.object(judge, "bounded", return_value=(0, "4", "")) as bounded:
            sandbox = judge.Sandbox(IMAGE, "config")
            sample = "program supplied only on stdin"
            self.assertEqual(sandbox.run("c", sample, "2"), (0, "4", ""))
            create = control.call_args_list[2].args
            for flag in ("--network=none", "--read-only", "--runtime=runsc", "--pull=never",
                         "--cap-drop=ALL", "--memory=384m", "--pids-limit=48", "--cpus=1"):
                self.assertIn(flag, create)
            self.assertNotIn(sample, repr(create))
            command, payload = bounded.call_args.args
            self.assertEqual(command[-3:], ["start", "-ai", CID])
            self.assertEqual(json.loads(payload)[-2:], [sample, "2"])
            control.assert_called_with("rm", "--force", CID)

    def test_refuse_downgraded_container_before_submission(self, _):
        unsafe = dict(SPEC, HostConfig=dict(HOST, Runtime="runc"))
        with patch.object(judge.Sandbox, "control", side_effect=[
                json.dumps(INFO), INSPECT, CID, json.dumps(unsafe), CID]) as control, \
                patch.object(judge, "bounded") as runner:
            with self.assertRaises(judge.Unavailable):
                judge.Sandbox(IMAGE, "config").run("python", "example", "")
            runner.assert_not_called()
            control.assert_called_with("rm", "--force", CID)

    def test_cleanup_after_attach_error(self, _):
        with patch.object(judge.Sandbox, "control", side_effect=[
                json.dumps(INFO), INSPECT, CID, json.dumps(SPEC), CID]) as control, \
                patch.object(judge, "bounded", side_effect=OSError):
            with self.assertRaises(OSError):
                judge.Sandbox(IMAGE, "config").run("java", "example", "")
            control.assert_called_with("rm", "--force", CID)
