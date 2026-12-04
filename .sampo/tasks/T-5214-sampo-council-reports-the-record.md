---
id: T-5214
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/council.py, plugin/lib/sampo/cli.py, plugin/tests/test_council.py]
depends_on: [T-5208, T-5211]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-26T01:51:17Z
parent: T-4317
big_key: c7
big_sig: 7f1ebb84
harness_plan: big
batched_in: T-6786
---
# sampo council reports the record
## Raw request
> Child c7 of T-4317 (The council): sampo council reports the record
## Interpretation
T-4317's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/council.py holds the council and calls no model: seats(model, planner, escalate, council) gives the small, big and tie seat names; check(point, author, checker, ask, text, tie=None, record=None) runs the rule and returns the decision with every turn; a seat is asked through an ask(profile, system, prompt) callable that returns the reply text, which smith passes in (its slot and complete_retrying path)
- interface: council.py also holds log(p, run, task, decision), which writes the one council ledger event, and record(p), each seat's proved rows (a done it agreed or objected to, and the task's later fate); smith passes record(p) as check's record, so the proved-record stage is live from c2 on; the sampo council report (c7) reads the same events and the same record
- decision: council.risky reuses the guard's publish table rather than a second copy: plugin/lib/fmguard.py _PUBLISH (fmguard.py:11336) through _check_publish (fmguard.py:11478) names the publish verbs, as risk.py and other sampo modules already import fmguard; council.py adds only the rest (rm -r, the git tree resets, a forced push off the default branch, curl or wget writes, scp, rsync, ssh, SQL drop or truncate), so the guard and the council never disagree on what a publish is
- note: the close note goes in cli.py's task done path beside outcomes.record_close (cli.py near line 1136) and in the drop path, both in cli.py, which c5 owns; core.py is not needed
- decision: a new module adds its plugin/lib shim (fmcouncil.py, fmhandover.py; test_rename_aliases requires one for every sampo module) and its MASTER.md module line (test_docs requires it) and docs/map/files-lib-4.md line: c1 for council.py, c5 for handover.py
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo council, and sampo council --json, shows checks per point, objections, split votes, decisions and who was right where proof decided, from events written by council.log and stub outcomes; with no council events it says so in one line — verify with `python3 plugin/tests/run.py test_council`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] extend test_council first with events written through council.log and a reopened task; then the report in council.py and the sampo council verb registered in cli.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
