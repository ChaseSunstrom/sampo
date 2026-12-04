---
id: T-5072
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_smith_deadline_keep.py, plugin/lib/sampo/smith.py]
depends_on: [T-5071, T-5017]
source: user
created: 2026-11-19T05:02:09Z
updated: 2026-12-01T04:00:23Z
parent: T-4313
big_key: c4
big_sig: 8a61e5ac
harness_plan: big
---
# A stop at the deadline keeps the green step
## Raw request
> Child c4 of T-4313 (The reasoning layer is the default and it works): A stop at the deadline keeps the green step
## Interpretation
T-4313's Design, the interfaces this child touches:
- decision: no two children touch smith.py in one wave: c2 then c3 are ordered with after
## Assumptions (confidence)
## Acceptance criteria
- [ ] a guided run whose step is green when the deadline or time limit stops it commits that step and says so in the stop reason — verify with `python3 plugin/tests/run.py test_smith_deadline_keep`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with the scripted fake model (green step, then deadline), then keep the step at the stop  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T05:02:09Z created
- 2026-11-19T05:02:16Z set depends_on=['T-5071', 'T-5017']
## Follow-ups captured
- [ ] FIX: FIX: Sampo's own info/exclude build patterns (smith.py) now make fm lane rm refuse; exempt them as cache (lanes.py _ignore_rules_changed; test_lanes:6163 pins the current behaviour) (f-045d4fe8 discovered)
- [ ] FIX: FIX: killsafe._STARTED keeps a started pid after its Popen is reaped, so a group kill after pid reuse can reach an unrelated session leader (pilotsig.py:285, smoke.py:72, smith.py:6016); drop or start-time-check the entry on reap (found in… (f-56ea3192 discovered) — whole text: audits/T-5072.finding-56ea3192.md
- [ ] FIX: T-3231 remainder: the job's Landlock is write-only; the AC asks for credential reads denied by allow-list inversion and ABI 4 TCP port rules (test_jobtier.py:140 checks writes only). Also job_writes (smith.py) swallows landlock.Refused (T-… (f-d9340295 discovered) — whole text: audits/T-5072.finding-d9340295.md
- [ ] FIX: FIX: headless claude runs in fm code (smith.py RUNNERS claude work, line 415) and draft (draft.py:86) still use --permission-mode acceptEdits, so under ~/.claude or a .claude worktree they hit the same sensitive-path refusal T-5889 fixed f… (f-d94e802a discovered) — whole text: audits/T-5072.finding-d94e802a.md
- [ ] FIX: sink and state-write inventories are red on trunk: panels.py sheet and smith.py put_back write unrouted (test_private_sink_inventory), fmguard.py:5436 _draft_run expanduser reaches the real home (test_state_write_inventory), unclassified c… (f-7ebb2f19 discovered) — whole text: audits/T-5072.finding-7ebb2f19.md
