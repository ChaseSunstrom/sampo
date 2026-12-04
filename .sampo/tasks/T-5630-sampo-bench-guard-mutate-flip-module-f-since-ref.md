---
id: T-5630
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:34Z
batched_in: T-6816
---
# `sampo bench guard --mutate --flip --module F --since REF` flips only the lines changed…
## Raw request
> FEATURE: `sampo bench guard --mutate --flip --module F --since REF` flips only the lines changed since REF and lists surviving mutants in at most 15 lines
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: modmutate.py:49 mutants flips every comparison, boolean and int constant of every function of a module (run via replay.py:259 _cmd_flip_module), so cost grows with the module; flake rerun (prove.py:353) and slowest classes (tests/run.py:3132) already exist (canary _flaky, mutants, slowest found). Lead effect: the edge audit reads at most 15 lines of survivors on the lines it changed, instead of writing tests blind or reading a whole mutation report.
> DONE-WHEN: with a two-function fixture module and a diff touching one function, only that function's flips run and each survivor prints as file:line plus the flip :: python3 plugin/tests/run.py test_modmutate -k since
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:34Z batched into T-6816
## Follow-ups captured
