---
id: T-10555
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hitlchan.py, plugin/lib/fmhitlchan.py, plugin/lib/sampo/serve.py, plugin/tests/test_hitl_channels.py, MASTER.md, docs/map/files-lib-8.md]
depends_on: [T-10554]
source: user
created: 2026-12-03T19:07:05Z
updated: 2026-12-03T19:07:05Z
asked: derived
parent: T-10494
big_key: c4
big_sig: 709fe112
harness_plan: big
---
# Channels: the interface, four built-ins and a fake
## Raw request
> Child c4 of T-10494 (A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…): Channels: the interface, four built-ins and a fake
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
T-10494's Design, the interfaces this child touches:
- note: existing, done: sampo notify COMMAND runs the user's command with the message as $1 and records the last result and failures in a row in meta (plugin/lib/sampo/serve.py:3295 _notify, :3353 cmd_notify, doctor.check_notify); this becomes the notify-command channel, unchanged for existing users.
- interface: hitlchan.Channel (name, deliver(ask, text) -> bool, poll() -> list of (ask_id, answer, token)); hitlchan.REGISTRY, register(channel), deliver(p, ask) over the ask's channels, in plugin/lib/sampo/hitlchan.py; T-10492 connectors register here
- note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an ask is delivered to each channel of its setting in order and a failed delivery is recorded and the next channel tried, the terminal, notify-command (the existing _notify, unchanged for a project with no stage set), inbox-file and page channels each deliver and take a reply, a fake channel registered by a test takes an answer carrying the token and rejects one without it, and sampo gate channels and sampo gate test NAME list and probe them — verify with `python3 plugin/tests/run.py test_hitl_channels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with the fake channel and a failing channel first in the list  <- CURRENT
2. [ ] hitlchan.py with Channel, REGISTRY, register, deliver and poll and the four built-ins; serve._notify becomes the notify-command channel's transport with its meta result record kept; its shim, MASTER.md bullet and docs/map entry; T-10492 connectors later register here
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:07:05Z created
## Follow-ups captured
