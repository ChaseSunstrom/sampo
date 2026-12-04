---
id: T-9004
type: FIX
tier: S
status: active
priority: normal
scope: [site/genesis/gen-1/mission-genesis.md]
depends_on: []
source: user
created: 2026-11-30T19:01:45Z
updated: 2026-12-01T01:27:01Z
asked: derived
plan_verify: [python3 -m unittest plugin.tests.test_genesis, python3 plugin/tests/run.py test_genesis]
lane: ~/.claude/foreman.lanes/T-2182
lane_branch: foreman/T-2182
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T19:02:49Z
plan0_scope: [site/genesis/gen-1/mission-genesis.md]
lane_started: 2026-11-30T19:04:51Z
pilot_for: tip:237e4a3f0950ed295baacabb631e3ed56caff4e1
review_tree: 8bfb7e66e132
deferred_to: T-9036
deferred_tree: 8bfb7e66e132
reviewed_tip: 2c730c532da1eba242d373987a63c902e365c916
ptier: trivial
ptier_why: docs only
accepted_tip: 2c730c532da1eba242d373987a63c902e365c916
accepted_at: 1796068564.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:237e4a3f0950ed295baacabb631e3ed56caff4e1
pilot_done_tip: 237e4a3f0950ed295baacabb631e3ed56caff4e1
pilot_done_at: 2026-11-30T19:56:05Z
lane_stop: merged 2026-12-01T01:27:01Z
---
# FIX: lane gen-1 mission-genesis.md is not the revised draft (T-2182 review)
## Raw request
> FIX: lane gen-1 mission-genesis.md is not the revised draft (T-2182 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] gen-1 mission-genesis.md matches the revised draft — verify with `diff -q .sampo/research/draft-mission-genesis-gen1.md site/genesis/gen-1/mission-genesis.md`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] copy the revised draft's two differing paragraphs into site/genesis/gen-1/mission-genesis.md  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bcf21f3cb062] (2026-11-30T19:52:59Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bcf21f3cb062] (2026-11-30T19:53:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8bfb7e66e132] (2026-11-30T19:55:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8bfb7e66e132] (2026-11-30T19:55:50Z)
- (audit intent) `fm audit run (findings deferred to T-9036)` → ok [tree 8bfb7e66e132] (2026-11-30T19:55:51Z)
## Log
- 2026-11-30T19:01:45Z created
- 2026-11-30T19:02:12Z planning pass: scope site/genesis/gen-1/mission-genesis.md
- 2026-11-30T19:02:13Z focused
- 2026-11-30T19:02:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T19:03:54Z focused
- 2026-11-30T19:04:20Z focused
- 2026-12-01T01:27:01Z merged foreman/T-2182 in merge train
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2182 [FEATURE M, done, 1 steps] File gen-1/mission-exam.md and mission-genesis.md through the cold read: 16 rounds each… — lesson: fm genesis put runs a cold read per …
- T-6596 [FEATURE S, done, 2 steps] Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to… — lesson: Stack cards: write the 16 files dir…
- T-3971 [FEATURE M, blocked, 4 steps] Uplift stage per Rune generation: local-model bench, frontier gap per generation, tower page Uplift section — lesson: A stage that c…
- decision 2026-10-31: [revisited: Standing rule from gen 2 on: one Mission per generation is a moonshot] [cites: the user's steer 2026-10-30 (fifth): moonshot Mission fro…
- likely tests for the scope: plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_docs.py, plugin/tests/test_doctor.py, plug…
