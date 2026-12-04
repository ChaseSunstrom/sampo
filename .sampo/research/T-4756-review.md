**Verdict: changes needed.** The tip race below lets a lane skip the guard, self-change gate, private-term check and criteria. Pin that before landing.

## lens: adversary

- MEDIUM — plugin/lib/sampo/train.py:741-742 (with lanes.py:3020, 3141) — `merge()` fixes `tip` at 3020 and judges the guard, self-change gate, private-term check and criteria against it. The train then re-reads the branch tip itself at 741 and skips `_held` for any id in `judged` (742, 755). Criteria `_verify` and the train-lock wait both run in that gap. If a live builder commits to the lane branch in the gap, the new commits land through the gate with no guard, self-change, private-term or criteria check. The gate is the only one of those that still runs. Reproducer, not run: start `lane merge T-x`, and while criteria run, commit a change to a guarded path or add a private term on `foreman/T-x`. The train's `rev-parse` picks up the new tip, and `judged` skips `_held`. Fix: pass `judged` as `{id: tip}`. In `_run`, skip `_held` and the child's `_verify` only when `judged.get(b.id) == tip`. Otherwise run them, or raise a PolicyError "lane moved while merging". Add a test that advances the lane branch between the two. — confidence: high on the code path, medium on how often it fires.

- LOW — lanes.py:3144-3150 — a one-id conflict refusal writes no `lane_conflict` event and no `_conflict_brief`, which the plain path did. `_park_kind` still maps it to a conflict mark. Fix: log the event, or note the gap in the docs entry. — confidence: medium.

- LOW — lanes.py:806-820 (`cmd_lane`) — the output still says "merged … (--no-ff)", but the train fast-forwards a merge built in a scratch tree. `twins(main, "HEAD^1", "HEAD")` assumes a `--no-ff` merge commit, so the "functions changed" reading may differ. Not verified. Fix: print `merge.gate` instead of the `--no-ff` wording, and check `twins` against the train's merge commit. — confidence: low.

Checked and fine:
- No exception path falls back to the plain merge. The only fall-through is `not meta.get("checks")`, read from Sampo state, not from the repo, so a lane commit cannot empty it.
- `UsageError` (checks removed in between) and `LockTimeout` (train busy) fail closed with nothing marked. `cli.py:3350` handles both.
- `--unverified` waives only criteria; a test covers that.
- A red lane never touches trunk or the lane branch.
- The private-term check at 3032 still runs before the gate.

## Acceptance criteria
- A one-id merge goes through the gate: met, `_merge_gated` calls `train.train` (lanes.py:3086, 3141).
- A red or conflicting lane is refused and marked: met, subject to the LOW conflict-brief gap.
- No checks configured means a plain merge, stated in the output: met, `merge.gate` reads "no gate ran".
- The tests fail without the change: not verified, I did not run them.

## Implicit decisions
- No checks means a plain merge rather than a refusal.
- `judged` skips `_held` and `_verify` for the lane, but not the probe.
- A one-id merge now fast-forwards instead of making a `--no-ff` merge commit.
- A `PolicyError` with no `left` marks nothing.

## Not checked
- Whether the new tests fail without the change.
- Ungated single-lane paths in serve.py:702 (`_integrate_lane`), louhi.py:3543, pr.py:73, release.py:320 and the `task finish` landings.
- Whether a builder session can run `sampo check rm` to un-gate the project.
- Whether `drop_landed_target` is safe on a lane that is a tip's worktree.
- The doc and test hunks: the brief says no step names `docs/map/files-lib-5.md`, `lanes.py`, `test_lane_train.py` or `test_lanes.py`. This is a plan gap, not a code defect.

**Noticed:**
- `sampo check rm` and `add` (cli.py:5814-5831) show no lane or builder guard. If a builder session can run it, the project can be un-gated.
- serve.py:702 `_integrate_lane` does `git merge --ff-only` after only `fm check` and selfgate. Confirm it is as gated as the train.
- Files: ~/.claude/foreman/.claude/worktrees/agent-a68b1106ec5ac11b4/plugin/lib/sampo/train.py and ~/.claude/foreman/.claude/worktrees/agent-a68b1106ec5ac11b4/plugin/lib/sampo/lanes.py.
