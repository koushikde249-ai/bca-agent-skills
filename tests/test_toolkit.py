"""Run reviewed examples in temporary directories and independently check worked results."""
import ipaddress
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

from scripts import install, judge, routing
from test_examples import blocks, run, skill
from test_learning import descriptions


class Toolkit(unittest.TestCase):
    def test_python_square_cases(self):
        code, = blocks(skill("python-lab-helper"), "python")
        with tempfile.TemporaryDirectory() as tmp:
            for case in judge.SAMPLE:
                result = run([sys.executable, "-I", "-c", code], tmp, case["stdin"])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, case["expected"])

    def test_dsa_first_index(self):
        code, = blocks(skill("dsa-tutor"), "python")
        with tempfile.TemporaryDirectory() as tmp:
            result = run([sys.executable, "-I", "-c", code + """
for values in ([], [0], [1, 4, 4, 9], [1, 1, 1], list(range(100))):
    for target in range(-1, 102):
        expected = values.index(target) if target in values else -1
        assert first_index(values, target) == expected
"""], tmp)
            self.assertEqual(result.returncode, 0, result.stderr)

    def compiled(self, language, compiler, standard, expected):
        code, = blocks(skill("c-cpp-lab-helper"), language)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, "exercise." + language)
            source.write_text(code, encoding="utf-8")
            exe = Path(tmp, "exercise.exe")
            result = run([compiler, "-std=" + standard, "-Wall", "-Wextra", "-pedantic",
                          str(source), "-o", str(exe)], tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = run([str(exe)], tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, expected)

    @unittest.skipUnless(shutil.which("cc") or shutil.which("gcc"), "C compiler unavailable")
    def test_c(self):
        self.compiled("c", shutil.which("cc") or shutil.which("gcc"), "c11", "12\n")

    @unittest.skipUnless(shutil.which("c++") or shutil.which("g++"), "C++ compiler unavailable")
    def test_cpp(self):
        self.compiled("cpp", shutil.which("c++") or shutil.which("g++"), "c++17", "Empty\n")

    def test_scheduling_trace(self):
        text = skill("operating-systems-tutor")
        a, burst_a, b, burst_b = map(int, re.search(
            r"A arriving at (\d+) for (\d+) ms and B at (\d+) for (\d+) ms", text).groups())
        start_b = max(a + burst_a, b)
        self.assertIn(f"B [{start_b},{start_b + burst_b})", text)
        self.assertIn(f"mean of {(start_b - b) / 2} ms", text)

    def test_network_example(self):
        text = skill("computer-networks-tutor")
        network = ipaddress.ip_network(re.search(r"192[.0-9]+/\d+", text)[0], strict=False)
        self.assertIn(str(network.netmask), text)
        self.assertIn(f"{network.network_address}–{network.broadcast_address}", text)
        self.assertIn(f"{network.num_addresses - 2} hosts", text)

    def test_finance_example(self):
        text = skill("financial-management-tutor")
        cost, receipt, rate = re.search(r"Pay ₹([\d,]+) now and receive ₹([\d,]+) in two years at (\d+)%", text).groups()
        net = int(receipt.replace(",", "")) / (1 + int(rate) / 100) ** 2 - int(cost.replace(",", ""))
        self.assertIn(f"= ₹{round(net)}.", text)
        self.assertIn(f"{80000 - 50000:,}".translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")), text)

    def test_coordinator_and_career_boundaries(self):
        coordinator = skill("smart-study-coordinator")
        for name in install.SKILLS:
            if name != "smart-study-coordinator":
                self.assertIn(f"| {name} |", coordinator)
        desc = descriptions()
        for prompt, expected in (
            ("Review my college project", "college-project-mentor"),
            ("Mock interview on my resume", "placement-preparation"),
            ("College project viva", "viva-practice"),
            ("College project then mock interview", "smart-study-coordinator"),
            ("C++ lab binary search", "c-cpp-lab-helper"),
            ("Python program binary search time complexity", "dsa-tutor"),
            ("Revision notes on CPU scheduling", "study-notes-generator"),
            ("Financial management mock test", "exam-preparation"),
            ("Computer networks viva", "viva-practice"),
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(routing.route(prompt, desc), expected)
