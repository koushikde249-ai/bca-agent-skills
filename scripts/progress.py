#!/usr/bin/env python3
"""Optional private study history. Start with enable --consent on your own machine."""
import argparse
from contextlib import closing
from datetime import date, timedelta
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
INTERVALS = (1, 3, 7, 14, 30)
STUDY = ("topic", "completed", "weak", "score", "total", "revision", "recorded")
MISTAKES = ("topic", "mistake", "correction", "exercise", "recorded")


def check_storage():
    for path in (FOLDER, DB, *(Path(str(DB) + suffix) for suffix in ("-journal", "-wal", "-shm"))):
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Linked progress storage is unsupported.")
        if path == FOLDER:
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError("Expected a private progress folder.")
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Expected a private progress file.")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise ValueError("Check ownership and restrict the progress folder and files to your user.")


def schema(db, migrate=False):
    """Accept the original v1.2 layout. Upgrade only inside the caller's transaction."""
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0, 1):
        raise ValueError("Unknown progress version. Use a compatible tracker.")
    expected = {"study": STUDY}
    if version:
        expected["mistakes"] = MISTAKES
    objects = dict(db.execute("SELECT name, type FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"))
    if objects != dict.fromkeys(expected, "table"):
        raise ValueError("Unexpected progress database. Back it up and check the schema.")
    for table, columns in expected.items():
        if tuple(row[1] for row in db.execute(f"PRAGMA table_info({table})")) != columns:
            raise ValueError("Unsupported progress table layout.")
    if migrate and not version:
        db.execute("""CREATE TABLE mistakes (
            topic TEXT NOT NULL, mistake TEXT NOT NULL, correction TEXT NOT NULL,
            exercise TEXT NOT NULL, recorded TEXT NOT NULL
        )""")
        db.execute("PRAGMA user_version = 1")
    return bool(version or migrate)


