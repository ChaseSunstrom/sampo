---
id: T-10559
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitl.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/tests/test_hitl_log.py, plugin/tests/test_hitl_integration.py]
depends_on: [T-10558]
source: user
created: 2026-12-03T19:07:06Z
updated: 2026-12-03T19:07:06Z
asked: derived
parent: T-10494
big_key: c8
big_sig: 56e548ad
harness_plan: big
---
# One action log and the doctor checks
## Raw request
> Child c8 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): One action log and the doctor checks
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: guard categories and grants, and sampo ask raising a permission prompt that only the user's next typed prompt decides (plugin/lib/sampo/cli.py:6767 cmd_ask, plugin/lib/sampo/hooks.py:3020 pending_approvals, :6557 _grant, plugin/lib/sampo/grants.py); this stays the only way to grant a guard category and is never replaced: the stage table is a second, softer layer above it and the stricter of the two always wins (a stage set to auto never opens a guard door).
- note: existing, done: doors sorts steps into two-way and one-way doors (plugin/lib/sampo/doors.py); sampo decide records defaults with --kind costly|outward for the final report (cli.py:7073 cmd_decide); the away summary on return (plugin/lib/sampo/away.py); the ledger and sampo trace (plugin/lib/sampo/ledger.py, core.py:5337 ledger_events); the settings schema of the two UIs (plugin/lib/sampo/settings.py). Children reuse these and build only the stage table, the ask record, the waiting, the channels, the digest, the rules and the drafts.
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo gate log lists every ask, answer, expiry, auto-pass, rule answer and draft from the ledger with who or what decided and the channel, as text and as json a page can show, and sampo doctor warns on an ask open past its expiry and on a channel with three failures in a row and passes otherwise — verify with `python3 plugin/tests/run.py test_hitl_log`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests that file one of each event and read the log and the doctor result  <- CURRENT
2. [ ] ledger events written at each hitl transition in c2 to c7's functions; hitl.log reads core.ledger_events; doctor.check_hitl beside check_notify; the log verb in cli.py; then the end-to-end test_hitl_integration over a fixture project and the fake channel
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:06Z created
## Follow-ups captured
