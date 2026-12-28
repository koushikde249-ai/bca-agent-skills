# Local review and mistake notebook

Use only on the student's own computer. No account, upload, remote history access or automatic recording.
Keep session-only review available. Let the student enable the unencrypted SQLite file in
`~/.bca-agent-skills/` with `python3 scripts/progress.py enable --consent` (Windows `py -3`).
Obtain approval for each exact entry. Never interpolate student text into shell commands.
Use short topic labels with a course prefix if needed. Avoid names, code and private details.

- Run `due` for today's backlog or `plan --days 3 --limit 2` for at most two topics a day. Filter around the supplied exam date and flag deferred topics. Empty history means ask for a self-assessment.
- For an error, name the misconception, give the rule and one counterexample, then vary one condition in a new exercise. Ask for the reasoning before the solution. Group identical topic and mistake labels via `notebook`. Repeat a correction in a new context if the count rises.
- Example arguments for the local student, who should avoid sensitive text in shell history

```sh
python3 scripts/progress.py mistake "SQL" "NULL equals zero" "NULL means unknown" "Count rows with a missing mark using IS NULL" --consent
python3 scripts/progress.py record "SQL" --score 4 5
```

`summary` replays attempts. A first review takes one day. Successful due reviews (completion or at least 80%) progress to 3, 7, 14 and 30 days. A score below 60%, weak flag or mistake resets the interval. Intermediate scores hold it. A strong score on a later day clears weakness. Mastery is a rough percentage, averaging the latest score fraction with the previous estimate. No scores means unknown. `--revision YYYY-MM-DD` sets an explicit next date.

The student controls `show`, `export` (study only), `export --all` (both histories), `reset --confirm` and `delete --confirm`. Remove exports separately. Keep files out of synced folders and chat.
