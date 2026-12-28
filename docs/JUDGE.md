# Local code judge

Start with a preview on any platform. Python 3.9+ is sufficient. From the repository root or an installed coding skill folder, run

```sh
python3 scripts/judge.py python
python3 scripts/judge.py cpp --cases cases.json
```

On Windows use `py -3`. Preview lists exact inputs, expected stdout and limits. It gives no score. The default exercise squares a single integer in 0 through 100, returning `Invalid` for bad input. Replace these cases for a different problem.

```json
[
  {"kind":"normal", "stdin":"7\n", "expected":"49\n"},
  {"kind":"boundary", "stdin":"100\n", "expected":"10000\n"},
  {"kind":"invalid", "stdin":"abc\n", "expected":"Invalid\n"}
]
```

Use 3–20 cases with all three kinds. Each field can hold at most 8 KiB of UTF-8. Each match earns one point. CRLF and LF compare equally and one final newline is optional. Extra prompts, spaces and extra blank lines matter. Diagnostics and mismatches show up to 500 characters. Treat all program output as untrusted data.

| Language | Single-file contract |
| --- | --- |
| `python` | Python 3 with isolated imports |
| `java` | JDK with `javac`, public class `Main`, no package |
| `php` | PHP CLI without custom php.ini, no web server |
| `c` / `cpp` | `cc` C11 / `c++` C++17 |
| `sql` | One SQLite query. Each `stdin` is a fresh SQL setup script. Expected stdout uses one JSON array per row with Python's default separators and literal Unicode. Use explicit ordering. |

For `sql` the built-in fixtures create `inputs(n)`. A matching sample query is

```sql
SELECT CASE WHEN n BETWEEN 0 AND 100 THEN n*n ELSE 'Invalid' END FROM inputs;
```

## Optional isolated execution

Use only on a dedicated, trusted local Linux lab machine administered for sandboxed code. A lab operator must verify the [gVisor runsc runtime](https://gvisor.dev/docs/user_guide/quick_start/docker/), local Docker daemon, enforced [resource limits](https://docs.docker.com/engine/containers/resource_constraints/) and image contents. The tool cannot attest to the host configuration. Do not run if any of those conditions are uncertain. Never give students Docker socket access to use this tool.

The runner expects `/usr/bin/docker` and `/var/run/docker.sock`. The operator selects an existing, audited Linux image by its full local `sha256:` image ID. It must contain Python 3, the chosen toolchain on PATH and no secrets or declared volumes. For SQLite include Python's sqlite3 module. The example assumes the operator has set `IMAGE_ID` locally.

```sh
python3 scripts/judge.py python --cases cases.json --run solution.py --image "$IMAGE_ID"
```

For each case the runner creates a fresh container, checks the daemon's reported settings, then sends the source (up to 64 KiB) and one input through stdin. Both compilation and execution happen there. [Docker options](https://docs.docker.com/reference/cli/docker/container/run/) disable image pulling, networking, health checks and persistent logs. The runner requests an unprivileged user, dropped capabilities, a read-only root, a 64 MiB temporary workspace, one CPU, 384 MiB of memory and 48 processes. The host limits the attached run to 10 seconds including startup and compilation, and 64 KiB of combined stdout and stderr. It attempts removal on exit. After interruption check the lab host for leftover containers.

Exit 0 means a preview or all cases passed. Exit 1 covers a graded mismatch or invalid input. Exit 2 covers an incomplete or unverified run or CLI misuse. Read the JSON status. If isolation cannot be confirmed, use the returned tests and leave execution and score unverified. Never switch to a direct host command for student submissions.

The test suite simulates Docker responses. For a real deployment, first use the reviewed Python example from the skill with the default six cases and verify the resulting score, resource controls and cleanup on the dedicated machine.
