#!/usr/bin/env python3
"""Optional local study history. Run enable --consent first, then record or show."""
import argparse
from contextlib import closing
from datetime import date
import json
import math
import os
from pathlib import Path
import sqlite3
import stat
import sys
import tempfile

FOLDER = Path.home() / ".bca-agent-skills"
DB = FOLDER / "bca-progress.sqlite3"


def check_storage():
    for path in (FOLDER, DB):
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Linked progress storage is unsupported.")
        if path == DB and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            raise ValueError("Expected a private progress file.")


def enable():
    FOLDER.mkdir(mode=0o700, exist_ok=True)
    # Exclusive creation protects existing records, including damaged files.
    os.close(os.open(DB, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    try:
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("""CREATE TABLE study (
                topic TEXT NOT NULL, completed INTEGER NOT NULL, weak INTEGER NOT NULL,
                score REAL, total REAL, revision TEXT, recorded TEXT NOT NULL
            )""")
    except Exception:
        DB.unlink(missing_ok=True)
        raise
    print("Local tracking enabled in", DB)


def record(db, args):
    topic = args.topic.strip()
    if not topic or len(topic) > 150 or not topic.isprintable():
        raise ValueError("Use a short, single-line topic (1 to 150 characters).")
    if not (args.completed or args.weak or args.score or args.revision):
        raise ValueError("Specify --completed, --weak, --score or --revision.")
    score, total = args.score or (None, None)
    if args.score and not (math.isfinite(total) and total > 0 and 0 <= score <= total):
        raise ValueError("Use a finite score between zero and a positive maximum.")
    if args.revision and date.fromisoformat(args.revision).isoformat() != args.revision:
        raise ValueError("Use YYYY-MM-DD for the next revision.")
    db.execute("INSERT INTO study VALUES (?, ?, ?, ?, ?, ?, ?)",
               (topic, args.completed, args.weak, score, total, args.revision, date.today().isoformat()))
    print("Recorded one study entry.")


def report(db, export):
    db.row_factory = sqlite3.Row
    entries = []
    for row in db.execute("SELECT * FROM study ORDER BY rowid"):
        item = dict(row)
        for key in ("completed", "weak"):
            item[key] = bool(item[key])
        entries.append(item)
    data = json.dumps(entries, indent=2, ensure_ascii=False)
    if export:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=FOLDER,
                                         prefix="bca-progress-", suffix=".json", delete=False) as out:
            out.write(data + "\n")
        print("Private JSON export saved in", out.name)
    else:
        print(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("enable", help="Allow local storage").add_argument(
        "--consent", action="store_true", required=True, help="I agree to local study tracking")
    commands.add_parser("status", help="Check whether a local file exists")
    add = commands.add_parser("record", help="Append a dated observation")
    add.add_argument("topic")
    add.add_argument("--completed", action="store_true")
    add.add_argument("--weak", action="store_true")
    add.add_argument("--score", nargs=2, metavar=("EARNED", "TOTAL"), type=float)
    add.add_argument("--revision", metavar="YYYY-MM-DD")
    commands.add_parser("show", help="Print all entries as JSON")
    commands.add_parser("export", help="Write a new private JSON copy")
    for command, help_text in (("reset", "Clear history and stay enabled"),
                               ("delete", "Remove the database and disable tracking")):
        commands.add_parser(command, help=help_text).add_argument(
            "--confirm", action="store_true", required=True, help="Confirm loss of history")
    args = parser.parse_args()
    check_storage()
    if args.command == "enable":
        enable()
    elif args.command == "status":
        print("Progress file present." if DB.exists() else "Tracking disabled.")
    elif not DB.exists():
        raise ValueError("Tracking disabled. Only enable with explicit consent.")
    else:
        with closing(sqlite3.connect(DB.as_uri() + "?mode=rw", uri=True)) as db, db:
            db.execute("SELECT topic, completed, weak, score, total, revision, recorded FROM study LIMIT 0")
            if args.command == "record":
                record(db, args)
            elif args.command in ("show", "export"):
                report(db, args.command == "export")
            elif args.command == "reset":
                db.execute("DELETE FROM study")
        if args.command == "delete":
            DB.unlink()
        if args.command in ("reset", "delete"):
            print("Study history cleared. Existing exports are separate copies.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sqlite3.Error) as exc:
        sys.exit(f"Progress operation failed. {exc}")
