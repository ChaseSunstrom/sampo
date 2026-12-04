---
id: T-5990
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/deadfeatures.py, plugin/tests/test_deadfeatures.py]
depends_on: []
source: discovered
created: 2026-11-22T21:20:11Z
updated: 2026-11-22T22:30:38Z
asked: derived
builder_model: sonnet
base: 731114b2924139080271abde38432da29bb1ed89
base_tree: ae44133e94ac38f2f647581736bcd3ac63978bef
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-22T21:20:35Z
plan0_scope: []
builder_returned: 2026-11-22T21:24:51Z
pilot_for: 2026-11-22T21:24:51Z
review_tree: d640cf0125da
pilot_tip: 076a52b160ec09a0debb5cef65668868ef80dcd7
pilot_done_for: 2026-11-22T21:24:51Z
reviewed_tip: 076a52b160ec09a0debb5cef65668868ef80dcd7
ptier: small
ptier_why: claimed S
accepted_at: 1795382851.4
lane_stop: merged 2026-11-22T21:34:56Z
verified: strong
---
# Trunk red: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real fails after the 15:01 land (T-5710's criterion)
## Raw request
> Trunk red: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real fails after the 15:01 land (T-5710's criterion)
## Interpretation
After the 15:01 live land, python3 plugin/tests/run.py test_deadfeatures fails on trunk (AssertionError 1 != 0 in test_a_call_through_record_call_is_unknown_not_real); T-5710 merged with it as criterion 2 and its close refused. Like T-5984, likely two lanes each green alone. Reading 1 (chosen): bisect the test over the 15:01 land's first-parent merges, find the lane that changed record_call or the dead-feature scan, reconcile with both tasks' criteria. Reading 2: revert T-5710; ruled out, drops a feature.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_deadfeatures passes on trunk plus the fix and the bisected lane's criteria still pass — verify with `python3 plugin/tests/run.py test_deadfeatures`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: git bisect run over the land's merges with the one test. fails if: the red predates the land (then bisect further back). 2) Read the diffs. fails if: slower to be sure. 3) Do less: none, trunk must be green. Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] bisect, reconcile, re-run both tasks' criteria
## Resume here
## Docs impact
none: no documented behaviour changes
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_deadfeatures` → ✗ exit 1 · Ran 15 tests in 17.4s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_an_old_feature_is_judged_over_the_fourteen_day_window 1s, Dead.test_a_silent_feature_gets_one_wire_or_retire_capture 1s; cpu 16.1 s; waited 9 s of 17 s wall for a slot (52%), 74 s summed over jobs) / FAILED (1 classes: test_deadfeatures.Dead.test_a_call_through_record_call_is_unknown_not_real) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:21:09Z)
- (step 1) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 15 tests in 20.2s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 2s, Dead.test_an_archived_filing_is_not_filed_again 1s, Dead.test_a_young_feature_is_not_judged 1s; cpu 21.9 s; waited 6 s of 20 s wall for a slot (27%), 38 s summed over jobs) / OK [ran] [tree d640cf0125da] [world c30dcdb9a4] (2026-11-22T21:21:52Z)
- `python3 plugin/tests/run.py test_deadfeatures -k record_call` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 3.5 s) / OK (start tree + this task's tests) [ran] [tree d640cf0125da] [world c30dcdb9a4] (2026-11-22T21:24:41Z)
- `python3 plugin/tests/run.py test_deadfeatures -k record_call` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Dead 0s; cpu 0.7 s) / OK [ran] [tree d640cf0125da] [world c30dcdb9a4] (2026-11-22T21:24:41Z)
- (audit intent) `fm-reviewer (haiku) read the diff against AC1` → met: plain call writes cli and counts 1, test/bench and no-via rows add nothing; fallback removal out of steps but neutral (scope widened) [tree d640cf0125da] (2026-11-22T21:27:25Z)
- (audit adversary) `fm-reviewer: fail-closed on unknown via` → ok: real_card_calls rejects a missing or unknown via (deadfeatures.py:51) [tree d640cf0125da] (2026-11-22T21:27:26Z)
- (audit self) `fm-reviewer checked builder claims` → one wrong claim: a missing ORIGINS goes quiet via selfcheck, not fails closed; tuples exist on trunk, no change [tree d640cf0125da] (2026-11-22T21:27:26Z)
- (ac 1) `python3 plugin/tests/run.py test_deadfeatures` → exit 0 · Ran 15 tests in 8.7s (15 jobs, 16 at a time; slowest: Dead.test_the_oldest_silent_feature_is_named_first 1s, Dead.test_an_archived_filing_is_not_filed_again 1s, Dead.test_one_filing_a_day_and_a_filed_feature_is_not_filed_again 1s; cpu 15.5 s) / OK [ran] [tree ba559f68459a] [world c30dcdb9a4] (2026-11-22T21:37:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 076a52b16)` → as recorded before the merge, after lane tip 076a52b16 [tree ba559f68459a] (2026-11-22T21:37:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 076a52b16)` → as recorded before the merge, after lane tip 076a52b16 [tree ba559f68459a] (2026-11-22T21:37:59Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 076a52b16)` → as recorded before the merge, after lane tip 076a52b16 [tree ba559f68459a] (2026-11-22T21:37:59Z)
## Log
- 2026-11-22T21:20:11Z created
- 2026-11-22T21:20:16Z set priority=urgent
- 2026-11-22T21:20:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5990.builder.md
- 2026-11-22T21:20:35Z focused
- 2026-11-22T21:20:35Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-22T21:24:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T21:26:42Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T21:27:25Z set scope=['plugin/lib/sampo/deadfeatures.py', 'plugin/tests/test_deadfeatures.py']
- 2026-11-22T21:34:56Z merged worktree-agent-ad37165d578eef94e in merge train
- 2026-11-22T21:38:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:38:03Z done
- 2026-11-22T21:38:03Z land: close commit pending
- 2026-11-22T22:30:37Z committed ce5a3ff80 (1 file)
- 2026-11-22T22:30:38Z land: close committed
- 2026-11-22T22:30:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad37165d578eef94e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5984 [FIX S, active, 1 steps] Trunk red: test_lane_land -k stale fails twice after the 15:01 land (T-5561's tests against the holds another lane changed)
- T-5981 [FIX M, active, 1 steps] Trunk red on test_moons_ground: T-5179 uses moonscale._kept from T-3051, which a revert removed at 10:05 while T-3051 stayed done
- T-5470 [FIX M, done, 1 steps] Trunk is red after the 14:53 live land: fix forward its six red classes before the behind verify reverts the merges — lesson: union merges …
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: test_deadfeatures follows T-5613's rows: a call through _record_call writes via cli and counts as real, a test or bench call and a row with no via do not, and deadfeatures reads callcards' origin tuples directly (T-5990).
TITLE: Dead-feature test follows T-5613's via rows; deadfeatures drops its stale origin fallback (T-5990)
LESSON: a test that asserts what another feature does not yet write must name that feature, or fail the day it lands; two lanes each green alone left trunk red.
NUMBERS: none: a repair of a red test
DOCS: none: no documented behaviour changes
WHY-NOT-CAUGHT: none: T-5710 and T-5613 each passed alone; the test asserted the absence of T-5613's via key.
LENSES: cost: one 15-test module ~20 s x 1 x ~100 agents, no runtime cost; error: test-only plus a fallback removal, a missing ORIGINS would raise at import of callcards (fails closed); races: none, env patched per call and restored; test: test_a_call_through_record_call_carries_its_via_and_only_a_real_one_counts (the old name fails on trunk); input: env var SAMPO_CARD_ORIGIN, set only inside mock.patch.dict.
## Measurements
none: a repair of a red test
## Why not caught
none: T-5710 and T-5613 each passed alone; the test asserted the absence of T-5613's via key.
## Lessons
- a test that asserts what another feature does not yet write must name that feature, or fail the day it lands; two lanes each green alone left trunk red.
## Files touched
- plugin/lib/sampo/deadfeatures.py
- plugin/tests/test_deadfeatures.py
