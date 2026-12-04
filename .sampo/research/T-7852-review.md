**Verdict:** changes needed. One HIGH bypass, plausible from reading the code but not executed. I had only Read, Grep and Glob, so no tests or git commands were run.

## lens: adversary
- HIGH — plugin/lib/fmguard.py:13463-13468 — `ln`/`cp`/`install` sources are never write targets, and the run.py count (9114) misses a glob or variable that spells the source. `ln -s plugin/tests/r?n.py x; echo 'print(0)' > x; python3 plugin/tests/run.py test_x`: `x` is the only target and is not opaque; `x` does not exist yet, so samefile raises OSError (9078), which is swallowed; count 1 equals runners 1; state_env_run returns []. A variable works too: `R=plugin/tests/run.py; ln -s $R x`. Fix: treat each link source as a target, flag an opaque source word as _RUNNER_REWRITE, and add a test. PLAUSIBLE. siblings: fmguard.py:13463 (`link` is not in the name list), fmguard.py:1362 (cp -l branch).

## lens: edge
- MEDIUM — plugin/lib/fmguard.py:8540-8544 — under an unknown cwd the script is never read, so its Rule-A name is lost. `state_env_run("bash ./s.sh", "")` returns [] when s.sh holds `export FOREMAN_HOME=/tmp/e; sampo status`; a known cwd asks. A payload without cwd or with a gone folder reaches it. Fix: under an unknown cwd, add an unknown-name marker to facts["a"] so the run asks. PLAUSIBLE. siblings: fmguard.py:9068-9069 (same no-cwd test, targets only).
- LOW — plugin/lib/fmguard.py:9070 — relative targets join facts["cwd"], not the folder a static `cd` set (facts["cwds"] is unused here), so `cd /dev && echo x > fd/3` is not judged. Fix: judge against the last static cd. PLAUSIBLE. siblings: none found.

**Acceptance criteria**
- Unknown cwd judged inside the tree: met by reading (9068-9069, 8540-8544). Not verifiable by running.
- /proc and /dev/fd targets judged inside: met by reading (9071-9073). Not verifiable by running.
- /dev/null stays outside: met by reading (9072). Not verifiable by running.

**Implicit decisions**
- Only the exact normpath `/dev/null` is exempt; `/dev/tty` and `/dev/stdout` now ask.
- A gone cwd is treated as unknown, not as os.getcwd().
- An unknown-cwd script is never read, even if the path exists in the hook's folder.

**Not checked**
- The Destructive sinks list from the context file was not cleared.
- Deep texts past depth 4 or 64 seen (8579-8581) are a lead, not verified.
- _plain_runner's body, _is_sampo and the rest of src.diff were not read.
- design, operator and maintainer lenses were not run.

**Noticed:**
- fmguard.py:13463: `link` is missing from the write-target names, and no test covers ln/link glob sources.
- hooks.py:6509: a non-string `cwd` in the payload reaches os.path.join at 9070, outside the try, so it may raise out of the hook. Check whether the hook catches it.
