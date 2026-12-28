# Contributing to BCA Agent Skills

Use a feature branch. Keep changes focused and include the behavior you tested, your operating system, runtime versions, failures and skips in your pull request. Never submit student data, credentials or personal machine paths.

## Editing a skill

1. Edit `.agents/skills/<name>/SKILL.md`. Follow the [Agent Skills specification](https://agentskills.io/specification). The dependency-free validator supports a deliberately narrow YAML format. Use a lowercase hyphenated name matching the folder (1–64 characters), then a folded description of 50–1024 characters. The 50-character minimum is a project convention. Keep the instruction body focused.
2. Describe the intent in English and Bengali. Give a realistic input and result, steps, common mistakes and routing boundaries. Support বাংলা and English. Ask for missing material. Label predictions and unexecuted examples. Preserve the tutor pause, written-test answer gate and one-question viva format.
3. Use prepared statements and environment-based configuration for PHP database examples. Review runnable code before testing. Use only disposable sample data. Never connect tests to an existing database.
4. Update [routing cases](scripts/routing.py) and [regressions](tests/test_skills.py). Include positive prompts in both languages and a nearby negative prompt. For a new skill or resource, update the explicit [installer inventory](scripts/install.py), package tests, [pack guide](docs/AGENSI.md) and [README](README.md).
5. Keep the tracker optional. Edit the single source [progress.py](scripts/progress.py). Installation and packaging copy it into each study skill. Test with a temporary home directory. Preserve existing student records and require consent before persistence.

## Evidence and privacy

Use synthetic text fixtures. Test wrong filenames, page boundaries, missing sources and generated examples separately. No real student files belong in tests or templates. Keep private profiles outside the checkout. Test SQLite migrations against the previous schema, including rollback and unknown versions. Keep shared scripts standalone so a selected skill can use its own installed copy.

## Local checks

From the repository root, use Python 3.9+ with standard SQLite support. Windows users can substitute `py -3` for `python3`.

```sh
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
python3 scripts/package.py
```

The validator checks all registered names, frontmatter, examples, language and consent guidance, relative links, selected PHP mistakes and possible secrets. Its routing checks compare phrases in prompts with actual skill descriptions. These are offline checks. Record host version, scope, prompt and observed result separately before upgrading a compatibility claim.

The tests run reviewed Python examples, C11 and C++17 examples with available compilers, Java examples with a JDK, PHP examples with the PHP CLI and SQL examples with in-memory SQLite. Missing runtimes are reported as skips. The optional macOS XAMPP integration requires PHP 8.1+ with mysqli/mysqlnd and MariaDB with local socket permission. It creates its own temporary data folder, disables TCP networking and stops the server on exit. No existing XAMPP server is needed. Tests execute code taken directly from Markdown, so inspect changes before running them.

GitHub Actions runs the standard checks on Linux, Windows and macOS with Python 3.12, JDK 21 and PHP 8.3. The XAMPP integration is a local check. CI has read-only repository permissions and no publish step.

## Judge testing

See the [judge contract](docs/JUDGE.md). Never use the reviewed-example tests to run an untrusted submission. Run the suite in an isolated environment for untrusted repository changes. Cover previews, wrong answers, limits, denied sandbox capabilities and cleanup. Report simulated Docker checks separately from real isolated executions. CI does not enable a Docker judge.

## Preparing a local pack

The [Agensi packaging guide](https://www.agensi.io/docs/packaging) describes multi-skill packs. The builder validates the repository and writes `dist/bca-agent-skills-v1.4.0-agensi.zip` from an explicit list of registered skill folders with allowlisted helpers and references, a pack README and the original MIT license. It compares each archived file to the intended bytes, checks ZIP integrity and prints SHA-256. An identical existing ZIP is checked again. Move a stale archive aside before rebuilding. Never zip the working tree or include exports. Local validation cannot establish marketplace acceptance.

Before opening a pull request, inspect `git status --short` for unexpected files and run `git diff --check`. Keep release approval separate from preparing a candidate.
