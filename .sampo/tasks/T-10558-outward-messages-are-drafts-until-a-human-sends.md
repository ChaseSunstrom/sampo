---
id: T-10558
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitldraft.py, plugin/lib/fmhitldraft.py, plugin/lib/sampo/hitl.py, plugin/tests/test_hitl_draft.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: [T-10557]
source: user
created: 2026-12-03T19:07:06Z
updated: 2026-12-03T19:07:06Z
asked: derived
parent: T-10494
big_key: c7
big_sig: 0e57d927
harness_plan: big
---
# Outward messages are drafts until a human sends them
## Raw request
> Child c7 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): Outward messages are drafts until a human sends them
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] hitldraft.hold saves a message an agent would send (channel, recipient, body, task) as a draft and sends nothing, sampo gate drafts lists it, a human's send or an ask answered yes releases it through the registered fake connector exactly once, an edit before sending keeps the draft id, and outward=auto sends at once while outward=off drops it with a note — verify with `python3 plugin/tests/run.py test_hitl_draft`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a fake connector registered in hitlchan.REGISTRY that records what it was sent  <- CURRENT
2. [ ] hitldraft.py with hold, list, edit, send and drop; hitl.gate for the outward stage calls hold; its shim, MASTER.md bullet and docs/map entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:06Z created
## Follow-ups captured
