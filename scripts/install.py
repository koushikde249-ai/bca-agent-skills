#!/usr/bin/env python3
"""Install selected BCA skills using only Python's standard library."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("java-lab-helper", "php-mysql-debugger", "sql-lab-helper",
          "syllabus-tutor", "exam-preparation", "viva-practice",
          "smart-study-coordinator", "study-notes-generator",
          "dsa-tutor", "python-lab-helper", "c-cpp-lab-helper", "operating-systems-tutor",
          "computer-networks-tutor", "financial-management-tutor", "college-project-mentor",
          "placement-preparation")
STUDY = ("syllabus-tutor", "exam-preparation", "viva-practice", "smart-study-coordinator")
REFERENCES = {
    "php-mysql-debugger": ("examples.md",),
    "smart-study-coordinator": ("review.md", "profiles.md", "makaut-bca.json"),
    "study-notes-generator": ("formats.md",),
}
HELPERS = {
    "progress.py": STUDY,
    "judge.py": ("java-lab-helper", "php-mysql-debugger", "sql-lab-helper", "dsa-tutor",
                 "python-lab-helper", "c-cpp-lab-helper"),
    "notes.py": ("study-notes-generator", "smart-study-coordinator"),
}
# Project and personal directories respectively. See README for upstream sources.
AGENTS = {
    "claude": (".claude/skills", ".claude/skills"),
    "codex": (".agents/skills", ".agents/skills"),
    "cursor": (".cursor/skills", ".cursor/skills"),
    "copilot": (".github/skills", ".copilot/skills"),
    "gemini": (".gemini/skills", ".gemini/skills"),
    "antigravity": (".agents/skills", ".gemini/config/skills"),
}


def check_path(path):
    """Reject symlinks, including dangling links, and Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing linked path {path}")
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        raise ValueError(f"Not a regular file or directory: {path}")


def payload(name):
    if name not in SKILLS:
        raise ValueError(f"Unknown skill {name}")
    files = {"SKILL.md": ROOT / ".agents" / "skills" / name / "SKILL.md"}
    for reference in REFERENCES.get(name, ()):
        key = f"references/{reference}"
        files[key] = ROOT / ".agents" / "skills" / name / key
    for helper, skills in HELPERS.items():
        if name in skills:
            files[f"scripts/{helper}"] = ROOT / "scripts" / helper
    for relative, source in files.items():
        for part in source.relative_to(ROOT).parents:
            check_path(ROOT / part)
        check_path(source)
        data = source.read_bytes()
        if relative == "references/makaut-bca.json":
            blank = {"university": "MAKAUT", "program": "BCA", "edition": None,
                     "status": "incomplete", "subjects": []}
            # Reject duplicate keys, alternate encodings and hidden profile fields.
            if data != (json.dumps(blank, indent=2) + "\n").encode("utf-8"):
                raise ValueError("Only the blank MAKAUT profile can be distributed.")
        yield relative, data


def replace_confirmed(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        temp = Path(out.name)
        try:
            out.write(data)
            out.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def install(base, directory, selected, dry_run):
    if not base.is_dir():
        raise ValueError(f"Choose an existing project or home folder: {base}")
    base = base.resolve()
    skipped = False
    for name in dict.fromkeys(selected):
        for relative, data in payload(name):
            path = base / directory / name / relative
            for part in reversed(path.relative_to(base).parents):
                check_path(base / part)
                if (base / part).exists() and not (base / part).is_dir():
                    raise ValueError(f"Expected a directory: {base / part}")
            check_path(path)
            if path.exists():
                if path.read_bytes() == data:
                    print("Unchanged", path)
                    continue
                if dry_run:
                    print("Would ask before replacing", path)
                    continue
                try:
                    reply = input(f"Replace existing file {path}? Type yes to replace [no]: ")
                except EOFError:
                    reply = ""
                if reply.strip().lower() != "yes":
                    print("Skipped", path)
                    skipped = True
                    continue
                replace_confirmed(path, data)
            elif dry_run:
                print("Would create", path)
                continue
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as out:
                    out.write(data)
            print("Installed", path)
    return 1 if skipped else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=AGENTS)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--project", type=Path, help="Existing project folder")
    scope.add_argument("--user", action="store_true", help="Install for your local user")
    parser.add_argument("--skills", nargs="+", choices=(*SKILLS, "all"))
    parser.add_argument("--dry-run", action="store_true", help="Preview changes only")
    args = parser.parse_args()
    agent = args.agent or input("Agent (" + ", ".join(AGENTS) + "): ").strip().lower()
    if agent not in AGENTS:
        parser.error("Choose one of the listed agent names.")
    if not args.user and args.project is None:
        value = input("Enter an existing project folder, or type user for all projects: ").strip()
        if not value:
            parser.error("A folder or user scope is required.")
        args.user = value.lower() == "user"
        args.project = Path(value.strip('"'))
    selected = args.skills
    if not selected:
        for i, name in enumerate(SKILLS, 1):
            print(f"{i}. {name}")
        value = input("Skill numbers separated by spaces, or all: ").strip().lower()
        numbers = {str(i): name for i, name in enumerate(SKILLS, 1)}
        if value != "all" and (not value or not set(value.split()) <= numbers.keys()):
            parser.error(f"Select skill numbers 1 to {len(SKILLS)} or all.")
        selected = ["all"] if value == "all" else [numbers[n] for n in value.split()]
    if "all" in selected and len(selected) != 1:
        parser.error("Use all on its own.")
    base = Path.home() if args.user else args.project.expanduser()
    return install(base, AGENTS[agent][int(args.user)],
                   SKILLS if selected == ["all"] else selected, args.dry_run)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError, OSError, ValueError) as exc:
        sys.exit(f"Installation stopped. {exc}")
