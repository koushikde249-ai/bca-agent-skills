#!/usr/bin/env python3
"""Lightweight standard-library validator for bca-agent-skills.

Usage:
    python3 scripts/validate_skills.py
"""

from __future__ import annotations

import os
import pathlib
import re
import sys

if __package__:
    from .install import SKILLS, STUDY, REFERENCES, HELPERS, payload
    from .routing import CASES, candidates
else:
    from install import SKILLS, STUDY, REFERENCES, HELPERS, payload
    from routing import CASES, candidates

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".agents" / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

SECRET_PATTERNS = [
    ("API key/token", re.compile(r"(?i)(api[_-]?key|access[_-]?token|secret[_-]?key|ghp_|sk-[a-zA-Z0-9]{10,}|AIza[0-9A-Za-z_-]{20,})")),
    ("Email address", re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
    ("Private key", re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("Hardcoded /Users path", re.compile(r"/Users/[a-zA-Z0-9._-]+")),
]


def parse_frontmatter(text: str, path: pathlib.Path) -> tuple[str, str]:
    """Check the project's two-field YAML subset, without a YAML dependency."""
    match = re.fullmatch(
        r"---\nname: ([a-z0-9-]+)\ndescription: (?:>[-+]?\n((?:  [^ \t\n][^\n]*\n)+)|([^\n]+)\n)---\n(.+)",
        text, re.S,
    )
    if not match:
        raise ValueError(f"{path}: expected name and description in project frontmatter format")
    name, folded, plain, body = match.groups()
    if len(name) > 64 or not NAME_RE.fullmatch(name) or name in {"no", "yes", "on", "off", "true", "false", "null"} or name.isdigit():
        raise ValueError(f"{path}: invalid skill name")
    if plain and (not plain[0].isalpha() or ": " in plain or " #" in plain or plain.endswith(":")):
        raise ValueError(f"{path}: use a folded description for special YAML characters")
    desc = " ".join(line.strip() for line in (folded or plain).splitlines())
    if not 1 <= len(desc) <= 1024 or not body.strip():
        raise ValueError(f"{path}: expected a 1..1024 character description and instructions")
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
        if not resolved.is_relative_to(ROOT) or not resolved.exists():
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
    descriptions: dict[str, str] = {}

    if not SKILLS_DIR.is_dir():
        print(f"ERROR: skills directory not found: {SKILLS_DIR}")
        return 1

    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    for name in sorted(set(SKILLS) - {p.parent.name for p in skill_files}):
        errors.append(f"Missing required skill {name}")
    for folder in SKILLS_DIR.iterdir():
        if folder.is_dir() and folder.name not in SKILLS:
            errors.append(f"Unregistered skill folder {folder.name}")
    if not skill_files:
        print("ERROR: no SKILL.md files found")
        return 1

    print(f"Validating {len(skill_files)} skill(s) in .agents/skills/ ...\n")

    for sf in skill_files:
        folder = sf.parent.name
        rel = sf.relative_to(ROOT)
        if sf.is_symlink() or sf.parent.is_symlink():
            errors.append(f"{rel}: refusing linked skill")
            continue
        try:
            text = sf.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{rel}: cannot read as UTF-8")
            continue

        if not NAME_RE.match(folder):
            errors.append(f"{rel}: folder name '{folder}' must be lowercase hyphenated")

        try:
            name, desc = parse_frontmatter(text, rel)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        if name != folder:
            errors.append(f"{rel}: frontmatter name '{name}' != folder '{folder}'")
        if len(desc) < 50:
            errors.append(f"{rel}: description length {len(desc)} below project minimum of 50 chars")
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

        if name in STUDY and not all(term in text for term in ("explicit consent", "scripts/progress.py", "session-only")):
            errors.append(f"{rel}: missing optional tracking safeguards")
        if not re.search(r"(?i)never claim|never say", text):
            errors.append(f"{rel}: missing honest verification guidance")
        check_fixed_php_security(name, text, errors)
        check_links(sf, errors)
        if len(text.splitlines()) >= 500:
            errors.append(f"{rel}: move details to supporting references")
        try:
            files = dict(payload(folder))
            for helper, owners in HELPERS.items():
                if folder in owners and not any(f"scripts/{helper}" in data.decode("utf-8")
                                                for key, data in files.items() if key.endswith(".md")):
                    errors.append(f"{rel}: missing helper guidance for {helper}")
            for resource in REFERENCES.get(folder, ()):
                path = sf.parent / "references" / resource
                if resource.endswith(".md"):
                    check_links(path, errors)
                    check_fixed_php_security(name, path.read_text(encoding="utf-8"), errors)
                if not any(resource in data.decode("utf-8") for key, data in files.items() if key.endswith(".md")):
                    errors.append(f"{rel}: unreferenced resource {resource}")
        except (OSError, ValueError) as exc:
            errors.append(f"{rel}: invalid payload ({exc})")
        print(f"  Checked  {name:<20} desc={len(desc):>3} chars, lines={len(text.splitlines()):>3}")

    for doc_name in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md", "docs/AGENSI.md"):
        doc = ROOT / doc_name
        if doc.is_file():
            check_links(doc, errors)
        else:
            errors.append(f"Missing {doc_name}")

    # Skip private records and generated artifacts. Never echo matching values.
    ignored = {".git", ".venv", "dist", "__pycache__", ".bca-agent-skills"}
    for directory, dirs, files in os.walk(ROOT):
        parent = pathlib.Path(directory)
        dirs[:] = [d for d in dirs if d not in ignored]
        for filename in files:
            p = parent / filename
            if p.is_symlink() or filename.startswith("bca-progress") or p == pathlib.Path(__file__).resolve():
                continue
            try:
                content = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for label, pat in SECRET_PATTERNS:
                for m in pat.finditer(content):
                    ln = content.count("\n", 0, m.start()) + 1
                    errors.append(f"Secret/PII hit ({label}) in {p.relative_to(ROOT)}:{ln}")

    print(f"Checking {sum(map(len, CASES.values()))} offline routing cases...")
    for expected, prompts in CASES.items():
        for prompt in prompts:
            found = candidates(prompt, descriptions)
            if found != ({expected} if expected else set()):
                errors.append(f"Trigger mismatch for {expected}: {prompt} -> {sorted(found)}")

    if set(CASES) != set(SKILLS) | {None}:
        errors.append("Routing inventory differs from installed skills")
    for doc in ("README.md", "docs/AGENSI.md"):
        path = ROOT / doc
        if path.is_file():
            content = path.read_text(encoding="utf-8")
            for skill in SKILLS:
                if skill not in content:
                    errors.append(f"Missing {skill} from {doc}")
    if errors:
        print(f"\nValidation FAILED ({len(errors)} error(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nValidation PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
