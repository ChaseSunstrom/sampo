---
id: T-8547
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T03:33:46Z
updated: 2026-12-03T06:07:17Z
asked: derived
base_note: 
lane_branch: foreman/T-6638
base: f01a412d9a98193436de7ad454e89c3fda537508
base_tree: 6d27a06c712fad75a39dbec36359aae63f159d10
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T03:34:58Z
plan0_scope: []
builder: 2026-12-03T06:07:17Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# FIX: T-5536 hand close after a merge train reuses the train's gate pass; failing-class cause and count fixes from review (T-6638)
## Raw request
> FIX: T-5536 hand close after a merge train reuses the train's gate pass; failing-class cause and count fixes from review (T-6638)
## Interpretation
Reading 1: CODE_TREE_SKIP already drops CHANGELOG.md from the code tree, so the T-5536 miss is elsewhere (the worktree tree key or the close's own writes) and the fix is there. Reading 2 (ruled out for now): the code tree does not skip the close's CHANGELOG, so the skip list must grow. Ruled out: the missing row is not a test gap, since the restored test runs red or green on its own.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5536: a hand close over the train's tree plus uncommitted CHANGELOG.md reuses the train pass — verify with `python3 plugin/tests/run.py test_hand_close_covered -k T5536`
## Non-goals
## Approach (options → choice → why)
1) Restore the T-5536 test from 78cad37d, run it, find the exact tree that differs. fails if: the close key still moves with CHANGELOG.md after the fix.
2) Key the train-pass reuse on the code tree only when the CHANGELOG-only difference is the whole gap. fails if: other docs the close writes also move the key.
3) Leave T-5536 unimplemented and record it. fails if: the criterion stays red.
4) use what exists: reuse c.code_tree and CODE_TREE_SKIP as they stand. likely outcome: the test shows which key still differs.
5) do less: fix only the review findings and defer T-5536. likely outcome: the T-5536 criterion stays unmet.
Choice 1 (85%): restore, measure, then fix the one differing key.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; past FIXes T-3265, T-3350, T-3364, T-3416, T-3506.
## Execution prompt
## Steps
1. [ ] restore the T-5536 test, make the close reuse the pass, fix the review findings  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hand_close_covered -k T5536` → ✗ exit 1 · run.py: no test matches test_hand_close_covered with -k T5536 [ran] [world c30dcdb9a4] (2026-12-03T06:06:56Z)
## Log
- 2026-11-30T03:33:46Z created
- 2026-11-30T03:34:58Z focused
- 2026-11-30T03:34:58Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T03:35:31Z focused
- 2026-12-03T06:04:57Z lane removed: ~/.claude/foreman.lanes/T-6638 (branch foreman/T-6638 kept: not merged)
- 2026-12-03T06:07:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8547.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- T-6670 [SECURITY L, done, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: A w…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–9 steps
