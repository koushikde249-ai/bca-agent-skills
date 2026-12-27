# Contributing to bca-agent-skills

Thanks for helping make BCA lab prep clearer, safer, and more honest!

## Repository Layout

Each skill lives in its own folder under `.agents/skills/`:

```text
.agents/skills/<skill-name>/
└── SKILL.md
```

Use lowercase, hyphenated names (for example, `sql-join-helper`).

## Skill Requirements

Every `SKILL.md` must include:

1. **YAML frontmatter** with `name` and `description`:
   - `name`: Matches the folder name (lowercase, hyphenated).
   - `description`: Clear third-person summary of what the skill does and when an agent should trigger it.
2. **Clear numbered steps** that an agent can follow reliably.
3. **One example input and output** demonstrating the skill in action.
4. **Repository rules**:
   - Support simple Bengali (বাংলা) or simple English, matching the student's preference.
   - Never invent syllabus topics, exam marks, or past exam questions.
   - Never claim code compiles or works unless it was actually run (if you could not run an example, explicitly state that in the skill and include local verification steps).
   - Any PHP/MySQL code must use prepared statements (`mysqli` or `PDO`)—never string-concatenated SQL—and read credentials from environment variables (`getenv()`), never hardcoded passwords.
   - Check common local runtime paths (for example, `/Library/Java/JavaVirtualMachines` for Java and `/Applications/XAMPP/xamppfiles/bin/php` on macOS XAMPP) before stating a tool is unavailable.

## How to Submit a Change

1. Fork this repository and create a branch for your skill or edit.
2. Add or update `.agents/skills/<skill-name>/SKILL.md` (and update the skills table in [README.md](README.md) if adding a new skill).
3. Run the automated validator (Python standard library only, no installs required):
   ```bash
   python3 scripts/validate_skills.py
   ```
4. Check that:
   - Frontmatter YAML is valid and `name` matches the directory name.
   - No real secrets, passwords, `.class` files, or `.env` files are committed.
   - Any test output shown in an example is genuinely observed output (include the runtime version if helpful).
5. Open a Pull Request describing what you added and how you tested it.
