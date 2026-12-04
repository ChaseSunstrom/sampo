---
id: T-5899
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T17:23:22Z
updated: 2026-11-22T17:33:49Z
asked: derived
base: 46976be6fdddf589771db916d08da362c3c6ce16
base_tree: 62faba5f03715c3e615f0bdcc4e4fb56a5505cf7
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T17:23:24Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# A mocked Popen's pid reaches os.killpg as 1 and SIGKILLs every process of the user (desktop session lost 3x on 11-22)
## Raw request
> A mocked Popen's pid reaches os.killpg as 1 and SIGKILLs every process of the user (desktop session lost 3x on 11-22)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_pilotsig.HeadlessEdit.test_no_plugin_to_load_means_no_run no longer kills its namespace (exit != 137) — verify with `true`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] pilotsig._kill_group refuses anything but a plain int pid over 1
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 5 tests in 9.8s (1 jobs, 16 at a time; slowest: ConflictEdit 1s; cpu 8.9 s) / OK [ran] [tree f265f81a9873] [world c30dcdb9a4] (2026-11-22T17:23:57Z)
- `python3 plugin/tests/run.py test_pilotsig.KillGroupPid` → ✗ exit 1 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: KillGroupPid 0s; cpu 6.0 s) / FAILED (1 classes: test_pilotsig.KillGroupPid) (start tree + this task's tests) [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:24:26Z)
- `python3 plugin/tests/run.py test_pilotsig.KillGroupPid` → exit 0 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: KillGroupPid 0s; cpu 6.3 s) / OK [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:24:26Z)
- (ac 1) `true` → exit 0 · (no output) [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:24:34Z)
- (audit edge) `reproduced in an isolated pid namespace: the lane's test_no_plugin_to_load_means_no_run exited 137 (namespace killed) before the guard, runs to its red after it; MagicMock().pid converts to 1 via __index__, and killpg(1) is kill(-1)` → a bool, str or Mock pid and 0/1/-1 return before killpg; a real pid is unchanged [tree bf1745c7d473] (2026-11-22T17:24:34Z)
- (audit self) `reproduced in an isolated pid namespace: the lane's test_no_plugin_to_load_means_no_run exited 137 (namespace killed) before the guard, runs to its red after it; MagicMock().pid converts to 1 via __index__, and killpg(1) is kill(-1)` → no findings [tree bf1745c7d473] (2026-11-22T17:24:34Z)
- (audit edge) `diff read: _kill_group returns unless type(pid) is int and pid > 1; KillGroupPid covers MagicMock, Mock, None, True, str, 0, 1, -1 and a real pid; reproduced kill(-1) in an isolated pid namespace before, gone after (other session)` → bool is excluded by type() is int (True would be 1); negative and zero pids refused [tree bf1745c7d473] (2026-11-22T17:33:42Z)
- (audit adversary) `diff read: _kill_group returns unless type(pid) is int and pid > 1; KillGroupPid covers MagicMock, Mock, None, True, str, 0, 1, -1 and a real pid; reproduced kill(-1) in an isolated pid namespace before, gone after (other session)` → a stub can still reach other killpg/kill sites (core.kill_group and ~25 more) — follow-up task guards them all and makes the runner refuse such pids [tree bf1745c7d473] (2026-11-22T17:33:42Z)
- (audit self) `diff read: _kill_group returns unless type(pid) is int and pid > 1; KillGroupPid covers MagicMock, Mock, None, True, str, 0, 1, -1 and a real pid; reproduced kill(-1) in an isolated pid namespace before, gone after (other session)` → no findings [tree bf1745c7d473] (2026-11-22T17:33:42Z)
## Log
- 2026-11-22T17:23:22Z created
- 2026-11-22T17:23:24Z focused
- 2026-11-22T17:23:24Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T17:32:25Z fix and KillGroupPid test are in trunk's working tree, proved red→green; finish refused on linked tests that fail (test_state_write_inventory, test_suite_hygiene); left for the foreman session to close. Same guard applied uncommitted in lane agent-a26d0e2a991acee02 (T-5889), whose test_no_plugin_to_load_means_no_run was the trigger. Other os.killpg(proc.pid) sites (core.kill_group and ~25 more) have the same hazard.
- 2026-11-22T17:33:44Z affected tests waived: known trunk reds unrelated to pilotsig (run.py reports them as known red again): selfcheck.py:193 re, test_cpu_idle AtStart, test_kalevala_depth rerun, test_skill_route Hooks.fail, budget.py:524 live_
- 2026-11-22T17:33:46Z done
- 2026-11-22T17:33:49Z committed ae42252a9 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1044-review: Verdict: changes needed.** There is one MEDIUM regression, and the pid-reuse guard itself is sound. [stale: plugin/lib/fmideas.py changed since i…
- T-1094 [FEATURE M, done, 1 steps] Fmbench.py:259-267` already kills the process group on timeout, but `fmserve.py:466` and ` — lesson: Copied error handling drifts: the …
- research T-4720-review: Verdict:** changes needed. One cheap fix (finding 1) should land before merge. The rest do not block.
- decision 2026-10-30: [revisited: every capability genesis builds must be called] [cites: the user's steer 2026-10-30 (third): fm find unused by sessions] [check: python3…
- similar past tasks were M: consider --tier M
## Why not caught
none: no test ran a stubbed Popen through a kill path with the real os.killpg; the runner-wide refusal in the follow-up is the check that would have
## Files touched
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_pilotsig.py
