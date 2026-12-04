---
id: T-4544
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-13T06:14:53Z
updated: 2026-11-13T06:25:17Z
base: 27bc52ffc852b2d1e41c0556442c3730a42a0355
base_tree: 3c368e4ed9507a4148e9e0e4993fa013688c1a1f
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T06:14:54Z
plan0_scope: []
verified: strong
---
# FIX: trunk's doctor is red after T-4525: claude plugin validate --strict warns that the Stop wait-timer hook uses the plugin root unquoted in shell form, so every train refuses 'the base is red'
## Raw request
> FIX: trunk's doctor is red after T-4525: claude plugin validate --strict warns that the Stop wait-timer hook uses the plugin root unquoted in shell form, so every train refuses 'the base is red'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] claude plugin validate --strict passes for the plugin folder and the wait-timer hook still runs — verify with `python3 plugin/tests/run.py test_docs test_wait_deadline`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] give the wait-timer Stop entry the exec form the other handlers use (an args list); test_docs holds the waker to that form
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs test_wait_deadline` → exit 0 · Ran 65 tests in 59.4s (20 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Site 3s, Fences.test_fm_new_lists_copies_and_never_overwrites 3s; cpu 18.2 s; waited 274 [ran] [tree 2cdfc6ae9a34] [world c30dcdb9a4] (2026-11-13T06:16:10Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_wait_deadline` → exit 0 · reused: the same command passed on this tree and world at 2026-11-13T06:16:10Z [ran] [tree 2cdfc6ae9a34] [world c30dcdb9a4] (2026-11-13T06:17:09Z)
- (audit edge) `ran claude plugin validate --strict on the plugin folder and the repo before (exit 1, the Stop warning) and after (exit 0, both); ran the wait-timer hook by hand with an empty payload (exit 0); test_docs and test_wait_deadline green` → an empty args list is the exec form to the validator and the hook takes no arguments; the directory's licence and icon notes are listed but do not fail validation [tree 2cdfc6ae9a34] (2026-11-13T06:17:09Z)
- (audit adversary) `ran claude plugin validate --strict on the plugin folder and the repo before (exit 1, the Stop warning) and after (exit 0, both); ran the wait-timer hook by hand with an empty payload (exit 0); test_docs and test_wait_deadline green` → asked whether the exec form changes what runs: the same file is run with no arguments and no shell between, so a plugin path with spaces or shell characters can no longer split or be interpreted; nothing else in hooks.json changed [tree 2cdfc6ae9a34] (2026-11-13T06:17:09Z)
- (audit self) `ran claude plugin validate --strict on the plugin folder and the repo before (exit 1, the Stop warning) and after (exit 0, both); ran the wait-timer hook by hand with an empty payload (exit 0); test_docs and test_wait_deadline green` → no findings [tree 2cdfc6ae9a34] (2026-11-13T06:17:09Z)
## Log
- 2026-11-13T06:14:53Z created
- 2026-11-13T06:14:54Z focused
- 2026-11-13T06:14:54Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T06:25:07Z done
- 2026-11-13T06:25:17Z committed 00da74bc4 (2 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4541 [FIX S, done, 1 steps] FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is …
- T-3406 [FIX M, done, 1 steps] Sampo lane train can never pass in this repo: its gates run in a scratch worktree, where… — lesson: none: a reviewed builder lane; its less…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-13: Accepted the plugin supply-chain baseline after review: security-guidance 2.0.19 to 2.0.20 from the official marketplace (auto-updated 2026-11-12). …
- similar finished tasks took 1–1 steps
## Regression test
none: the red is claude plugin validate --strict's own warning (reproduced on trunk 27bc52ffc: exit 1, 'hooks.Stop: Shell command uses the plugin root without quotes'; exit 0 after); test_docs now holds the waker to the exec form, which fails on the old entry
## Lessons
- a builder lane that edits hooks.json or the plugin manifest must run claude plugin validate --strict itself: sampo doctor is in the train's base check, not in a builder's own tests
## Files touched
- plugin/hooks/hooks.json
- plugin/tests/test_docs.py
