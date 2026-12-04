**Verdict: changes needed.** The restart-loop finding is plausible but not confirmed, and the tests were not run.

## lens: intent
- LOW — CHANGELOG.md (run-service lines) — says `fm pause --now` exits 4, but plain `fm pause` also exits 4 because `panicked()` reads the same PANIC flag (serve.py:1655) — fix: name both forms — confidence high — siblings: none found (not grepped)
- MEDIUM — plugin/lib/sampo/serve.py `_run_unit_text` (~334–358) — ExecStart pins `sys.executable` and `PLUGIN_ROOT/bin/fm` at enable time. `unit_text` (serve.py:36) resolves through `env` at every start for this reason. A reinstall or moved plugin strands the run unit, and Restart=on-failure then loops until the start limit trips — fix: resolve `fm` through `env` as serve does, or have `status` flag a stale path — confidence medium — siblings: not grepped

## lens: adversary
- ok. Destructive sinks cleared: serve.py:183 (path from `units()`, ours-only marker), 409 (removes the file it just wrote), 432 (`run_service_off`, guarded by RUN_MARK and HOME_TAG), 1498 (`_unbeat`, OSError swallowed). `--service` abbreviations are blocked by `allow_abbrev=False` (cli.py:10347). No finding.

## lens: edge
- HIGH — plugin/lib/sampo/serve.py `cmd_run` timeout branch (`elif code is None: fail(...)`) and `_next_runnable` (serve.py:475–508) — a task that hits `--timeout` (60 min) exits 1 with no quarantine. Restart=on-failure restarts it after 30 s. The in-memory skip and fails state is lost, so `_next_runnable` reselects the same task. Each cycle is about 60 min, so StartLimitBurst=5 in 600 s never trips — roughly 23 sessions per day per project, burning usage. Repro (not run): a stub claude that sleeps, `--timeout 1`, count restarts. Verdict: PLAUSIBLE — fix: quarantine or persist the skip on timeout, or exit STOPPED_EXIT for timeouts — siblings: none found (not grepped)

## lens: performance
- LOW — plugin/lib/sampo/cli.py:13378 — a normal `fm run` adds one argparse option and a getattr. The NUMBERS line is missing and nothing was timed — fix: `NUMBERS: none: one argparse option, not timed` — siblings: none

## Acceptance criteria
- `--service on` writes an enabled unit with Restart=on-failure (serve.py:356) and `off` removes it: not verifiable from code without running `-k RunService`. Code and test assertions (test_serve.py:524–527) point to met.
- Second `on` refused with the active unit's name: not verifiable. `-k RunServiceOnce` was not run.

## Implicit decisions
- RestartSec=30 and StartLimit 5/600 reused from serve (serve.py:28).
- RestartPreventExitStatus=4 keeps a paused or stopped runner down.
- Cap and stall exits (0) also stay down.
- Timeout defaults to 60 min.
- Unit name is `foreman-run-<slug>.service`.
- Flags are captured from `sys.argv` (`_run_flags`).
- No linger handling for run units, unlike serve.

## Not checked
- Test execution (`-k RunService`, `-k RunServiceOnce`) and test bodies.
- Checklist tail (after line 350).
- `_flags_before_paths` effect on `_run_flags`.
- Remaining touched.md functions.
- Non-systemd hosts.

Noticed: `_run_flags` reads `sys.argv` instead of the parsed args, which is fragile if `cmd_run` is called programmatically. Its own task.
Noticed: none further.
