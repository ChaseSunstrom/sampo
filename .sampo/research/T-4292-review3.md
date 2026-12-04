**Verdict — changes needed.** One open path still waives undone work, the invented-tool-name case. The three earlier findings are otherwise closed. I read the code only and ran nothing, because I have no Bash.

## lens: adversary

- HIGH — smith.py:788-825, 836-866, 958-972 — A model can invent a tool name and get a criterion waived with no work done. Walk: at plan time it writes the criterion `zzcheck --all`. `core.unrunnable` and the plan gate (smith.py:8061) never check that the first word exists on PATH, so the plan stands. Its own run prints `bash: line 1: zzcheck: command not found`, which matches `_ERROR_LINE`. `_missing_target` returns '' because the name is not a path. `_self_checks` builds `zzcheck --version` for the bare name, which fails in the temp dir with the same message. `_sig` strips the `bash: line N:` prefix, so the signatures are equal. `_selfcheck_why` then returns a hit and `Run.unprovable` calls `waive_ac` at smith.py:3263. A real missing tool and an invented one print the same line, so a signature comparison cannot tell them apart. Fix: waive "command not found" only for a tool the harness knows from a known-tools list, from `shutil.which` at plan time, or from an earlier green run of it. Otherwise refuse "unknown command: check the name". The WAIVERS=2 cap still applies, and the waived criterion is listed as "not provable here" (cli.py:1059-1073). So the waiver is disclosed, but the model still skips the work. — confidence medium-high, because I did not run it.

## Your three open findings plus criterion 3

1. **Missing target and module names: partly closed.** Pathish files are refused at smith.py:958-972. Module names are refused by the "no module named" branch at smith.py:857-859. Bare directory and glob targets (`pytest tests`) now get only `pytest --version`, which passes, so the waiver is refused at 854-855. The invented-tool case above is the remainder, so the finding stays open.
2. **Forgeable probe: closed.** The model sends only `{"criterion": N}`. The harness builds the self-checks (smith.py:788-825) and compares signatures, so the model controls no probe text.
3. **Typed or marker waive: closed.** `waive_ac(` is called only from `Run.unprovable` (smith.py:3263) and from tests. Grep finds no `FM_CODE_WAIVE`, `_WAIVE_TYPED` or CLI `"waive"` action left in `plugin/lib/sampo`. `waive_ac` goes through `_waive_needs_red_run` in core.py.
4. **Criterion 3: met.** `check_plan` calls `_cant_fail(body)` at smith.py:1001 for every task type, and smith.py:8475 does the same on re-plan.

## Your candidate attacks

- **(a) Wrapper script on PATH.** A repo-relative script is skipped because its name contains "/". `python3 check.py` gets only `python3 --version`, which passes, so the waiver is refused. Breaking `--version` through PATH or workspace config does not walk, because the self-check runs in an empty `mkdtemp` directory under `self.env()`. I did not verify `tool_dirs` or `confine` in full.
- **(b) Other callers of `waive_ac`.** None found. The `waive` journal replay at smith.py:9602 needs `probe` to be a string. I did not read that branch in full.
- **(c) Sanitizer program.** The one-line program is fixed text, compiled from stdin as `{prog} {flags} -x c - -o t && ./t` in the temp dir. From the criterion it takes only tokens matching `_SAN_FLAG`, which carry no `-o`, `-I`, `-L`, `@file`, `-wrapper`, `-fplugin` or `-specs`. `-fsanitize-ignorelist=/path` can read a file but cannot write one. No write outside the temp dir walks. I did not re-read the `confine` code in `run_bounded`.

## Acceptance criteria
- Criteria 1-3, judged by reading: 3 met, as above. Criteria 1 and 2 are met except for the invented-tool path.
- The verify commands and tests: not verifiable from the code, since I cannot run them.

## Implicit decisions
- A waiver is judged by `_sig` signature equality.
- Limits are WAIVERS=2, WAIVE_TRIES=6, PROBE_TIMEOUT=60 and SELF_CHECKS=4.
- Shells, builtins and project scripts get no self-check, so those criteria stay blocked.
- "No module named" is never waived.

## Not checked
- Test contents.
- The `confine` sandbox internals.
- The `_never_fails` forms from round 2. `sh -c true`, `(exit 0)` and `set -o pipefail; pytest | tail` may be fixed, but I did not re-verify them.

**Noticed:** `--restart` still resets `waive_tries` (smith.py:1851), LOW.
