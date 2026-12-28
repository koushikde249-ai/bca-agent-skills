"""Check discovery metadata and consistency of the student-facing examples."""
import re
import unittest

from scripts import install, routing, validate_skills as validator


def read(name):
    return (validator.SKILLS_DIR / name / "SKILL.md").read_text(encoding="utf-8")


class SkillTests(unittest.TestCase):
    def test_frontmatter_limits(self):
        def parse(name, desc):
            return validator.parse_frontmatter(f"---\nname: {name}\ndescription: >-\n  {desc}\n---\n# Test", "sample")

        self.assertEqual(parse("x" * 64, "a" * 1024), ("x" * 64, "a" * 1024))
        for name in ("A", "-a", "a-", "a--b", "a_b", "a" * 65, "a\nname: b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                parse(name, "text")
        for desc in (" ", "a" * 1025, "a\ndescription: b"):
            with self.assertRaises(ValueError):
                parse("sample", desc)

    def test_routes_in_both_languages(self):
        descriptions = {}
        self.assertEqual(set(routing.CASES), set(install.SKILLS) | {None})
        for name in install.SKILLS:
            found, desc = validator.parse_frontmatter(read(name), name)
            self.assertEqual(name, found)
            descriptions[name] = desc
        for expected, prompts in routing.CASES.items():
            self.assertTrue(any(re.search("[\u0980-\u09ff]", p) for p in prompts))
            for prompt in prompts:
                with self.subTest(prompt=prompt):
                    self.assertEqual(routing.candidates(prompt, descriptions),
                                     {expected} if expected else set())

    def test_route_collision_detected(self):
        a, b = install.SKILLS[:2]
        self.assertEqual(routing.candidates("Java lab", {a: "Java lab", b: "Java lab"}), {a, b})

    def test_mock_paper_matches_uploaded_marks(self):
        example = read("exam-preparation").split("### Test Case 1")[1].split("### Test Case 2")[0]
        uploaded, output = example.split("**Example Output**")
        paper = output.split("**Mini Model Paper")[1].split("**3-Day Revision Plan")[0]
        marks = re.findall(r"\*\((\d+) marks", paper)
        self.assertEqual(sum(map(int, marks)), 20)
        self.assertEqual(paper.count("[Predicted / Model Question]"), 1)
        sources = re.findall(r"\[Verified Past Question — (\d+) Paper.*?\*\((\d+) marks", paper)
        self.assertEqual(len(sources), 2)
        for year, points in sources:
            self.assertRegex(uploaded, rf"{year} Paper.*?\({points} marks\)")
        self.assertIn("**Withholds the answer key**", read("exam-preparation"))

    def test_viva_scoring(self):
        session = read("viva-practice").split("### Scenario 5")[1].split("### Scenario 6")[0]
        scores = [float(x) for x in re.findall(r"`([0-9.]+)/1`", session)]
        self.assertEqual(len(scores), 4)
        self.assertIn(f"{sum(scores)} / {len(scores)}", session)
        self.assertIn(f"{sum(scores) / len(scores):.1%}", session)
        self.assertIn("zero attempts", read("viva-practice"))

    def test_lesson_gate(self):
        doc = read("syllabus-tutor")
        example, doubt, advance, missing = doc.split("### Test Case ")[1:]
        self.assertIn("Topic 1 of 3", example)
        self.assertIn("Next Topic", example)
        self.assertNotIn("Topic 2 of 3", example + doubt)
        self.assertIn("Stays on Topic 1", doubt)
        self.assertIn("Topic 2 of 3: Method Overriding", advance)
        self.assertIn("paste/upload", missing)

    def test_php_guard(self):
        doc = dict(install.payload("php-mysql-debugger"))["references/examples.md"].decode("utf-8")
        errors = []
        validator.check_fixed_php_security("php-mysql-debugger", doc, errors)
        self.assertFalse(errors)
        validator.check_fixed_php_security("php-mysql-debugger", doc.replace("->prepare(", "->query("), errors)
        self.assertTrue(errors)
