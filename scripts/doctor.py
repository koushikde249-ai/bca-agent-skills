#!/usr/bin/env python3
"""Read-only prerequisite and installation checks. No software is launched or installed."""
import argparse
from pathlib import Path
import shutil
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
if __package__:
    from . import install
else:
    import install

PROGRAMS = {
    "cc": "For C examples use a C compiler such as GCC or Clang.",
    "c++": "For C++ examples use a C++17 compiler.",
    "java": "Add the JDK bin folder to PATH.",
    "javac": "Choose a full JDK for compilation.",
    "php": "Add PHP CLI or your XAMPP bin folder to PATH.",
    "mysql": "For MySQL labs, locate the client or use MariaDB.",
    "mariadb": "Optional alternative to mysql. Check the server separately.",
    "sqlite3": "Optional SQLite shell. Python labs use the sqlite3 module.",
}


def inspect(base, directory):
    path = base / directory
    try:
        for part in reversed(path.relative_to(base).parents):
            install.check_path(base / part)
        install.check_path(path)
        if not path.exists():
            return "absent. Run install.py for this scope if needed."
        if not path.is_dir():
            return "expected a directory. Check for a file blocking installation."
        count = 0
        for name in install.SKILLS:
            folder = path / name
            install.check_path(folder)
            install.check_path(folder / "SKILL.md")
            count += (folder / "SKILL.md").is_file()
        return f"{count}/{len(install.SKILLS)} skill entrypoints present"
    except (OSError, ValueError):
        return "inaccessible or linked. Choose a real folder with user access."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    args = parser.parse_args()
    print("Python", sys.version.split()[0], "OK" if sys.version_info >= (3, 9) else "Use Python 3.9+.")
    try:
        import sqlite3
        print("Python SQLite", sqlite3.sqlite_version)
    except ImportError:
        print("Use a Python build with sqlite3 for optional progress and SQL tests.")
    for name, hint in PROGRAMS.items():
        found = shutil.which(name)
        if not found and name in ("php", "mariadb", "mysql"):
            if (Path("/Applications/XAMPP/xamppfiles/bin") / name).is_file():
                found = "XAMPP client outside PATH"
        print(name, found or "missing on PATH. " + hint)
    print("Paths only. Check versions and server availability separately.")
    for agent, directories in install.AGENTS.items():
        for scope, base, directory in zip(("project", "user"), (args.project, Path.home()), directories):
            print(agent, scope, directory, inspect(base, directory))


if __name__ == "__main__":
    main()
