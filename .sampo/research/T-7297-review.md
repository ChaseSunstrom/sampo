**Verdict: changes needed.** The lane-root change is sound. The shared `lane_base` fallback (core.py:1906-1907) is not: it misreads a landed lane that merged trunk, and it changes main-checkout behaviour that no test covers. The acceptance verify command also never runs the new tests.

## lens: intent
- MEDIUM — plugin/tests/test_close_gates.py:915-1081 — Every `merged_lane` test leaves the lane active, so none covers the landed case with trunk moved; the only landed test (1048) has no trunk move. The AC's merged-trunk fixture per gate is therefore incomplete. — Add a landed-after-trunk-move fixture and assert `_landed` and `_task_view` don't name the trunk file. — PLAUSIBLE — siblings: none found (grepped `merged_lane(`, all in this class)
- MEDIUM — plugin/tests/run.py verify line (brief AC) — `python3 plugin/tests/run.py test_accept_check test_ptier_audits` doesn't select test_close_gates.py, so the new class never runs under the AC. — Add `test_close_gates` to the verify command, or move the class into test_accept_check. — CONFIRMED — siblings: none found
- LOW — plugin/lib/sampo/train.py:7305-7307 — Already converted (`lane_base or task_base`); no action. Noted only as a checked sibling. — none — CONFIRMED — siblings: none

## lens: adversary
- ok. The new calls use `_git` with argument lists, no shell, and no untrusted text reaches them. No new env, path or hook surface.

## lens: edge
- MEDIUM — plugin/lib/sampo/core.py:1903-1907 — Lane landed after it merged trunk: lane HEAD is in main, so mb == HEAD, the fallback returns `task_base`, and the span start..HEAD holds trunk's files since the start. Repro: in `merged_lane`, run `git -C <repo> merge --no-ff -m "Merge T-x: lane1" foreman/lane1`, then `cli._landed` names `trunk/t.txt`. Before the diff it returned HEAD and named nothing. `_others` only subtracts "Merge T-…" commits, so a plain trunk commit isn't removed. — Fix: when mb == HEAD, use the first-parent-of-the-lane-merge or start..(the lane's last non-trunk commit), not start..HEAD; add the fixture above. — PLAUSIBLE — siblings: every lane_base caller: cli.py 1231, 2974, 3083, 3137, 3335, 3343, 3360, 3372, 3394, 3560, 4961, 9899; core.py:1966; infra.py:219
- MEDIUM — plugin/lib/sampo/core.py:1906 — Main checkout: root is main, so tip == HEAD and mb == HEAD always. Whenever main has moved past the start, the old code returned HEAD (nothing since HEAD); now it returns task_base, so every close from main counts landings by other lanes since focus. Only `merged_in` subtraction mitigates. No test runs against the main checkout. — Fix: scope the fallback to lane roots (`root != main_worktree(...)`) or state the new behaviour and test it. — PLAUSIBLE — siblings: same caller list as above
- LOW — plugin/lib/sampo/core.py:1901-1906 — Each lane_base call adds one `rev-parse HEAD` spawn on the merged path. No NUMBERS measurement was recorded. — Fix: read HEAD once at the top and reuse it. — CONFIRMED — siblings: none found

## Acceptance criteria
- Each gate reads the lane's own change after a trunk merge: **partly met**. About 12 gates are tested (test_close_gates.py:934-1074). The landed-after-trunk-move case isn't.
- Per-gate merged-trunk fixture: **partly met**. Not verifiable for cli.py 1231, 3335, 3343, 3360, 3372, 3394 (not mapped to gates).
- Verify command: **not met**. test_close_gates isn't selected.

## Implicit decisions
- lane_base's fallback applies to the main checkout too.
- cmd_audit without `--base` now diffs from lane_base, not task_base.
- Remaining task_base sites (hooks.py:5500, find.py:798, smith.py:1413, cli.py:3764, objections.py:71, split.py:131) are left on the start snapshot.

## Not checked
- Performance numbers (none recorded); which gates the cli.py 1231 and 3335-3394 sites serve; FIX branch of `_proved_gaps`; core.py:10665 and 11996; the hooks/find/smith sites' gate status; tests were not run (read-only).

Noticed: the landed-lane fallback (core.py:1903-1907) and the main-checkout case need a decision on which base the close should read; a per-close memo of `lane_base` would cut the git fan-out across about 12 call sites.
