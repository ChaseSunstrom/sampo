---
id: T-10056
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T14:23:26Z
updated: 2026-12-03T18:42:46Z
asked: derived
---
# Turns lost to refused_command behind 27 sampo verbs, most lane: 944 in a day
## Raw request
> Turns lost to refused_command behind 27 sampo verbs, most lane: 944 in a day
## Interpretation
Reading 1 (chosen): the 944-a-day refused_command rows behind `lane` are mostly two avoidable classes, not the true gates. (a) The lane brief's batch-hold refusals (finished lanes wait unmerged, builders still working, host loaded, land backlog, usage cutoff; all marked err.batch by _batch_refusal) are the system saying wait: a caller cannot avoid them by typing better, yet main() ledgers each as a lost turn (about 270 of the last 1500 lane rows). (b) `sampo lane show ID` and `sampo lane status` are guessed verbs (about 53 rows: argparse 'invalid choice' on the lane action) that cost a turn each although `lane list` answers them; ALIASES already run `lane ls` as `lane list`. Reading 2 (ruled out): change the ledger grouping or the cost --turns report so lane stops ranking first; that hides the cause and the lead loses nothing it could use. Reading 3 (ruled out): loosen the accept gates ('the close would refuse this lane', 'no passing affected run at its tip', 416 plus 143 rows); those are true refusals with their own Next line, each a separate capture, and T-8310 already holds the lane-verbs member T-7367. T-8842 owns the check/ambient and test_docs pollution causes; no file overlap beyond cli.py's alias table and main().
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane brief refused by a batch hold (err.batch: the unmerged cap, the builder cap, host strain) writes no refused_command row, while a non-batch PolicyError still writes one — verify with `python3 plugin/tests/run.py test_cost -k batch_hold_costs_no_turn`
- [ ] `sampo lane show T-N` and `sampo lane status` run as `lane list` (one quiet note says so) instead of an argparse invalid-choice refusal — verify with `python3 plugin/tests/run.py test_gate_friction -k lane_show_status_alias`
- [ ] the existing turn-waste ledger behaviour is unchanged for true refusals, and `lane ls` still maps to `lane list` — verify with `python3 plugin/tests/run.py test_cost -k turn_waste`
## Non-goals
## Approach (options → choice → why)
Option 1: add a `wait` attribute to PolicyError (default False), set it in lanes._batch_refusal, skip _turn_lost in main() when the refusal is a wait, and add ALIASES for (lane, show) and (lane, status) to run as `lane list`; likely outcome: the backpressure rows and the guessed-verb rows stop being written, true refusals still ledger, tests red first for each. Option 2: use-what-exists: reuse the existing err.batch flag as the skip condition (no new attribute) and the existing ALIASES table with the T-1180 quiet note, plus cli.silent_refusals for nothing new; this is Option 1 without the new attribute; likely outcome: the same result with the least code, but couples ledgering to the batch flag, which is acceptable since every batch hold is by definition a wait. Option 3: do-less: only add the two aliases; fails if: the 270 wait rows (the larger class) keep ranking lane first. Option 4: make the night workflow and `lane brief --ready` not call brief while the backlog is full; fails if: callers outside the repo (workflow scripts, builders) keep calling and the refusal rows still land, and it fixes no ledger rule. Choice 2 (75%): smallest change, reuses the flag the brief already sets and the alias table, a test red first for each class.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: test_cost test_batch_hold_costs_no_turn (call cli.main for a lane brief that raises a _batch_refusal PolicyError and count refused_command rows: none; a plain PolicyError: one) and test_gate_friction test_lane_show_status_alias (cli._alias(['lane','show','T-1']) and (['lane','status']) return lane list)  <- CURRENT
2. [ ] In plugin/lib/sampo/cli.py main(): skip _turn_lost for a PolicyError whose batch flag is set (a wait, still printed with its Next line and still logged as a gate event); add ALIASES entries (lane, show) and (lane, status) mapping to lane list (keep the lane status RENAMED_HINTS entry unless its test needs it removed)
3. [ ] Run test_cost -k turn_waste, test_gate_friction, test_lane_brief and test_cli_ergonomics in the foreground and read the result; one CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k batch_hold_costs_no_turn` → ✗ exit 1 · run.py: no test matches test_cost with -k batch_hold_costs_no_turn [ran] [world c30dcdb9a4] (2026-12-03T18:42:46Z)
- (ac 2) `python3 plugin/tests/run.py test_gate_friction -k lane_show_status_alias` → ✗ exit 1 · run.py: no test matches test_gate_friction with -k lane_show_status_alias [ran] [world c30dcdb9a4] (2026-12-03T18:42:46Z)
## Log
- 2026-12-02T14:23:26Z created
## Follow-ups captured
