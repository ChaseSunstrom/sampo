## intent: changes needed

- HIGH — `plugin/lib/sampo/cpu.py:363-380` (`claudes_own`), `:383-404` (`idle_at_start`): it treats the scope as the session's, but on this machine the scope is the terminal's. `/proc/self/cgroup` is `.../user@1000.service/kitty-10657-0.scope`. Its `cgroup.procs` lists about 50 pids. They include several `bash` shells (10663, 14429, 462614) and a `claude` (14205). kitty puts every new tab's shell into the same scope. This breaks in two ways:
  - **Idle never engages in the common case.** Any other tab's shell or session is a sibling, not an ancestor or descendant, so `claudes_own` returns False (`:378-379`). The request is only met when the session is the sole tenant of its scope.
  - **When it does engage, it deprioritises the user's own shells.** `cpu.idle=1` is set once at start (`:397`) and never cleared. There is no SessionEnd reset (the only caller is `hooks.py:745`). After Claude exits, the idle flag stays on the scope. A tab the user opens later, or the same shell after Claude exits, runs `make` or `cargo` at idle priority against the browser. That is the opposite of the request.
  - Reproducer: `cat /sys/fs/cgroup/<own scope>/cgroup.procs`, then `comm` of each pid; or start one `claude` in a fresh kitty, open a second tab, and read `cpu.idle` there.
  - Fix: don't idle the shared scope. Run the gates, tests and builds in their own transient scope with `CPUWeight=idle` (`systemd-run --user --scope -p CPUWeight=idle`), or reset `cpu.idle` at SessionEnd and only touch scopes that Sampo or Claude created.
  - Confidence: the shared scope is verified. The effect on the browser is unmeasured.
- MEDIUM — `cpu.py:367-370`: ancestors are always counted as the session's own, not only the shell. A scope that holds the terminal emulator or an editor as Claude's ancestor (vim `:terminal`, a kitty started under `systemd-run`, an `app-*.scope`) passes `claudes_own`. That program is then set idle, although the docstring promises a scope shared with the user's own program "stays at normal priority". `plugin/tests/test_cpu_idle.py:133` only covers a sibling editor. Fix: allow only the shell, or require that ancestors are a shell by `comm`, and add a test with an ancestor editor. Confidence: PLAUSIBLE, not run.

## adversary: ok

No guard bypass found. `plugin/lib/fmguard.py:7270-7273` files `cpu idle` under system, the same as `cap`, and resolves variables first. The idle test is only the table in `test_guard_cpu.py:29-30`; the rule at `fmguard.py:7270-7273` is untested otherwise. The guard does not cover a direct `echo 0 > …/cpu.idle` (LOW; there is no threat in the agent lifting its own idle).

## edge: changes needed

- MEDIUM — `cpu.py:397` / `hooks.py:743-745`: the SessionStart `systemctl` call has a 5 s timeout and sits before `find_project`, so a hung user manager adds up to 5 s to each startup and resume. It also runs for workers and one-off sessions. That is rare and bounded, so LOW to MEDIUM. Fix: skip when `FOREMAN_WORKER_OF` is set, and use a 1-2 s timeout since the file-write fallback exists.
- LOW — `cpu.py:349-352` and `:399-401`: read-modify-write of `state/cpu.json` with no lock. Two sessions starting together can drop each other's `cap` or `samples` update. This was already true for `cap()`, but the start-time write is new and runs on every session.

## operator: ok

Cost is one `systemctl` call (about 50 ms) plus `/proc` stat reads per start. I found no always-on cost.

- LOW — `plugin/lib/sampo/cpu.py:1-14`: the module docstring still says Sampo never sets a cap or priority. It does not mention idle or `idle_at_start`.

## maintainer: changes needed

- MEDIUM — `plugin/tests/test_cpu_idle.py:19-37`: the fake `systemctl` does nothing, so the tests never show that `CPUWeight=idle` or `CPUWeight=` changes `cpu.idle` on a real systemd. They only exercise the file-write fallback. Nothing covers the kitty shape above (several shells in one scope, idle left on after Claude exits) either. Fix: add a case where a non-session shell joins after start, plus one opt-in real-scope test.
- LOW — `cpu.py:350` and `:400`: `st["idle"]` is written but never read. `cmd_cpu` reads the cgroup file (`:442`). Only a test reads `st["idle"]["how"]`. Fix: drop it, or show it in `cmd_cpu`.

## Acceptance criteria

- **AC1 (a plain user program gets nearly all the CPU it asks for):** not verifiable from the code. I could not run the probe. Design-wise, it only holds for an unshared scope (see HIGH).
- **AC2 (marks scope at start; `idle on|off` sets it; `cpu` shows it):** met in the unit tests (`test_cpu_idle.py`, fake cgroup). The real-scope behaviour is not verified.

## Not checked

- The AC1 probe and `run.py test_cpu_idle`: no execution tool.
- The `docs/map/files-lib-5.md` edit.
- `T-4988.diff` is empty (0 lines), so I reviewed the lane files directly.

**Noticed:** `sampo cpu cap` has the same shared-scope assumption (`cpu.py:285-303`). It would cap every shell in a kitty scope, not just Claude.
