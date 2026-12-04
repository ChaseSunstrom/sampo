---
id: T-6591
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/foresight.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py]
depends_on: []
source: genesis-anticipation
created: 2026-11-26T01:49:21Z
updated: 2026-11-28T12:42:58Z
asked: derived
batch: [T-2787, T-2793]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_ahead.py -q]
base: d4312c4c5a1a3e0128db6cc88dad9e9e254345bf
base_tree: c7d1eb19ba16fe921fcf4360f2f613d851ca6a56
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-28T12:41:39Z
plan0_scope: [plugin/lib/sampo/foresight.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py]
base_note: Calibration: this plan states Choice 60% where FEATURE M closes (911) held on the first finish 96% of the time: 36 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
paused_tree: c7d1eb19ba16fe921fcf4360f2f613d851ca6a56
---
# Batch: FEATURE: anticipation gap (#3): the use…; FEATURE: anticipation gap (#3): the use…
## Raw request
> T-2787: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed predictions: Sampo's look is Kirjokansi fused with Ilmarinen's forge: the Kirjokansi astrolabe is the logo and the frame (indigo sky, brass, the page read from the pole star to the horizon); the forge lives at the horizon as Ilmarinen's smithy and gives the Smith section and every 'running now' state its heat l… (nearest: take M-02 past its kill test and build its slice on one of Foreman's own modules, overlap 0.12)
> genesis-anticipation 4:86e68080e9
> (Filed at low priority: trigger genesis-anticipation has precision 0.00 over its last 7 closed captures; fm triggers shows the record.)
> T-2793: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed predictions: Sampo's look is one world fused from three directions, not parts of each: Kirjokansi (brass astrolabe, turning sky, engraved type), Ilmarinen's forge (heat as the 'running now' signal, fire, struck metal) and the living machine (blueprint linework, the Sampo exploded into its labelled modules and a… (nearest: take M-02 past its kill test and build its slice on one of Foreman's own modules, overlap 0.12)
> genesis-anticipation 4:2d356e36a6
> (Filed at low priority: trigger genesis-anticipation has precision 0.00 over its last 7 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1: do T-2787, T-2793 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6591. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-2787: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed… works — verify with `python3 plugin/tests/run.py test_anticipation_gap_steer`
- [ ] T-2793: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed… works — verify with `python3 plugin/tests/run.py test_anticipation_gap_three_directions`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the anticipation trigger and its sealed predictions already exist; add the user's steer as a labeled prediction input and check the trigger against it; likely outcome: the steer appears among the predictions for the next capture. 2. do less: record the two captures and their steer text, without changing the trigger; fails if: the trigger keeps precision 0.00 and nothing is learned. 3. do more: rebuild the anticipation trigger from the three directions the captures describe; fails if: the new design has no test data beyond these two captures. Choice 1 (60%): the existing path can take the steer directly, but the trigger's precision of 0.00 suggests the fault may be in the trigger, which is not yet read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/tests/test_concerns_seen.py.
## Execution prompt
## Steps
1. [ ] T-2787: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…  <- CURRENT
2. [ ] T-2793: FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:21Z created
- 2026-11-28T12:41:06Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:41:17Z planning pass: scope plugin/lib/sampo/foresight.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py
- 2026-11-28T12:41:37Z lane: ~/.claude/foreman.lanes/T-6591 on foreman/T-6591
- 2026-11-28T12:41:39Z focused
- 2026-11-28T12:41:39Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-28T12:41:50Z focused
- 2026-11-28T12:42:45Z blocked: Not a code task as briefed: both criteria name tests that exist nowhere in the repo (test_anticipation_gap_steer, test_anticipation_gap_three_directions; grep finds no match), and the two members (T-2787, T-2793) are genesis-anticipation gap captures. By design (T-2863, rune.score_steer / genesis tests) a gap is input to the next generation's prediction, deferred until gen-5 seals; gen-5 is not seeded, so the steer is already waiting for its consumer. The scope (foresight.py, ahead.py, test_ahead.py) is the sampo ahead/foresight path, not the gap path (rune.py). Writing tests named to pass would verify nothing; the 'three directions' text is a UI design steer, not a defect in the anticipation trigger. No edits made in this lane.
- 2026-11-28T12:42:58Z lane removed: ~/.claude/foreman.lanes/T-6591
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2806 [FEATURE M, deferred, 0 steps] FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…
- decision 2026-11-03: [outward] [cites: user steer 2026-11-03: picked 1 Kirjokansi, then 'I like both 1 and 2'] Sampo's look is Kirjokansi fused with Ilmarinen's forge: t…
- decision 2026-11-03: [outward] [revisited: Kirjokansi fused with Ilmarinen's forge] [cites: user steer 2026-11-03: super improve the fuse completely, combined/animated l…
- T-2823 [FEATURE M, deferred, 0 steps] FEATURE: anticipation gap (#3): the user's steer wasn't among gen-4's sealed…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ahead.py, plugin/tests/test_foresight.py
