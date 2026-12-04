---
id: T-10163
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T18:18:30Z
updated: 2026-12-03T18:47:46Z
asked: derived
rival_at: 2026-12-03T18:47:17Z
rival_split: true
---
# Outcome target regressed: rework_rounds 3.87 review rounds per landed lane, 14 days vs…
## Raw request
> Outcome target regressed: rework_rounds 3.87 review rounds per landed lane, 14 days vs target 1.5
## Interpretation
Reading 1 (chosen): the rework_rounds target (1.5 review rounds per landed lane, 14 days) reads 3.86 and has been filed as regressed eight times (T-6068, T-6286, T-6550, T-7011, T-7731, T-8129, T-8982, T-10163) with no lasting move, so the work is to cut the real number of paid review rounds per lane, with the cause measured first. The ledger's last 14 days: 564 pilot rounds ended in 'changes needed'; the intent lens named in 476 of them, adversary 394, edge 316, operator 207, maintainer 194. Accepted lanes are 166 at 2 rounds against 91 at 1 round. The first-review clean rate is 9% this week against 21% the week before even though the advisory pre-return checklist (T-8561, lanes.checklist_section) is already in every brief: it exists and is used but is not effective. The intent findings are mostly mechanical: an empty or out-of-scope diff, a request or batch member the diff never touches, a measurement the request asks for that the NUMBERS line says was not run, a missing CHANGELOG line. Reading 2 (ruled out): raise the target or change the reader in targets.py so the number looks better, because that hides the regression and moves no cost; also ruled out: yet another advisory checklist line, because the checklist is in place and the clean rate fell.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a new module firstround.py checks a lane before its first paid review and names each failure (empty diff or no file in scope touched; a CHANGELOG-worthy plugin/lib change with no CHANGELOG.md hunk; a request or criterion that asks for a measurement (before/after, measure, timing) while the NUMBERS line is empty or says none; a batch member id named nowhere in the commits, CHANGELOG or diff), and passes a clean lane — verify with `python3 plugin/tests/run.py test_firstround`
- [ ] the pilot runs it before the first review round of a lane, hands a failing lane back to the builder with the failures as the fix message and runs no reviewer, and logs a precheck_bounced event with the task and the failed check names — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k FirstRoundBounce`
- [ ] the rework_rounds target prints how many lanes were bounced before review in the same 14 days, so a drop in rounds from bounces is visible and not hidden — verify with `python3 plugin/tests/run.py test_targets -k ReworkBounced`
- [ ] a replay over the real ledger of the last 14 days (the builder records it on the NUMBERS line) shows how many of the intent changes-needed rounds the four checks would have caught and how many clean lanes they would have wrongly bounced, with the wrong bounces at zero in the sample — verify with `python3 plugin/tests/run.py test_firstround -k Replay`
## Non-goals
## Approach (options → choice → why)
Option 1: add a mechanical, no-model first-round gate (new module plugin/lib/sampo/firstround.py, one call from lanepilot.pilot before the first paid review) that refuses to spend a five-lens review on a diff that fails the cheap intent checks and hands the failures straight back to the builder through the existing hand-back path; each bounce is logged as a precheck_bounced ledger event and the targets note counts bounces so the rework number cannot fall by hiding rounds. likely outcome: the intent-class first-round failures that are mechanical stop costing a review (about five lens runs each) and the builder fixes them in one cheap round. Option 2: use-what-exists: tighten the T-8561 checklist wording and add more classes. likely outcome: no change, since the checklist is already in every brief and the clean rate fell from 21% to 9% with it present. Option 3: do-less: close T-10163 as covered by the active T-8420 (delta-only re-review, pre-checks) and T-8349. fails if: T-8420 is a lane that has been in changes-needed for days and its pre-checks target the diff shape for re-review, not the first-round intent misses, so the metric stays at 3.8 after it lands. Option 4: make the intent lens itself cheaper or run it first and alone, stopping on its failure. fails if: it still pays one model review per bounce and the mechanical misses (empty diff, no CHANGELOG, no NUMBERS) get paid for anyway. Choice 1 (60%): the failures that dominate are checkable from the diff, the brief and the commit trailers in milliseconds; it is the only option that removes paid rounds rather than relabelling them, and it lives in a new module so it does not collide with T-8420's edits to lanepilot.py, cost.py and objections.py.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read lanepilot.pilot up to the first review (the gate, _stamped, plan_for), lanes._hand_back and lanes.lane_numbers, and write the red tests first in plugin/tests/test_firstround.py: one per check, one clean lane that passes, one lane that fails two checks and names both  <- CURRENT
2. [ ] Write plugin/lib/sampo/firstround.py with a single function that takes the project, brief, lane and base and returns the list of failed check names with one fix line each, no model call and no network, reading only the brief, git and the commit trailers
3. [ ] Call it from lanepilot.pilot once, before the first paid review of a tip that has no prior round; on failures hand the lane back through the existing hand-back path with the fix lines, log precheck_bounced, and skip the reviewers; keep the added lines to a call and an early return so T-8420's edits to the same file merge cleanly
4. [ ] Add the bounced count to the rework_rounds reader's note in targets.py and the unit text, with a test in test_targets.py; do not change the target or how rounds are counted
5. [ ] Replay the four checks over the last 14 days of ledger and landed lanes, put the caught and wrongly-bounced counts on the NUMBERS line, and drop any check that bounces a lane the reviewers later called clean; add a CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_firstround` → ✗ exit 1 · run.py: no test matches test_firstround [ran] [world c30dcdb9a4] (2026-12-03T18:47:46Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k FirstRoundBounce` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k FirstRoundBounce [ran] [world c30dcdb9a4] (2026-12-03T18:47:46Z)
- (ac 3) `python3 plugin/tests/run.py test_targets -k ReworkBounced` → ✗ exit 1 · run.py: no test matches test_targets with -k ReworkBounced [ran] [world c30dcdb9a4] (2026-12-03T18:47:46Z)
- (ac 4) `python3 plugin/tests/run.py test_firstround -k Replay` → ✗ exit 1 · run.py: no test matches test_firstround with -k Replay [ran] [world c30dcdb9a4] (2026-12-03T18:47:46Z)
## Log
- 2026-12-02T18:18:30Z created
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `rework_rounds` is a SLO for landed lanes; the current 14-day value 3.87 exceeds target 1.5 and needs correction or reduction. Turns on `plugin/lib/sampo/lanes.py` for landed-lane status, `plugin/lib/sampo/hooks.py` for review/rework events, and `plugin/lib/fmcli.py` for `fm doctor` repo…
- It asks to change the lane workflow so fewer review rounds are required before landing. Turns on `plugin/lib/fmguard.py` gate decisions and `plugin/lib/sampo/lanes.py` transition rules.
- It asks to reconstruct the 14-day per-lane metric from existing task/event records. Turns on `.sampo/tasks/` records and `fm replay`/`plugin/lib/sampo/core.py` aggregation.
- It asks to make the target a checked regression in the hook/round-trip test suite. Turns on `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, and `python3 -m pytest -q`.
Approaches:
- Add an explicit `rework_rounds` count to lane records in `plugin/lib/sampo/lanes.py`, increment it only on review-state transitions emitted by `plugin/lib/sampo/hooks.py`, aggregate in `plugin/lib/sampo/core.py`, and verify with `python3 plugin/tests/e2e/roundtrip.py`.
- Build a replay-based reporter in `plugin/lib/sampo/cli.py` or `plugin/lib/sampo/core.py` that reads `fm replay` output and `.sampo/tasks/` records, buckets by landed lane, and prints `rework_rounds` for a 14-day window; assert it with `python3 plugin/tests/run.py`.
- Modify the review guard in `plugin/lib/fmguard.py` so one approved review round can land a lane, changing `plugin/lib/sampo/lanes.py` transitions to record fewer rework rounds; validate with `python3 plugin/tests/bench_hooks.py --runs 20`.
- Add a 14-day fixture with known review rounds and a `rework_rounds <= 1.5` assertion in `plugin/tests/e2e/roundtrip.py` or `python3 -m pytest -q`, keeping event shape valid through `python3 -I plugin/lib/sampo/workflowlint.py`.
Failure modes:
- Counting every callback in `plugin/lib/sampo/hooks.py` as a round instead of a distinct review transition makes `rework_rounds` in `plugin/lib/sampo/core.py` inflate.
- Denominator uses all lanes or interrupted lanes in `plugin/lib/sampo/lanes.py` instead of landed lanes, so 3.87 is an artifact of missing `landed` status.
- The 14-day window in `plugin/lib/sampo/cli.py` or `plugin/lib/sampo/core.py` uses wall-clock dates rather than lane created/landed timestamps, misaligning the target 1.5.
- `plugin/lib/fmguard.py` suppresses or rewrites rework events so `plugin/lib/sampo/hooks.py` emits fewer rounds, making the SLO green while actual review loops in `plugin/tests/e2e/roundtrip.py` remain.
## Dissent
- [x] rival reading: Likeliest: `rework_rounds` is a SLO for landed lanes; the current 14-day value 3.87 exceeds target 1.5 and needs correction or reduction. Turns on `plugin/lib/sampo/lanes.py` for landed-lane status, `plugin/lib/sampo/hooks.py` for review/rework events, and `plugin/lib/fmcli.py` for `fm doctor` repo… — answered: rejected: the metric reader already counts rounds correctly (outcomes.review_rounds, T-5972), so a new count or a rule that lets one approved round land a lane would hide rework, not cut it; the plan…
- [x] rival reading: It asks to change the lane workflow so fewer review rounds are required before landing. Turns on `plugin/lib/fmguard.py` gate decisions and `plugin/lib/sampo/lanes.py` transition rules. — answered: rejected: the metric reader already counts rounds correctly (outcomes.review_rounds, T-5972), so a new count or a rule that lets one approved round land a lane would hide rework, not cut it; the plan…
- [x] rival reading: It asks to make the target a checked regression in the hook/round-trip test suite. Turns on `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, and `python3 -m pytest -q`. — answered: rejected: a fixture asserting rework_rounds <= 1.5 would pass on made-up data or go red on real data without moving it; the live target already reads the ledger and prints the number (sampo targets),…
- [x] rival approach: Add an explicit `rework_rounds` count to lane records in `plugin/lib/sampo/lanes.py`, increment it only on review-state transitions emitted by `plugin/lib/sampo/hooks.py`, aggregate in `plugin/lib/sampo/core.py`, and verify with `python3 plugin/tests/e2e/roundtrip.py`. — answered: rejected: the metric reader already counts rounds correctly (outcomes.review_rounds, T-5972), so a new count or a rule that lets one approved round land a lane would hide rework, not cut it; the plan…
- [x] rival approach: Build a replay-based reporter in `plugin/lib/sampo/cli.py` or `plugin/lib/sampo/core.py` that reads `fm replay` output and `.sampo/tasks/` records, buckets by landed lane, and prints `rework_rounds` for a 14-day window; assert it with `python3 plugin/tests/run.py`. — answered: adopted: in part. The replay over the real ledger becomes the plan's fourth criterion (Replay test and NUMBERS line), but the reporter lives in the new firstround module and the existing targets read…
- [x] rival approach: Modify the review guard in `plugin/lib/fmguard.py` so one approved review round can land a lane, changing `plugin/lib/sampo/lanes.py` transitions to record fewer rework rounds; validate with `python3 plugin/tests/bench_hooks.py --runs 20`. — answered: rejected: the metric reader already counts rounds correctly (outcomes.review_rounds, T-5972), so a new count or a rule that lets one approved round land a lane would hide rework, not cut it; the plan…
- [x] rival approach: Add a 14-day fixture with known review rounds and a `rework_rounds <= 1.5` assertion in `plugin/tests/e2e/roundtrip.py` or `python3 -m pytest -q`, keeping event shape valid through `python3 -I plugin/lib/sampo/workflowlint.py`. — answered: rejected: a fixture asserting rework_rounds <= 1.5 would pass on made-up data or go red on real data without moving it; the live target already reads the ledger and prints the number (sampo targets),…
