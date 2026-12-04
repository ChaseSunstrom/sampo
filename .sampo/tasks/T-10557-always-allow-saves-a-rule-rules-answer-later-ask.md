---
id: T-10557
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitlrules.py, plugin/lib/fmhitlrules.py, plugin/lib/sampo/hitl.py, plugin/tests/test_hitl_rules.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: [T-10556]
source: user
created: 2026-12-03T19:07:06Z
updated: 2026-12-03T19:07:06Z
asked: derived
parent: T-10494
big_key: c6
big_sig: 41778c54
harness_plan: big
---
# Always allow saves a rule; rules answer later asks
## Raw request
> Child c6 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): Always allow saves a rule; rules answer later asks
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an answer of always saves a plain rule from the card, hitlrules.match answers the same later ask allow without a human, a rule that says ask beats one that says allow, a twenty-first rule or one over 1,000 characters is refused, an organization rule may only tighten, and a rule never answers for a guard category — verify with `python3 plugin/tests/run.py test_hitl_rules`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests over a rule file fixture, one case per refusal  <- CURRENT
2. [ ] hitlrules.py with match, add, remove, list (sampo gate rules) and the cap; hitl.open_ask asks match first and records the rule id that answered; its shim, MASTER.md bullet and docs/map entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:06Z created
## Follow-ups captured
