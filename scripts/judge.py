#!/usr/bin/env python3
"""Preview console cases. Only --run with a trusted local Linux Docker/runsc image can execute."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import selectors
import stat
import subprocess
import sys
import tempfile
import time

SAMPLE = [
    {"kind": "normal", "stdin": "7\n", "expected": "49\n"},
    {"kind": "boundary", "stdin": "0\n", "expected": "0\n"},
    {"kind": "boundary", "stdin": "100\n", "expected": "10000\n"},
    {"kind": "invalid", "stdin": "101\n", "expected": "Invalid\n"},
    {"kind": "invalid", "stdin": "abc\n", "expected": "Invalid\n"},
    {"kind": "invalid", "stdin": "", "expected": "Invalid\n"},
]
# One SELECT statement over an isolated in-memory fixture. Output one JSON array per row.
SQL_DRIVER = """
import json, sqlite3, sys
db = sqlite3.connect(':memory:')
db.executescript(sys.stdin.read())
with open('main.sql', encoding='utf-8') as source:
    for row in db.execute(source.read()):
        print(json.dumps(row, ensure_ascii=False))
"""
SQL_SAMPLE = [
    {"kind": kind, "stdin": "CREATE TABLE inputs(n);" + setup, "expected": expected}
    for kind, setup, expected in (
        ("normal", "INSERT INTO inputs VALUES (7);", "[49]\n"),
        ("boundary", "INSERT INTO inputs VALUES (0);", "[0]\n"),
        ("invalid", "INSERT INTO inputs VALUES (NULL);", '["Invalid"]\n'),
    )
]
HINTS = {
    "normal": "Trace the calculation and check extra prompts.",
    "boundary": "Check inclusive bounds and off-by-one errors.",
    "invalid": "Check conversion, EOF and rejected values before computing.",
}
PROGRAMS = {
    "sql": ("main.sql", [], ["python3", "-I", "-B", "-c", SQL_DRIVER]),
    "python": ("main.py", [], ["python3", "-I", "-B", "main.py"]),
    "php": ("main.php", [], ["php", "-n", "main.php"]),
    "c": ("main.c", ["cc", "-std=c11", "main.c", "-o", "main"], ["./main"]),
    "cpp": ("main.cpp", ["c++", "-std=c++17", "main.cpp", "-o", "main"], ["./main"]),
    "java": ("Main.java", ["javac", "-J-Xmx128m", "-proc:none", "-encoding", "UTF-8", "Main.java"],
             ["java", "-Xmx128m", "-XX:ActiveProcessorCount=1", "-cp", ".", "Main"]),
}
WALL_SECONDS = 10
OUTPUT_BYTES = 65536
FLAGS = (
    "--pull=never", "--runtime=runsc", "--network=none", "--read-only",
    "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges=true",
    "--cpus=1", "--memory=384m", "--memory-swap=384m", "--pids-limit=48",
    "--ulimit=nofile=128:128", "--ulimit=core=0:0", "--log-driver=none",
    "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=64m,mode=1777", "--workdir=/tmp",
    "--no-healthcheck", "--interactive", "--entrypoint=python3",
)

# This fixed bootstrap is passed only to the isolated container. Never evaluate
# the submitted text in this process. Even the compiler sees it only inside runsc.
BOOTSTRAP = """
import json, os, subprocess, sys
name, build, run, code, stdin = json.load(sys.stdin)
with open(name, 'x', encoding='utf-8') as out:
    out.write(code)
with open('input', 'xb') as out:
    out.write(stdin.encode('utf-8'))
try:
    if build and subprocess.run(build, stdin=subprocess.DEVNULL, stdout=sys.stderr).returncode:
        sys.exit(120)
    with open('input', 'rb') as stream:
        os.dup2(stream.fileno(), 0)
    os.execvp(run[0], run)
except FileNotFoundError:
    sys.exit(121)
