---
id: T-10556
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitl.py, plugin/lib/sampo/hitldigest.py, plugin/lib/fmhitldigest.py, plugin/lib/sampo/away.py, plugin/tests/test_hitl_digest.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: [T-10555]
source: user
created: 2026-12-03T19:07:05Z
updated: 2026-12-03T19:07:05Z
asked: derived
parent: T-10494
big_key: c5
big_sig: ea9c3bac
harness_plan: big
---
# Notify after, the digest and the absent user
## Raw request
> Child c5 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): Notify after, the digest and the absent user
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: doors sorts steps into two-way and one-way doors (plugin/lib/sampo/doors.py); sampo decide records defaults with --kind costly|outward for the final report (cli.py:7073 cmd_decide); the away summary on return (plugin/lib/sampo/away.py); the ledger and sampo trace (plugin/lib/sampo/ledger.py, core.py:5337 ledger_events); the settings schema of the two UIs (plugin/lib/sampo/settings.py). Children reuse these and build only the stage table, the ask record, the waiting, the channels, the digest, the rules and the drafts.
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] notify-mode events queue and one digest goes out through the channels only when the queue clears its bar (a count or an urgent event), an empty queue sends nothing, and a user with no reply or prompt past the absence limit gets the asking stages paused with one note and the asks kept for their return, while a reply resumes them — verify with `python3 plugin/tests/run.py test_hitl_digest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a patched clock and the fake channel of c4  <- CURRENT
2. [ ] hitldigest.py with the queue, the bar and send; the absence check in away.py reading the last prompt time; its shim, MASTER.md bullet and docs/map entry
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:05Z created
## Follow-ups captured
