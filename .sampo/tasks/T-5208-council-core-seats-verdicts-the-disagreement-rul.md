---
id: T-5208
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/council.py, plugin/lib/fmcouncil.py, MASTER.md, docs/map/files-lib-4.md, plugin/tests/test_council.py]
depends_on: [T-5197, T-5205]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-26T01:51:16Z
parent: T-4317
big_key: c1
big_sig: 0410f7a8
harness_plan: big
batched_in: T-6785
---
# Council core: seats, verdicts, the disagreement rule, risky steps, the ledger event and each seat's proved record
## Raw request
> Child c1 of T-4317 (The council): Council core: seats, verdicts, the disagreement rule, risky steps, the ledger event and each seat's proved record
## Interpretation
T-4317's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/council.py holds the council and calls no model: seats(model, planner, escalate, council) gives the small, big and tie seat names; check(point, author, checker, ask, text, tie=None, record=None) runs the rule and returns the decision with every turn; a seat is asked through an ask(profile, system, prompt) callable that returns the reply text, which smith passes in (its slot and complete_retrying path)
- interface: council.py also holds log(p, run, task, decision), which writes the one council ledger event, and record(p), each seat's proved rows (a done it agreed or objected to, and the task's later fate); smith passes record(p) as check's record, so the proved-record stage is live from c2 on; the sampo council report (c7) reads the same events and the same record
- decision: council.risky reuses the guard's publish table rather than a second copy: plugin/lib/fmguard.py _PUBLISH (fmguard.py:11336) through _check_publish (fmguard.py:11478) names the publish verbs, as risk.py and other sampo modules already import fmguard; council.py adds only the rest (rm -r, the git tree resets, a forced push off the default branch, curl or wget writes, scp, rsync, ssh, SQL drop or truncate), so the guard and the council never disagree on what a publish is
- decision: a new module adds its plugin/lib shim (fmcouncil.py, fmhandover.py; test_rename_aliases requires one for every sampo module) and its MASTER.md module line (test_docs requires it) and docs/map/files-lib-4.md line: c1 for council.py, c5 for handover.py
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
## Assumptions (confidence)
## Acceptance criteria
- [ ] the rule picks who is asked next for each split (author once, checker once, the tie seat when set, the seat with the better proved record at 5 or more rows, else the cautious side), risky sorts destructive and outward commands both ways and agrees with the guard's publish table, an unparsable reply is no verdict, log writes one council event and record reads each seat's proved rows from council events and stub outcomes — verify with `python3 plugin/tests/run.py test_council`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_council first: rule cases with scripted ask callables, the risky table both ways (a publish verb from fmguard's _PUBLISH, rm -r, a forced push, a plain command), log and record over stub council and outcome events  <- CURRENT
2. [ ] then council.py (seats, check, verdict parsing, risky, log, record) with the fmcouncil shim and its MASTER.md and docs/map/files-lib-4.md lines
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-19T06:19:16Z set depends_on=['T-5197', 'T-5205']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
