---
id: T-8204
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/lanes.py, plugin/tests/test_callcards.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-29T19:59:32Z
updated: 2026-12-01T06:58:17Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_callcards, python3 plugin/tests/run.py test_cards_at_prompt]
batched_in: T-8268
---
# FEATURE: card help is measured on real lanes: a fixed 1-in-5 holdout of builder briefs ships without the card line (callcards.py:2098), the outline and callers sections (lanes.py:6202) and stack-card injection, and sampo cost --by-cards compares tokens, turns, first-pass rate and review rounds per arm
## Raw request
> CONTEXT: the user 2026-11-29 asked how much calling cards have been used and how much they helped. Measured: 43 callcard calls ever (25 lead cli, 0 builder, harness, mcp or smith), none since 2026-11-27; stack cards 640 injections, 6 of 1,227 fired in 7 days; three local-model benches all not proven (T-3160 1/10 vs 0/10, T-3181 3/30 vs 4/30, T-4838 11/30 vs 10/30, tokens up on 5 of 7 repos). Builders get card output preloaded in the brief (T-5605 card line, T-5682 outline and callers), which has never been measured. cost.py _by_effort (:2585) is the per-arm template: per_lane tokens, outcomes._first_finish, lanes.rounds_all. NEVER: hold out a SECURITY, urgent or pipeline-fix lane; NEVER run a Claude bench or exam: real lanes only. The holdout stops itself once each arm has 40 landed lanes, and the report gives a sign-test p.
## Interpretation
Reading 1 (chosen): a live holdout. A stable sha256 of the task id picks each lane's arm, and 1 in 5 lanes is held out: their builder briefs drop the card section (lanes.py:7179 card_section), the outline and callers sections (lanes.py:7961 parts += outline_lines(...) + callers_lines(...)) and the stack-card injection. The arm is written to a lane_cards event beside the existing lane_effort event (lanes.py:8076). sampo cost --by-cards reads both arms, using cost.py:2696 _by_effort's sources and callcards.py:2066 sign_test for the exact sign test p, and the holdout turns itself off once each arm has 40 landed lanes. Reading 2 (ruled out): an offline read of the existing ledger with no holdout. It is ruled out because the criteria need a held-out brief with no card sections, which only a live assignment produces, and no ledger event today records an arm (lane_effort at lanes.py:8076 carries role, effort, base and class only).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane's arm is chosen by a sha256 of its task id (1 in 5 held out, none for SECURITY, urgent or pipeline-fix lanes), recorded in a lane_cards event, and a held-out brief has no card line, outline or callers section — verify with `python3 plugin/tests/run.py test_lanes -k card_holdout`
- [ ] sampo cost --by-cards --json on a seeded ledger of 10 lanes with 2 held out gives per arm: launched, landed, median tokens, median turns, first-pass rate, review rounds and a sign-test p; with 40 landed per arm the holdout turns itself off — verify with `python3 plugin/tests/run.py test_cost -k by_cards`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: copy the per-arm pattern of cost.py:2696 _by_effort (per_lane tokens, outcomes.py:1317 _first_finish, lanes.py:5833 rounds_all) and take the exact sign test from callcards.py:2066 sign_test; likely outcome: a small adapter is needed for median turns, which those helpers do not return. Option 2: do less: report median tokens and landed counts per arm, with no sign test and no 40-landed stop; likely outcome: criterion 2 stays red, because the sign test p and the stop are required. Option 3: a new stats module with its own ledger reader; fails if: it duplicates the outcome logic and the two arms are judged differently. Choice 1 (70%): the sources cost.py already shares with _by_effort measure both arms the same way, and the adapter for turns is small. The hash must be sha256 of the task id, because Python's built-in hash() changes per process and would reshuffle the arms.
## Risks and rollback
The holdout gives 1 lane in 5 a brief without the card section, so if card help is real those lanes cost more tokens and turns; the 40-landed-per-arm stop caps that cost. SECURITY, urgent and pipeline-fix lanes are never held out, so the safety paths are unchanged. The arm is a pure function of the task id, so a rerun assigns the same arm and the sign test is not skewed by reruns. Undo: set the holdout share to zero, or revert the batch commit; the lane_cards event is additive. Pipeline-fix has no field today, so the plan adds one predicate over the task scope (lanes.py, runner, pilot, land modules) and names it in the test.
## Execution prompt
## Steps
1. [ ] Red first: seeded ledger and brief fixtures for both criteria in plugin/tests/test_lanes.py (-k card_holdout) and plugin/tests/test_cost.py (-k by_cards); run each with its -k and confirm it fails.  <- CURRENT
2. [ ] Hash-chosen arm in plugin/lib/sampo/lanes.py: sha256 of the task id, 1 in 5 held out, the SECURITY, urgent and pipeline-fix exclusions, the lane_cards event beside lane_effort (lanes.py:8076), the held-out brief without card_section (lanes.py:7179), the outline and callers (lanes.py:7961) and the stack-card injection, and the 40-landed-per-arm stop; green for -k card_holdout.
3. [ ] sampo cost --by-cards in plugin/lib/sampo/cost.py beside _by_effort (cost.py:2696), with the sign test from callcards.py:2066 and the arm read from lane_cards; green for -k by_cards; add one docs line for the flag.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T19:59:32Z created
- 2026-11-29T20:39:02Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:26Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T21:11:42Z planning pass: scope plugin/lib/sampo/callcards.py, plugin/lib/sampo/lanes.py, plugin/tests/test_callcards.py
- 2026-11-29T23:24:55Z batched into T-8268
- 2026-12-01T06:58:16Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_cost.py']
- 2026-12-01T06:58:17Z steer: scope widened to cost.py and test_cost.py: criterion 2 (sampo cost --by-cards) and the plan's Option 1 (cost.py _by_effort pattern) edit them
## Follow-ups captured
