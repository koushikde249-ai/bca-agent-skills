#!/usr/bin/env python3
"""Lightweight standard-library validator for bca-agent-skills.

Usage:
    python3 scripts/validate_skills.py
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".agents" / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

TRIGGER_TESTS = [
    (
        "java-lab-helper",
        "Write a Java lab program to check palindrome and test it.",
        ["java", "lab", "program", "test"],
    ),
    (
        "java-lab-helper",
        "Help me fix and compile my Java lab assignment using javac.",
        ["java", "lab", "fix", "compil"],
    ),
    (
        "php-mysql-debugger",
        "My PHP + MySQL login query fails with headers already sent and SQL error.",
        ["php", "mysql", "login", "sql", "error"],
    ),
    (
        "php-mysql-debugger",
        "Debug my PHP CRUD form using prepared statements.",
        ["php", "crud", "form", "prepared statements", "debug"],
    ),
    (
        "viva-practice",
        "Take my OOP and DBMS viva one question at a time with score.",
        ["viva", "oop", "dbms", "one question at a time", "score"],
    ),
    (
        "viva-practice",
        "Run a mock oral exam on Java code-output prediction.",
        ["mock oral", "java", "code-output", "viva"],
    ),
    (
        "syllabus-tutor",
        "Teach my uploaded syllabus one topic at a time with analogies and wait for Next Topic.",
        ["teach", "uploaded syllabus", "one topic at a time", "analogies", "next topic"],
    ),
    (
        "syllabus-tutor",
        "Explain the next unit from my syllabus in detailed Bengali with practice questions.",
        ["syllabus", "bengali", "practice questions", "detailed"],
    ),
    (
        "exam-preparation",
        "Analyze my uploaded previous-year papers and create a model paper and revision plan.",
        ["analyze", "previous-year", "model paper", "revision plan"],
    ),
    (
        "exam-preparation",
        "Build a mock test with answer key and topic priorities from my syllabus and past papers.",
        ["mock test", "answer key", "topic priorities", "past"],
    ),
    (
        "sql-lab-helper",
        "Teach SQL INNER JOIN, GROUP BY aggregation, and 3NF normalization on an isolated test database.",
        ["sql", "join", "aggregation", "normalization", "isolated"],
    ),
    (
        "sql-lab-helper",
        "Help me run and verify a database practical query with subqueries and HAVING.",
        ["sql", "database practical", "quer", "verify"],
    ),
]

SECRET_PATTERNS = [
    ("API key/token", re.compile(r"(?i)(api[_-]?key|access[_-]?token|secret[_-]?key|ghp_|sk-[a-zA-Z0-9]{10,}|AIza[0-9A-Za-z_-]{20,})")),
    ("Email address", re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
    ("Private key", re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("Hardcoded /Users path", re.compile(r"/Users/[a-zA-Z0-9._-]+")),
]


def parse_frontmatter(text: str, path: pathlib.Path) -> tuple[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing YAML frontmatter block")
    fm = m.group(1)

    nm = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    if not nm:
        raise ValueError(f"{path}: missing frontmatter 'name'")
    name = nm.group(1)

    folded = re.search(r"^description:\s*>[-+]?\s*\n((?:[ \t]+.+\n?)+)", fm, re.M)
    if folded:
        desc = " ".join(line.strip() for line in folded.group(1).splitlines())
    else:
        plain = re.search(r"^description:\s*(.+)$", fm, re.M)
        if not plain:
            raise ValueError(f"{path}: missing frontmatter 'description'")
        desc = plain.group(1).strip().strip("'\"")
    return name, desc


def strip_code_fences(md_text: str) -> str:
    return re.sub(r"```.*?```", "", md_text, flags=re.S)


def check_links(doc_path: pathlib.Path, errors: list[str]) -> None:
    text = strip_code_fences(doc_path.read_text(encoding="utf-8"))
    for _label, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        if not clean:
            continue
        resolved = (doc_path.parent / clean).resolve()
        if not resolved.exists():
            errors.append(f"Broken link in {doc_path.relative_to(ROOT)}: {target}")


def check_fixed_php_security(skill_name: str, text: str, errors: list[str]) -> None:
    if skill_name != "php-mysql-debugger":
        return
    sections = re.split(r"\n### Example \d+:", text)[1:]
    for idx, sec in enumerate(sections, 1):
        if "**Expected Output**" not in sec:
            continue
        out = sec.split("**Expected Output**", 1)[1]
        for b_idx, block in enumerate(re.findall(r"[ \t]*```php\n(.*?)\n[ \t]*```", out, re.S), 1):
            if "mysql_" in block:
                errors.append(f"{skill_name} Ex{idx}#{b_idx}: deprecated mysql_* found")
            if "->query(" in block:
                errors.append(f"{skill_name} Ex{idx}#{b_idx}: raw ->query() found")
            if "secret123" in block:
                errors.append(f"{skill_name} Ex{idx}#{b_idx}: hardcoded credential found")
            for sql in re.findall(r'->prepare\("([^"]+)"\)', block):
                if "$" in sql:
                    errors.append(f"{skill_name} Ex{idx}#{b_idx}: interpolated var in SQL: {sql}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    descriptions: dict[str, str] = {}

    if not SKILLS_DIR.is_dir():
        print(f"ERROR: skills directory not found: {SKILLS_DIR}")
        return 1

    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if not skill_files:
        print("ERROR: no SKILL.md files found")
        return 1

    print(f"Validating {len(skill_files)} skill(s) in .agents/skills/ ...\n")

    for sf in skill_files:
        folder = sf.parent.name
        rel = sf.relative_to(ROOT)
        text = sf.read_text(encoding="utf-8")

        if not NAME_RE.match(folder):
            errors.append(f"{rel}: folder name '{folder}' must be lowercase hyphenated")

        try:
            name, desc = parse_frontmatter(text, rel)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if name != folder:
            errors.append(f"{rel}: frontmatter name '{name}' != folder '{folder}'")
        if not (50 <= len(desc) <= 450):
            errors.append(f"{rel}: description length {len(desc)} outside 50..450 chars")
        if name in descriptions:
            errors.append(f"{rel}: duplicate skill name '{name}'")
        descriptions[name] = desc.lower()

        if "\n# " not in "\n" + text:
            errors.append(f"{rel}: missing top-level '# ' heading")
        has_example = bool(re.search(r"(###\s+(Example|Scenario)\b|##\s+Examples?\b|##\s+Realistic)", text))
        if not has_example:
            errors.append(f"{rel}: missing example/scenario section")
        if not re.search(r"(?i)(never|do not).*(invent|fabricat)", text):
            errors.append(f"{rel}: missing anti-fabrication rule")
        if not re.search(r"(?i)(bengali|বাংলা)", text):
            errors.append(f"{rel}: missing Bengali language guidance")

        check_fixed_php_security(name, text, errors)
        check_links(sf, errors)
        print(f"  OK  {name:<20} desc={len(desc):>3} chars, lines={len(text.splitlines()):>3}")

    # Check relative links in root markdown docs
    for doc_name in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md"):
        doc = ROOT / doc_name
        if doc.exists():
            check_links(doc, errors)

    # Secrets / PII scan across working tree (excluding .git)
    for p in sorted(ROOT.rglob("*")):
        if ".git" in p.parts or p.is_dir():
            continue
        if p == pathlib.Path(__file__).resolve():
            continue
        content = p.read_text(encoding="utf-8", errors="ignore")
        for label, pat in SECRET_PATTERNS:
            for m in pat.finditer(content):
                ln = content.count("\n", 0, m.start()) + 1
                errors.append(f"Secret/PII hit ({label}) in {p.relative_to(ROOT)}:{ln}: {m.group(0)}")

    # Trigger-routing overlap check across all currently installed skills
    print("\nChecking skill trigger routing:")
    for expected, prompt, keywords in TRIGGER_TESTS:
        if expected not in descriptions:
            continue
        scores = {n: sum(1 for kw in keywords if kw in d) for n, d in descriptions.items()}
        best_score = max(scores.values())
        winners = [n for n, s in scores.items() if s == best_score]
        if expected not in winners or best_score < 2:
            errors.append(f"Trigger mismatch for {expected}: '{prompt}' -> {scores}")
            print(f"  FAIL [{expected}] {scores}  '{prompt[:52]}...'")
        elif len(winners) > 1:
            warnings.append(f"Trigger tie for {expected} ({winners}): '{prompt}' -> {scores}")
            print(f"  WARN [{expected}] tie={winners} {scores}  '{prompt[:46]}...'")
        else:
            print(f"  PASS [{expected}] {scores[expected]}/{len(keywords)}  '{prompt[:54]}...'")

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\nValidation FAILED ({len(errors)} error(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nValidation PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
