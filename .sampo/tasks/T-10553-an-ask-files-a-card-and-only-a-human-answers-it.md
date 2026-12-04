---
id: T-10553
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitl.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hitl_ask.py]
depends_on: [T-10552]
source: user
created: 2026-12-03T19:07:05Z
updated: 2026-12-03T19:07:05Z
asked: derived
parent: T-10494
big_key: c2
big_sig: 7ed5ab64
harness_plan: big
---
# An ask files a card and only a human answers it
## Raw request
> Child c2 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): An ask files a card and only a human answers it
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: guard categories and grants, and sampo ask raising a permission prompt that only the user's next typed prompt decides (plugin/lib/sampo/cli.py:6767 cmd_ask, plugin/lib/sampo/hooks.py:3020 pending_approvals, :6557 _grant, plugin/lib/sampo/grants.py); this stays the only way to grant a guard category and is never replaced: the stage table is a second, softer layer above it and the stricter of the two always wins (a stage set to auto never opens a guard door).
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] open_ask stores a card with stage, task, tool, redacted parameters, expiry and a token hash in meta pending_asks, sampo gate pending lists it, the user's next typed prompt at the terminal answers yes, no or always, a token-less answer from an agent session or a print-mode prompt is refused, a wrong token is refused and a right one is single-use, and no answer ever grants a guard category — verify with `python3 plugin/tests/run.py test_hitl_ask`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a fixture prompt hook call for the user's reply, one for a print-mode reply and one for a wrong token  <- CURRENT
2. [ ] hitl.open_ask, answer, pending and the redaction through core.redact; the prompt hook reads a reply to the oldest open terminal ask through the same consent reader pending_approvals uses (hooks.py:3020), as a separate list
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:05Z created
## Follow-ups captured
