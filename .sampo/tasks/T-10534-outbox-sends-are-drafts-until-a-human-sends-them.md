---
id: T-10534
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/outbox.py, plugin/tests/test_connectors_outbox.py]
depends_on: [T-10531]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c6
big_sig: 54566e13
harness_plan: big
---
# Outbox: sends are drafts until a human sends them
## Raw request
> Child c6 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Outbox: sends are drafts until a human sends them
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- interface: outbox (outbox.py): a send action in draft mode is stored as a draft; a human sends or discards it with sampo connect outbox; only then does the service see it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a send action in draft mode lands in the outbox and nothing reaches the fake service; sampo connect outbox list shows it, send delivers it once, discard drops it, and a send action set to auto delivers at once — verify with `python3 plugin/tests/run.py test_connectors_outbox`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: draft held, list, send once and not twice, discard, auto mode, a draft edited before sending  <- CURRENT
2. [ ] write outbox.py (store under the project state dir, hook for the gateway's send path, the outbox subcommands)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
