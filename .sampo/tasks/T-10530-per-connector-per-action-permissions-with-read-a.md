---
id: T-10530
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/connectors/perms.py, plugin/tests/test_connectors_perms.py]
depends_on: [T-10529]
source: user
created: 2026-12-03T19:06:49Z
updated: 2026-12-03T19:06:49Z
asked: derived
parent: T-10492
big_key: c2
big_sig: d03db7f6
harness_plan: big
---
# Per-connector, per-action permissions with read and act split
## Raw request
> Child c2 of T-10492 (Integrations with many services through one connector layer (chat and messaging, email,…): Per-connector, per-action permissions with read and act split
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10492's Design, the interfaces this child touches:
- none names its files: read T-10492's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] allowed() answers allow, ask or deny per connector, action and actor; deny wins over allow; a read grant never lets act or send through; a missing secret is a named refusal — verify with `python3 plugin/tests/run.py test_connectors_perms`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests for the rule table: read-only grant, act denied, deny over allow, a role and a task id, missing secret  <- CURRENT
2. [ ] write perms.py (rules stored under the connector in connectors.json, allowed, grant, revoke) and the sampo connect allow, deny and who subcommands
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:06:49Z created
## Follow-ups captured