"""


def read_file(path, limit):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError(f"Use a regular UTF-8 file of at most {limit} bytes.")
    return path.read_text(encoding="utf-8-sig")


def validate(cases):
    if not isinstance(cases, list) or not 3 <= len(cases) <= 20:
        raise ValueError("Use 3 to 20 cases.")
    for case in cases:
        if (not isinstance(case, dict) or set(case) != {"kind", "stdin", "expected"}
                or not all(isinstance(s, str) and len(s.encode("utf-8")) <= 8192 for s in case.values())
                or case["kind"] not in HINTS):
            raise ValueError("Each case needs kind, stdin and expected strings up to 8192 bytes.")
    if {case["kind"] for case in cases} != set(HINTS):
        raise ValueError("Include normal, boundary and invalid cases.")


class Unavailable(Exception):
    """No confirmed sandbox result. Never try the host toolchain."""


def bounded(command, payload):
    """Drain both pipes concurrently with a combined byte and wall clock limit."""
    with tempfile.TemporaryFile() as stream, selectors.DefaultSelector() as poll:
        stream.write(payload)
        stream.seek(0)
        with subprocess.Popen(command, stdin=stream, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env={"PATH": "/usr/bin:/bin"}) as child:
            outputs = [bytearray(), bytearray()]
            try:
                poll.register(child.stdout, selectors.EVENT_READ, 0)
                poll.register(child.stderr, selectors.EVENT_READ, 1)
                deadline = time.monotonic() + WALL_SECONDS
                while poll.get_map():
                    left = deadline - time.monotonic()
                    if left <= 0:
                        return "time limit", "", ""
                    for key, _ in poll.select(left):
                        block = os.read(key.fd, 8192)
                        if not block:
                            poll.unregister(key.fileobj)
                            continue
                        outputs[key.data].extend(block)
                        if sum(map(len, outputs)) > OUTPUT_BYTES:
                            return "output limit", "", ""
                try:
                    result = child.wait(timeout=max(0, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    return "time limit", "", ""
                return result, *(s.decode("utf-8", errors="replace") for s in outputs)
            finally:
                if child.poll() is None:
                    child.kill()


class Sandbox:
    def __init__(self, image, config):
        if not sys.platform.startswith("linux") or not Path("/usr/bin/docker").is_file():
            raise Unavailable("Requires a trusted local Linux Docker installation with gVisor.")
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", image):
            raise Unavailable("Use the full immutable ID of an audited local image.")
        self.image = image
        self.docker = ["/usr/bin/docker", "--config", config, "--host", "unix:///var/run/docker.sock"]
        info = json.loads(self.control("info", "--format", "{{json .}}"))
        required = ("MemoryLimit", "SwapLimit", "CpuCfsQuota", "PidsLimit")
        if (not isinstance(info, dict) or info.get("OSType") != "linux"
                or "runsc" not in (info.get("Runtimes") or {})
                or not all(info.get(key) is True for key in required)):
            raise Unavailable("Check runsc and daemon CPU, memory, swap and PID limits.")
        details = json.loads(self.control("image", "inspect", image, "--format", "{{json .}}"))
        if (not isinstance(details, dict) or details.get("Id") != image
                or not isinstance(details.get("Config"), dict) or details["Config"].get("Volumes")):
            raise Unavailable("Use an audited image with no declared volumes.")

    def control(self, *args):
        result = subprocess.run(self.docker + list(args), timeout=8, check=True,
                                stdin=subprocess.DEVNULL, capture_output=True, env={"PATH": "/usr/bin:/bin"})
        return result.stdout.decode("utf-8").strip()

    def check_container(self, cid):
        # Confirm that the daemon retained isolation options before sending code.
        spec = json.loads(self.control("inspect", "--format", "{{json .}}", cid))
        host = spec.get("HostConfig") or {}
        config = spec.get("Config") or {}
        if not (spec.get("Image") == self.image and config.get("User") == "65534:65534"
                and host.get("Runtime") == "runsc" and host.get("NetworkMode") == "none"
                and host.get("ReadonlyRootfs") and host.get("Privileged") is False
                and not host.get("Binds") and not host.get("Devices") and not host.get("CapAdd")
                and "ALL" in (host.get("CapDrop") or [])
                and "no-new-privileges=true" in (host.get("SecurityOpt") or [])
                and host.get("NanoCpus") == 1_000_000_000 and host.get("PidsLimit") == 48
                and host.get("Memory") == host.get("MemorySwap") == 384 * 1024 * 1024
                and all(m.get("Type") == "tmpfs" for m in spec.get("Mounts", []))):
            raise Unavailable("The daemon did not confirm all sandbox restrictions.")

    @contextmanager
    def container(self):
        cid = self.control("create", *FLAGS, self.image, "-I", "-B", "-c", BOOTSTRAP)
        if not re.fullmatch("[0-9a-f]{64}", cid):
            raise Unavailable("No confirmed sandbox ID.")
        try:
            self.check_container(cid)
            yield cid
        finally:
            try:
                self.control("rm", "--force", cid)
            except (subprocess.SubprocessError, OSError) as exc:
                raise Unavailable(f"Check sandbox cleanup for {cid}.") from exc

    def run(self, language, code, stdin):
        payload = json.dumps([*PROGRAMS[language], code, stdin]).encode("utf-8")
        with self.container() as cid:
            status, out, err = bounded(self.docker + ["start", "-ai", cid], payload)
            if isinstance(status, str):
                return status, out, err
            state = json.loads(self.control("inspect", "--format", "{{json .State}}", cid))
            if (state.get("Status") != "exited" or state.get("Error")
                    or state.get("ExitCode") != status or status in (121, 125, 126, 127)):
                raise Unavailable("Check the sandbox image and language runtime.")
            if state.get("OOMKilled"):
                return "memory limit", "", ""
            return status, out, err


def normalized(text):
    return text.replace("\r\n", "\n").removesuffix("\n")


def assess(case, status, output, error):
    result = dict(case, passed=False)
    if isinstance(status, str):
        result["feedback"] = f"Exceeded {status}. Check loops, allocation and printing."
    elif status:
        result["feedback"] = "Compilation failed." if status == 120 else f"Exited with status {status}."
        result["diagnostic"] = error[:500]
    elif normalized(output) != normalized(case["expected"]):
        result["actual"] = output[:500]
        result["feedback"] = HINTS[case["kind"]]
    else:
        result.update(passed=True, feedback="Matched expected stdout.")
    return result


def judge(language, cases, source=None, image=None):
    validate(cases)
    report = {"language": language, "cases": cases, "status": "preview", "score": None,
              "points_per_case": 1, "maximum": len(cases),
              "limits": {"seconds_per_case": WALL_SECONDS, "output_bytes": OUTPUT_BYTES,
                         "memory_mib": 384, "cpus": 1, "pids": 48}}
    if image is None:
        report["reason"] = "No execution requested. These are expected results."
        return report
    results = []
    try:
        with tempfile.TemporaryDirectory() as config:
            sandbox = Sandbox(image, config)
            code = read_file(source, 65536)
            for case in cases:
                observed = sandbox.run(language, code, case["stdin"])
                results.append(assess(case, *observed))
    except (Unavailable, OSError, subprocess.SubprocessError, ValueError) as exc:
        report["reason"] = str(exc) if isinstance(exc, Unavailable) else "Check Docker, runsc, image and source."
        report.update(status="incomplete" if results else "unverified", confirmed_cases=len(results))
        return report
    report.update(status="graded", cases=results, score=sum(r["passed"] for r in results))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("language", choices=PROGRAMS)
    parser.add_argument("--cases", type=Path, help="JSON list. Default exercise squares an integer in 0..100.")
    parser.add_argument("--run", type=Path, metavar="SOURCE", help="Request isolated execution of one file")
    parser.add_argument("--image", help="Trusted local image ID including sha256 prefix")
    args = parser.parse_args()
    if bool(args.run) != bool(args.image):
        parser.error("Isolated execution requires both --run and --image.")
    cases = SQL_SAMPLE if args.language == "sql" else SAMPLE
    if args.cases is not None:
        cases = json.loads(read_file(args.cases, 262144))
    report = judge(args.language, cases, args.run, args.image)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if report["status"] in ("unverified", "incomplete"):
        return 2
    return 1 if report["status"] == "graded" and report["score"] < len(cases) else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(f"Invalid judge input. {exc}")
