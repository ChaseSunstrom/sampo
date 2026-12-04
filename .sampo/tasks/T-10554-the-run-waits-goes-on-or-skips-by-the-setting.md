---
id: T-10554
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitl.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/tests/test_hitl_stages.py]
depends_on: [T-10553]
source: user
created: 2026-12-03T19:07:05Z
updated: 2026-12-03T19:07:05Z
asked: derived
parent: T-10494
big_key: c3
big_sig: 67b85728
harness_plan: big
---
# The run waits, goes on or skips by the setting
## Raw request
> Child c3 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): The run waits, goes on or skips by the setting
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: autonomy levels standard, full and slow, and effective_autonomy that drops a notch past the daily risk budget or while plans miss (plugin/lib/sampo/core.py:7619 project_autonomy, :7629 effective_autonomy); this is the coarse dial the new table refines, and its defaults are derived from it (standard = plan ask for L and one-way doors ask, full = nothing asks mid-run), so nothing changes for a project that sets no stage.
- note: existing, done: doors sorts steps into two-way and one-way doors (plugin/lib/sampo/doors.py); sampo decide records defaults with --kind costly|outward for the final report (cli.py:7073 cmd_decide); the away summary on return (plugin/lib/sampo/away.py); the ledger and sampo trace (plugin/lib/sampo/ledger.py, core.py:5337 ledger_events); the settings schema of the two UIs (plugin/lib/sampo/settings.py). Children reuse these and build only the stage table, the ask record, the waiting, the channels, the digest, the rules and the drafts.
- interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] hitl.gate parks a task as awaiting-human on ask and the next queued task is taken, goes on for auto and notify, returns go False for off where legal, an unanswered ask past its timeout pauses, denies or proceeds by on_timeout (proceed recorded with sampo decide as costly or outward), and the plan, land and ship boundaries call it so that plan=ask holds an L plan, land=ask holds a train merge and ship=notify ships and queues its after-note — verify with `python3 plugin/tests/run.py test_hitl_stages`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a fixture task per stage and a patched clock for the expiry  <- CURRENT
2. [ ] hitl.gate and expire; one guarded call at each boundary (plan approval in core, land in train._run before the fast-forward, ship in release.ship), reading the autonomy-derived default when no stage is set so an unconfigured project behaves exactly as before
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:05Z created
## Follow-ups captured
