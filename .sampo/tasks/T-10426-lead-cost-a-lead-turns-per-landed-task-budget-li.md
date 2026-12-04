---
id: T-10426
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:42Z
updated: 2026-12-03T15:39:14Z
asked: derived
---
# Lead cost: a lead turns-per-landed-task budget line and one-call macro verbs (task state + next action + evidence)
## Raw request
> Lead cost: a lead turns-per-landed-task budget line and one-call macro verbs (task state + next action + evidence)
## Interpretation
Reading 1 (chosen): cut the lead's per-task turn count by surfacing the measured lead turns per landed lane (lanes.landing already computes it) in sampo budget and the Next hint, widening sampo pulse to the run loop, land loop and pilots so the lead polls once, and adding one macro call that returns a task's brief, next action and evidence. Reading 2 (ruled out): deny or hide the tools the lead uses (ReportFindings, ListAgents) or rebuild compaction, because the spec says not to deny used tools and the compaction saving is small (T-10177 already moved the window).
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo budget prints a lead line (lead turns per landed lane, with the poll-only share of lead turns) and the Next hint carries it — verify with `python3 plugin/tests/run.py test_budget -k LeadTurns`
- [ ] sampo pulse also covers the run loop, the land loop and the lane pilots in one screen — verify with `python3 plugin/tests/run.py test_pulse -k LoopsPilots`
- [ ] one call returns a task's brief, its next action and its evidence state (sampo task show --next) — verify with `python3 plugin/tests/run.py test_cli -k ShowNext`
## Non-goals
## Approach (options → choice → why)
Option 1: add lead_line in budget.py reading lanes.landing plus the ledger's poll-only share, print it in cmd_budget and the Next hint; extend pulse.py with loop and pilot rows; add task show --next. likely outcome: the lead sees its own turn cost each turn and polls less, about 5% fewer lead turns. Option 2: use-what-exists: only point the rules text at the existing pulse and task show --full. likely outcome: some effect but no measurement and no hint, as T-5591 pulse went unused since 11-22. Option 3: do-less: budget line only. fails if: the lead keeps polling with task show because nothing replaces it. Option 4: a new top-level macro verb and a PreToolUse rewrite of repeated reads. fails if: the hook path gets slower and rewrites surprise the lead. Choice 1 (75%): measured line plus the two folds reuse landing and pulse, small, testable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] budget.py: lead_line() from lanes.landing turns_per_lane plus the poll-only turn share; print it in sampo budget and add it to the Next hint in hooks.py, with test_budget LeadTurns  <- CURRENT
2. [ ] pulse.py: add the run loop, land loop and pilots rows to the snapshot, digest and text (under 40 lines), with test_pulse LoopsPilots
3. [ ] task show --next: brief plus sampo next action plus evidence state in one call, with test_cli ShowNext; rules text steers the lead to pulse and the macro, and artifacts are published from a subagent
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_budget -k LeadTurns` → ✗ exit 1 · run.py: no test matches test_budget with -k LeadTurns [ran] [world c30dcdb9a4] (2026-12-03T15:39:14Z)
- (ac 2) `python3 plugin/tests/run.py test_pulse -k LoopsPilots` → ✗ exit 1 · run.py: no test matches test_pulse with -k LoopsPilots [ran] [world c30dcdb9a4] (2026-12-03T15:39:14Z)
- (ac 3) `python3 plugin/tests/run.py test_cli -k ShowNext` → ✗ exit 1 · run.py: no test matches test_cli with -k ShowNext [ran] [world c30dcdb9a4] (2026-12-03T15:39:14Z)
## Log
- 2026-12-03T15:38:42Z created
## Follow-ups captured
