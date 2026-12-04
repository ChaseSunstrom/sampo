---
id: T-4152
type: FIX
tier: M
status: deferred
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T04:53:43Z
updated: 2026-11-17T15:11:53Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-11T06:56:49Z
plan0_scope: []
base: 6c860bcc9e8539002fc17edc58a56603237e790d
base_tree: d13c52e8e18a34f5b6a868b85d8e5c817970310f
paused_tree: fad6560d69490a527b4ba6fc5d4a84f93b3a4c6d
revisit: 2026-11-24
---
# FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
## Raw request
> FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the user's finish-over-budget steer; and the foreground-wait guard blocks short bounded waits (20), the piped-gate guard refuses | tail after check --affected (9) instead of reading the exit itself CONTEXT: from mining the JARVIS session's logs 2026-11-10 (T-4134; data ~/.cache/claude-ops/jarvis-data); not yet checked against current code: prove it first
## Interpretation
Reading 1 (taken): three hook refusals fight the user's standing direction (finishing beats saving usage; never held back): (a) the budget gate denied subagents 'while usage is ahead of pace' 9 times; (b) the foreground-wait guard blocks short bounded waits (20 times: e.g. `sleep 5; tail log`, a loop with a visible small bound); (c) the piped-gate guard refuses `sampo check --affected … | tail` (27 + 9 times) instead of making the pipe harmless. Each should act, not refuse. Reading 2 (ruled out): remove the three guards: each stops a real failure (runaway spend, an idle session, a red gate read as green).
A complete version has:
- (a) With the profile's finish-over-budget direction (or drive --pace off) the pace check never denies a subagent: it logs and allows; a hard cap the user set (sampo budget) still denies. The denial text, when it stands, names the setting that lifts it.
- (b) A wait whose total bound is visible and small (sleep N with N ≤ 30 total, a for-loop over a literal range times its sleep ≤ 30 s, `timeout N` ≤ 30) passes; unbounded `while`/`until` loops and long sleeps still get the run_in_background advice.
- (c) For a gate piped to tail/head/grep, the hook rewrites nothing but the gate itself makes its exit code survive: sampo check detects a pipe on stdout and writes its verdict line last to stderr plus the result file, and the guard lets the piped form through when the command starts with `set -o pipefail` or the gate is sampo's own (whose verdict the Stop/next hooks read from state, not from the pipe's exit). Evidence recording (`sampo task evidence --run "… | tail"`) keeps using the real exit (T-3383 covers that).
- Each has pass and still-refused tests.
## Assumptions (confidence)
## Acceptance criteria
- [ ] pace doesn't deny subagents under the finish-over-budget direction; a hard cap does — verify with `python3 plugin/tests/run.py test_budget -k pace_direction`
- [ ] short bounded waits pass, unbounded ones don't — verify with `python3 plugin/tests/run.py test_drive_wait test_hooks -k bounded_wait`
- [ ] a piped sampo gate is let through only where its verdict can't be lost — verify with `python3 plugin/tests/run.py test_hooks -k piped_gate`
## Non-goals
## Approach (options → choice → why)
1) Change each rule's condition as above; fails if: (c) lets a red gate read green in a `&&` chain, so the pass applies only where sampo's own state carries the verdict and the next command isn't a commit/push/finish in the same line.
2) Turn refusals into warnings (additionalContext) across the board; fails if: warnings are skimmed, the idle-session and red-gate cases return.
3) use what exists: test_budget, test_drive_wait, test_hooks hold these rules' tables and the profile reader exists; likely outcome: conditions change, tables grow.
4) do less: only (a), the one that contradicts a direct steer; fails if: 47 refusals of (b)/(c) per session stay.
Choice: 1 on 3 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests for (a), (b), (c): pass shapes and still-refused shapes  <- CURRENT
2. [ ] (a) pace never denies under finish-over-budget; (b) bounded waits
3. [ ] (c) piped sampo gate; suites green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_budget -k pace_direction` → ✗ exit 1 · run.py: no test matches test_budget with -k pace_direction [ran] [tree 32ae5716fc66] [world c30dcdb9a4] (2026-11-11T06:56:51Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_wait test_hooks -k bounded_wait` → ✗ exit 1 · run.py: no test matches test_drive_wait, test_hooks with -k bounded_wait [ran] [tree 32ae5716fc66] [world c30dcdb9a4] (2026-11-11T06:56:52Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k piped_gate` → ✗ exit 124 · not run class: test_hooks.GatePipe / run.py: stopped at its deadline [ran] [tree 32ae5716fc66] [world c30dcdb9a4] (2026-11-11T07:06:22Z)
- (ac 1) `python3 plugin/tests/run.py test_budget -k pace_direction` → ✗ exit 1 · run.py: no test matches test_budget with -k pace_direction [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:42:02Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_wait test_hooks -k bounded_wait` → ✗ exit 1 · run.py: no test matches test_drive_wait, test_hooks with -k bounded_wait [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:42:03Z)
## Log
- 2026-11-11T04:53:43Z created
- 2026-11-11T05:03:13Z planned: it has criteria and steps
- 2026-11-11T06:46:29Z lane: ~/.claude/foreman.lanes/T-4152 on foreman/T-4152
- 2026-11-11T06:56:49Z focused
- 2026-11-11T06:56:49Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-11T07:33:44Z lane removed: ~/.claude/foreman.lanes/T-4152
- 2026-11-11T07:33:47Z lane: ~/.claude/foreman.lanes/T-4152 on foreman/T-4152
- 2026-11-11T07:43:13Z focused
- 2026-11-11T08:22:40Z lane removed: ~/.claude/foreman.lanes/T-4152
- 2026-11-11T08:31:58Z lane: ~/.claude/foreman.lanes/T-4152 on foreman/T-4152
- 2026-11-11T08:32:00Z focused
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T03:42:44Z land --merged: left active: no close fields on its brief (none came from a builder's report: it held no CHANGELOG line, or none stopped here)
- 2026-11-14T15:07:37Z lane removed: ~/.claude/foreman.lanes/T-4152; dropped: disk at 100%: the lane is clean and every commit of its branch is on the trunk; only caches are left in it
- 2026-11-15T15:35:31Z focused
- 2026-11-15T15:59:38Z deferred: merged long ago; its close needs lenses read from its diff; cleared from focus so train 1115f can land (a focus in the main checkout holds the land until T-4692 is in) (revisit 2026-11-16)
- 2026-11-17T15:11:53Z deferred: weekly usage at 71% against the 75% floor, with kith sharing the half; the in-flight lands, closes and ship come first (revisit 2026-11-24)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4154 [FIX M, planned, 9 steps] FIX: guard false positives from the JARVIS logs: data piped to python, words in text read as commands, visible variable…
- T-4139 [FIX M, planned, 4 steps] FIX: worktree agents lose turns to the harness's isolation refusals: text-free evidence forms and the passing shapes told up front
- T-4155 [FIX M, planned, 8 steps] FIX: sampo check and the docs gates misfire in other projects: an unrelated project gate on every check, deleted tests …
- decision 2026-11-02: [costly] Correction: Mission 3 and the loop rounds run now, bounded by fm budget
