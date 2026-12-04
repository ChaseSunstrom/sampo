**Verdict: approve with nits.** I found no CRITICAL or HIGH defect. I could not run commands, so every "met" below comes from reading the code, not from a test run.

## lens: adversary

- MEDIUM — fmguard.py:435-436 with 861-866 — `_resolve` normalises lexically. `LANE/link/../README.md`, where `LANE/link` is a symlink into a main-checkout directory, is judged inside the lane and skips "brief". The new allowance lets a main session create that symlink. The realpath variant should catch it, but only if `classify_write` refuses when any variant lies outside the lane. I read it as per-variant, so the resolved target is refused, but I did not execute it. Fix: realpath the parent directory before `normpath`, or refuse any `..` that follows a symlink. Confidence: moderate.
- MEDIUM — hooks.py:1203-1206 — no builder-liveness check. A main session can edit a lane while its builder is still running, so two writers share one tree. Fix: refuse when the lane's task has a live builder or lock. Confidence: moderate.
- LOW — hooks.py:1149-1150 with cli.py:4261-4267 — a task matched by branch only but active in another lane can be re-homed. The automatic `sampo focus` calls `cmd_focus`, which pauses other active tasks with the same `meta.lane`. Fix: only auto-focus when the task's recorded lane is this lane or unset. Confidence: moderate.
- LOW — hooks.py:1134 — `split(" (", 1)[0]` truncates a lane name containing " (", so the hook can focus a different lane than the command touches. Fix: match the whole path before splitting, or refuse names containing " (". Confidence: low.
- LOW — hooks.py:1177-1224 — the focus side effect still runs when the command is then refused for a main-checkout path. Fix: run the focus only after the command's targets are confirmed inside the lane. Confidence: moderate.

Checked and holding, by reading only:
- **Symlinks out of the lane:** refused through the per-variant strict-under test (fmguard.py:861-866).
- **The lane root itself and the worktrees folder:** refused, because the test is strictly under.
- **Mixed commands:** a lane path combined with a main or state path fails the per-variant test.
- **Merge:** `_briefed_lane_merge` (5583-5590) allows only one positional argument and the flags in `_LANE_MERGE_FLAGS`. It requires every cwd in the walk to be a briefed lane, so a failed or skipped `cd` is refused.
- **Checkout, reset --hard, clean, worktree remove:** these stay refused. The "brief" exemption applies only to merge and to writes. The destructive-category checks at fmguard.py:5897 and 5946-5955 are independent of it.
- **Core:** `_is_core` (647-658) covers only the plugin directories under foreman_home. A lane's copy of fmguard.py or hooks.py is not core, so editing it needs no grant. The guard in effect is this plugin's, so it affects a lane only after that lane's branch is merged.
- **Auto-focus:** it runs this plugin's `bin/fm` with `SAMPO_LANE_CHILD=1`, so `lane_reexec` (py.py:221) does not hand over to the lane's own copy. It has a 2.5 s deadline, its own process group and `kill_group`, so it cannot hang the hook.
- **Fail-closed paths:** an exception in `_pre_tool_use` gives a deny, and a missing `briefed_lanes` defaults to `()`.
- **Cost on non-lane calls:** `_lane_dir` is a string check, and the focus path is reached only for lane targets.

## lens: intent
- LOW — test_guard.py (LaneAutoFocus) — the changed test now uses two open tasks. No test pins the refusal text for the single-task, unfocusable case. Fix: add that case.

## lens: edge
- LOW — hooks.py:1172 — `_lane_looked` says it "found none" even when a different task is active in the lane. Fix: name the active task.

## lens: operator
- LOW — The focus is one subprocess of at most 2.5 s, only on the first brief per lane, behind a lock. The cost is negligible.

## lens: maintainer
- LOW — fmguard.py:5583 — `_briefed_lane_merge` repeats `_lane_merge`'s flag logic. Fix: share one helper.
- LOW — test_lane_guard_agent.py has no negative tests for `..`, a symlink, an odd lane name, `git merge; rm main`, `cd x || true`, or checkout/reset at the lane root. Fix: add them. They would confirm or refute the MEDIUM symlink finding.

## Acceptance criteria
1. A main session with no task may write inside a lane once its task is focused: met by reading (hooks.py `_pre_tool_use`, fmguard.py:861-866); tests not run.
2. `cd LANE && git merge BRANCH` at the lane root is allowed: met by reading (fmguard.py:4226-4228, 5583-5590); tests not run.
3. Other categories and paths outside the lane stay refused: met by reading; the symlink case needs a test.
4. The suite and gates pass: not verifiable from the code.

## Implicit decisions
- Exactly one runnable task per lane, so two matches means refuse.
- A lane is "briefed" through the branch `foreman/T-N` or the brief's recorded lane or branch.
- The merge flag whitelist is `--no-edit`, `--no-commit`, `--no-ff`, `--ff-only`, `-q`, `--quiet`.
- Focus is automatic, with a 2.5 s deadline, from the main session.
- The exemption is judged per path variant (the path and its realpath).
- Any error means deny.

## Not checked
- I ran no tests or gates.
- I did not read test_guard.py or test_lane_guard_agent.py beyond the diff.
- I did not check subagent confinement to another builder's lane beyond `_visiting` and `confine`.
- I did not check the behaviour when git is missing or slow.

**Noticed:**
- `_resolve` (fmguard.py:435) is lexical, so a `..` after a symlink is misjudged for every category, not only "brief".
- `cmd_focus` pauses other tasks that share a `meta.lane`, which can re-home a task across lanes.
- The `.git` file inside a lane is writable under the new allowance, and it should probably be refused.
- The lane tests have no negative or adversarial cases (listed above).
