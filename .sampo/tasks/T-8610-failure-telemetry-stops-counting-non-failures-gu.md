---
id: T-8610
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-04T01:01:11Z
asked: verbatim
inferred_deps: [T-5731, T-6807, T-8308, T-8566]
builder: 2026-12-04T01:01:11Z
builder_model: haiku
---
# Failure telemetry stops counting non-failures: guard self-probes, argparse usage…
## Raw request
## Interpretation
Reading 1 (chosen): the failure ledger counts three things that are not failures: the guard's own probe refusals (session pilot-guard-probe still log a guard_block event in hooks.py PreToolUse even though core.log_turn_waste already skips them), argparse usage errors (cli.py ArgumentParser.error logs a refused_command turn_waste row for a mistyped flag), and fix-round cache misses; give probes and usage errors their own event kind or cause, and make the failure readers (cost.turn_waste, find --rank inputs, board and risk guard counts) read only real failures. Reading 2 (ruled out): only filter the readers, because the rows would still be written and every future reader would have to know to skip them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] probes and usage refusals log under their own kind: a guard self-probe logs no guard_block event and no turn_waste row — verify with `python3 plugin/tests/run.py test_turns_lost -k ProbeLogsOwnKind`
- [ ] probes and usage refusals log under their own kind: an argparse usage error logs a usage_error row that the waste rank, status and misses leave out — verify with `python3 plugin/tests/run.py test_turns_lost -k UsageErrorOwnCause`
- [ ] the board, risk and cost guard counts read only real guard_block rows, and a fix-round cache miss is not counted as a duplicate review — verify with `python3 plugin/tests/run.py test_cost -k RealFailuresOnly`
- [ ] the pilot guard probe still gets its refusal answer — verify with `python3 plugin/tests/run.py test_pilotsig`
## Non-goals
## Approach (options → choice → why)
Option 1: log the probe's guard_block under a new kind guard_probe and argparse usage errors under a new turn_waste cause usage_error that the waste rank excludes; likely outcome: every reader of guard_block and turn_waste is clean without per-reader filters. Option 2: use-what-exists: extend the T-8414 session check in core.log_turn_waste to the guard_block path and mark usage rows with the existing gap field; likely outcome: fixes the probe but leaves usage errors counted and needs string matching in readers. Option 3: do-less: filter only in cost.py learned() and recall.py digests (the T-10423 plan); fails if board.py, risk.py or flowreport.py still count the probe rows. Option 4: delete probe logging entirely; fails if the probe's own refusal is needed as the evidence that the guard answered. Choice 1 (75%): a distinct kind is the only way no reader can count them by accident; keep scope off T-10423's deny-helper work (it logs more deny sites, this one stops counting non-failures) and rebase if it lands first.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the red tests first: ProbeLogsOwnKind and UsageErrorOwnCause in test_turns_lost, RealFailuresOnly in test_cost  <- CURRENT
2. [ ] In hooks.py log the probe session's refusal as kind guard_probe, and in core.TURN_WASTE_CAUSES add usage_error for argparse errors (cli.py error path), excluded from the waste rank and misses counters
3. [ ] Point board.py, risk.py, cost.py, flowreport.py and the fix-round cache-miss accounting at real failures only; run test_turns_lost test_cost test_hooks test_pilotsig
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_turns_lost -k ProbeLogsOwnKind` → ✗ exit 1 · run.py: no test matches test_turns_lost with -k ProbeLogsOwnKind [ran] [world c30dcdb9a4] (2026-12-03T19:14:12Z)
- (ac 2) `python3 plugin/tests/run.py test_turns_lost -k UsageErrorOwnCause` → ✗ exit 1 · run.py: no test matches test_turns_lost with -k UsageErrorOwnCause [ran] [world c30dcdb9a4] (2026-12-03T19:14:12Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k RealFailuresOnly` → ✗ exit 1 · run.py: no test matches test_cost with -k RealFailuresOnly [ran] [world c30dcdb9a4] (2026-12-03T19:14:12Z)
- (ac 1) `python3 plugin/tests/run.py test_turns_lost -k ProbeLogsOwnKind` → ✗ exit 1 · run.py: no test matches test_turns_lost with -k ProbeLogsOwnKind [ran] [world c30dcdb9a4] (2026-12-04T01:00:55Z)
- (ac 2) `python3 plugin/tests/run.py test_turns_lost -k UsageErrorOwnCause` → ✗ exit 1 · run.py: no test matches test_turns_lost with -k UsageErrorOwnCause [ran] [world c30dcdb9a4] (2026-12-04T01:00:55Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k RealFailuresOnly` → ✗ exit 1 · run.py: no test matches test_cost with -k RealFailuresOnly [ran] [world c30dcdb9a4] (2026-12-04T01:00:55Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-12-04T01:01:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8610.builder.md
## Follow-ups captured
