#!/usr/bin/env python3
"""Check page evidence against local text and render notes or check a course profile."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import sys
import unicodedata


def require(ok, message):
    if not ok:
        raise ValueError(message)


def field(obj, key):
    require(isinstance(obj, dict) and isinstance(obj.get(key), str)
            and obj[key].strip() and obj[key].isprintable(), f"Expected a single line for {key}")
    return obj[key]


def read_sources(paths):
    sources = {}
    for path in paths:
        require(path.suffix.lower() in (".txt", ".md") and path.is_file(),
                "Supply UTF-8 .txt or .md files with form feeds between pages.")
        require(path.name not in sources and path.name.isprintable(), "Use unique printable filenames.")
        sources[path.name] = path.read_text(encoding="utf-8-sig").split("\f")
    return sources


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def supports(text, excerpt):
    # Avoid assigning Term II to Term I or course 1010 to course 101.
    return re.search(r"(?<!\w)" + re.escape(normalize(text)) + r"(?!\w)", normalize(excerpt))


def evidence(ref, sources):
    name = field(ref, "file")
    require(name in sources, "Missing named source. Supply the exact file.")
    pages = sources[name]
    page = ref.get("page")
    if len(pages) == 1:
        require(page is None, "Unpaginated text cannot substantiate a page number.")
        index, label = 0, "unpaginated"
    else:
        require(type(page) is int and 1 <= page <= len(pages), "Supply an existing 1-based page.")
        index, label = page - 1, f"p. {page}"
    quote = field(ref, "quote")
    require(supports(quote, pages[index]), "Quote missing on the cited page.")
    return quote, f"{name}, {label}"


def profile(data, sources):
    for key in ("university", "program"):
        field(data, key)
    require(data.get("status") == "incomplete", "Local profiles must disclose incomplete coverage.")
    subjects = data.get("subjects")
    require(isinstance(subjects, list), "Supply subjects as a list.")
    seen = set()
    for row in subjects:
        semester = field(row, "semester")
        subject = field(row, "subject")
        edition = field(data, "edition")
        require((semester, subject) not in seen, "Duplicate subject in this semester.")
        seen.add((semester, subject))
        require(row.get("official_source_checked") is True, "Check the official curriculum first.")
        for key, text in (("course_source", subject), ("term_source", semester),
                          ("edition_source", edition)):
            quote, _ = evidence(row.get(key), sources)
            require(supports(text, quote), f"{key} must visibly support its value.")
        if "exam_date" in row:
            day = field(row, "exam_date")
            require(date.fromisoformat(day).isoformat() == day, "Use YYYY-MM-DD.")
            if row.get("exam_kind") == "official":
                quote, _ = evidence(row.get("exam_source"), sources)
                require(supports(day, quote) and supports(subject, quote),
                        "Check subject and date against the timetable.")
            else:
                require(row.get("exam_kind") == "personal", "Label personal planning dates.")
    return f"Incomplete profile. Checked evidence for {len(subjects)} subject(s). Verify authority manually."


def literal(text):
    # Keep quotes and filenames inert even in Markdown with inline HTML enabled.
    return "".join(c if c.isalnum() or c in ".,-" or c.isspace() or ord(c) > 127 else f"&#{ord(c)};" for c in text)


PRINT_STYLE = """<style>
body {max-width: 44rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.65;
      font-family: system-ui, sans-serif; color: #142638; overflow-wrap: anywhere}
h1, h2 {color: #155565; line-height: 1.3; break-after: avoid}
blockquote {margin: 1em 0; padding-left: 1em; border-left: 3px solid #087e91; break-inside: avoid}
cite {display: block; font-size: .9em}
p {white-space: pre-wrap}
@page {margin: 18mm}
@media print {body {margin: 0; padding: 0; font-size: 11pt}}
</style>"""


def render(data, sources, html=False):
    title = field(data, "title")
    facts = data.get("facts")
    generated = data.get("generated")
    require(isinstance(facts, list) and facts, "Missing syllabus or page evidence.")
    require(isinstance(generated, list) and all(isinstance(x, str) and x.strip() for x in generated),
            "Use a list of generated explanations or examples.")
    lang = data.get("language", "en")
    require(lang in ("en", "bn"), "Choose en or bn.")
    labels = ("উৎসের উদ্ধৃতি", "তৈরি করা ব্যাখ্যা ও উদাহরণ") if lang == "bn" else (
        "Source excerpts", "Generated explanations and examples")
    quotes = [evidence(ref, sources) for ref in facts]
    if html:
        lines = [f'<!doctype html><html lang="{lang}"><meta charset="utf-8">',
                 '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">',
                 PRINT_STYLE,
                 f"<title>{escape(title)}</title><body><h1>{escape(title)}</h1><h2>{labels[0]}</h2>"]
        lines.extend(f"<blockquote>{escape(q)} <cite>({escape(loc)})</cite></blockquote>" for q, loc in quotes)
        lines.append(f"<h2>{labels[1]}</h2>")
        lines.extend("<p>" + escape(x) + "</p>" for x in generated)
        return "\n".join(lines + ["</body></html>"])
    lines = ["# " + literal(title), "## " + labels[0]]
    for quote, loc in quotes:
        lines.append(f"> {literal(quote)} ({literal(loc)})")
    # Markdown layout in generated sections is authored by the student/agent.
    return "\n\n".join(lines + ["## " + labels[1]] + generated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("profile", "md", "html"))
    parser.add_argument("draft", type=Path)
    parser.add_argument("sources", type=Path, nargs="*")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(args.draft.read_text(encoding="utf-8-sig"))
    sources = read_sources(args.sources)
    result = profile(data, sources) if args.mode == "profile" else render(data, sources, args.mode == "html")
    if args.output:
        with args.output.open("x", encoding="utf-8") as out:
            out.write(result + "\n")
    else:
        print(result)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"Cannot verify draft. {exc}")