def enable():
    FOLDER.mkdir(mode=0o700, exist_ok=True)
    os.close(os.open(DB, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    try:
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE study (
                topic TEXT NOT NULL, completed INTEGER NOT NULL, weak INTEGER NOT NULL,
                score REAL, total REAL, revision TEXT, recorded TEXT NOT NULL
            )""")
            schema(db, migrate=True)
    except Exception:
        DB.unlink(missing_ok=True)
        raise
    print("Local tracking enabled in", DB)


def clean(value, limit=150):
    value = value.strip()
    if not value or len(value) > limit or not value.isprintable():
        raise ValueError(f"Use a single line of 1 to {limit} printable characters.")
    return value


def iso(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD.")
    return day


def record(db, args):
    topic = clean(args.topic)
    today = date.today().isoformat()
    if args.command == "mistake":
        db.execute("INSERT INTO mistakes VALUES (?, ?, ?, ?, ?)",
                   (topic, clean(args.mistake, 300), clean(args.correction, 500),
                    clean(args.exercise, 500), today))
        print("Recorded one mistake and practice exercise.")
        return
    if not (args.completed or args.weak or args.score or args.revision):
        raise ValueError("Specify --completed, --weak, --score or --revision.")
    score, total = args.score or (None, None)
    if args.score and not (math.isfinite(total) and total > 0 and 0 <= score <= total):
        raise ValueError("Use a finite score between zero and a positive maximum.")
    if args.revision:
        iso(args.revision)
    db.execute("INSERT INTO study VALUES (?, ?, ?, ?, ?, ?, ?)",
               (topic, args.completed, args.weak, score, total, args.revision, today))
    print("Recorded one study entry.")


def history(db, has_notebook):
    db.row_factory = sqlite3.Row
    entries = [dict(r) for r in db.execute("SELECT * FROM study ORDER BY rowid")]
    for item in entries:
        for key in ("completed", "weak"):
            item[key] = bool(item[key])
    mistakes = [dict(r) for r in db.execute("SELECT * FROM mistakes ORDER BY rowid")] if has_notebook else []
    return entries, mistakes


def notebook(mistakes):
    groups = {}
    for row in mistakes:
        key = (row["topic"].casefold(), row["mistake"].casefold())
        groups[key] = dict(row, count=1 + groups.get(key, {}).get("count", 0))
    return sorted(groups.values(), key=lambda r: -r["count"])


def schedule(entries, mistakes):
    """Replay by calendar day. A mistake takes precedence over same-day success."""
    topics = {}
    events = sorted(entries + mistakes, key=lambda row: row["recorded"])
    for event in events:
        day = iso(event["recorded"])
        item = topics.setdefault(event["topic"].casefold(), {
            "topic": event["topic"], "mastery": None, "weak": False, "attempts": 0,
            "mistakes": 0, "interval": 1, "due": None, "last_review": None,
        })
        score = event.get("score")
        error = "mistake" in event
        if score is not None:
            fraction = score / event["total"]
            previous = item["mastery"]
            item["mastery"] = fraction if previous is None else (fraction + previous) / 2
            item["attempts"] += 1
        if error:
            item["mistakes"] += 1
            item["practice"] = event["exercise"]
        update_due = False
        if error or event.get("weak") or (score is not None and fraction < 0.6):
            item.update(weak=True, interval=1, last_review=day)
            update_due = True
        elif (score is not None or event.get("completed")) and item["last_review"] != day:
            update_due = item["due"] is None or day >= item["due"]
            if item["last_review"] and update_due and (score is None or fraction >= 0.8):
                step = INTERVALS.index(item["interval"])
                item["interval"] = INTERVALS[min(step + 1, len(INTERVALS) - 1)]
            if score is not None and fraction >= 0.8:
                item["weak"] = False
                item.pop("practice", None)
            item["last_review"] = day
        if event.get("revision"):
            item["due"] = iso(event["revision"])
        elif update_due:
            item["due"] = day + timedelta(days=item["interval"])
    for item in topics.values():
        item.pop("last_review")
        item["due"] = item["due"].isoformat()
        if item["mastery"] is not None:
            item["mastery"] = round(100 * item["mastery"], 1)
    return sorted(topics.values(), key=lambda r: (r["due"], r["topic"]))


def plan(items, today, days, limit):
    """Allocate one review per topic. Future attempts determine subsequent dates."""
    remaining = list(items)
    sessions = []
    for i in range(days):
        day = (today + timedelta(days=i)).isoformat()
        ready = sorted((r for r in remaining if r["due"] <= day),
                       key=lambda r: (not r["weak"], -r["mistakes"], r["due"],
                                      50 if r["mastery"] is None else r["mastery"]))
        for item in ready[:limit]:
            remaining.remove(item)
            action = item.get("practice") or ("Explain the gap and retry" if item["weak"]
                                              else "Recall from memory and score a fresh problem")
            sessions.append(dict(item, review_on=day, action=action))
    return {"sessions": sessions, "deferred": [r["topic"] for r in remaining if r["due"] <= day]}


def report(data, export=False):
    text = json.dumps(data, indent=2, ensure_ascii=False)
    if export:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=FOLDER,
                                         prefix="bca-progress-", suffix=".json", delete=False) as out:
            out.write(text + "\n")
        print("Private JSON export saved in", out.name)
    else:
        print(text)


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
    mistake = commands.add_parser("mistake", help="Save one approved conceptual mistake")
    for field in MISTAKES[:-1]:
        mistake.add_argument(field, nargs="?")
    mistake.add_argument("--consent", action="store_true", required=True)
    commands.add_parser("notebook", help="Group mistakes and show latest corrections")
    commands.add_parser("show", help="Print original study entries as JSON")
    commands.add_parser("due", help="List reviews due through today")
    commands.add_parser("summary", help="Show estimates and next reviews")
    planner = commands.add_parser("plan", help="Allocate reviews from today")
    planner.add_argument("--days", type=int, default=7)
    planner.add_argument("--limit", type=int, default=3, help="Reviews per day")
    commands.add_parser("export", help="Export study entries").add_argument(
        "--all", action="store_true", help="Include mistake history in a combined JSON object")
    for command, help_text in (("reset", "Clear history and stay enabled"),
                               ("delete", "Remove the database and disable tracking")):
        commands.add_parser(command, help=help_text).add_argument(
            "--confirm", action="store_true", required=True, help="Confirm loss of history")
    for command in commands.choices.values():
        command.allow_abbrev = False
    args = parser.parse_args()
    check_storage()
    cmd = args.command
    if cmd == "enable":
        return enable()
    if cmd == "status":
        return print("Progress file present." if DB.exists() else "Tracking disabled.")
    if not DB.exists():
        raise ValueError("Tracking disabled. Only enable with explicit consent.")
    if cmd == "mistake":
        values = [getattr(args, name) for name in MISTAKES[:-1]]
        if all(value is None for value in values):
            for name in MISTAKES[:-1]:
                setattr(args, name, input(name.capitalize() + " > "))
        elif None in values:
            parser.error("Supply topic, mistake, correction and exercise together or enter them at the prompts.")
    write = cmd in ("record", "mistake", "reset")
    mode = "rw" if write else "ro"
    with closing(sqlite3.connect(DB.as_uri() + "?mode=" + mode, uri=True)) as db, db:
        db.execute("PRAGMA trusted_schema = OFF")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        has_notebook = schema(db, write)
        if cmd in ("record", "mistake"):
            record(db, args)
        elif cmd == "reset":
            db.execute("DELETE FROM study")
            db.execute("DELETE FROM mistakes")
        elif cmd != "delete":
            entries, mistakes = history(db, has_notebook)
            if cmd == "export":
                report({"study": entries, "mistakes": mistakes} if args.all else entries, True)
            elif cmd == "show":
                report(entries)
            elif cmd == "notebook":
                report(notebook(mistakes))
            else:
                items = schedule(entries, mistakes)
                today = date.today()
                if cmd == "plan":
                    if not 1 <= args.days <= 90 or not 1 <= args.limit <= 100:
                        raise ValueError("Choose 1–90 days and 1–100 topics per day.")
                    report(plan(items, today, args.days, args.limit))
                elif cmd == "due":
                    report([row for row in items if row["due"] <= today.isoformat()])
                else:
                    report(items)
    if cmd == "delete":
        DB.unlink()
    if cmd in ("reset", "delete"):
        print("Study history cleared. Existing exports are separate copies.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, OSError, ValueError, OverflowError, sqlite3.Error) as exc:
        sys.exit(f"Progress operation failed. {exc}")
