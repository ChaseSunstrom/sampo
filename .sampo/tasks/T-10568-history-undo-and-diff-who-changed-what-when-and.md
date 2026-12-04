---
id: T-10568
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/knobs/history.py, plugin/tests/test_knobs_history.py]
depends_on: [T-10566]
source: user
created: 2026-12-03T19:07:51Z
updated: 2026-12-03T19:07:51Z
asked: derived
parent: T-10493
big_key: k6
big_sig: 9fb7bb9b
harness_plan: big
---
# History, undo and diff: who changed what, when, and put it back
## Raw request
> Child k6 of T-10493 (Granular configuration of everything: every stage, gate, model route, budget, cap,…): History, undo and diff: who changed what, when, and put it back
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10493's Design, the interfaces this child touches:
- none names its files: read T-10493's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] every set and unset has a history row (who, when, layer, key, old, new, why), config history lists them newest first, config undo restores the previous value through the same write path (a pinned or secret key is handled), and the log never holds a secret value — verify with `python3 plugin/tests/run.py test_knobs_history`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: three changes then undo twice, undo of a refused change, secret ref never logged in clear  <- CURRENT
2. [ ] write history.py over state/config/log.jsonl (read, undo) and add the history and undo subcommands to cli.COMMANDS
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:51Z created
## Follow-ups captured
