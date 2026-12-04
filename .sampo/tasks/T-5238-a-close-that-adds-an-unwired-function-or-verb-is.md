---
id: T-5238
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/wired.py, plugin/lib/sampo/cli.py, plugin/tests/test_wired_gate.py]
depends_on: [T-5236, T-5016, T-5026, T-5230]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-26T01:51:18Z
parent: T-4322
big_key: c2
big_sig: 998b9c13
harness_plan: big
batched_in: T-6789
---
# A close that adds an unwired function or verb is refused
## Raw request
> Child c2 of T-4322 (Built means used, done means seen): A close that adds an unwired function or verb is refused
## Interpretation
T-4322's Design, the interfaces this child touches:
- relies on: T-5016 (in flight, lane): sampo wired, plugin/lib/sampo/wired.py scan_full(plugin) -> (rows, skipped), rows {module, name, kind, file, line, callers}: public functions and cmd_ handlers no verb or hook reaches; verbs are seeds there (cli.main is a seed, wired.py scan_full), so a verb itself is never a row
- interface: wired.safe_gaps(p, b, then=()) -> refusal lines, failing open with a logged error, called beside concerns.safe_gaps in both close paths of plugin/lib/sampo/cli.py (done() and finish) (c2)
- decision: the close gate first asks the attributed edits (the ledger touched list concerns._touched_files reads) for a plugin/lib/sampo .py file; only then does it read the task own diff (core.task_base then core.task_diff: added def lines under plugin/lib/sampo, added add_parser verbs in cli.py), and it runs the scan only when that diff adds one, so a task that adds nothing pays neither a diff nor a scan
- note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
## Assumptions (confidence)
## Acceptance criteria
- [ ] finish and done refuse a task whose diff adds a public function or verb that wired lists, naming file:line and the waiver; it closes once a verb or hook reaches it or the log holds unwired waived, a waiver naming an open task leaves an open follow-up line on that task, and a task whose diff adds no def never scans — verify with `python3 plugin/tests/run.py test_wired_gate`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write failing test_wired_gate on a temp project: unwired def refused, wired def closes, waived closes, a waiver naming an open task appends a follow-up that task close then needs settled, no added def means no scan  <- CURRENT
2. [ ] wired.safe_gaps reads core.task_base and core.task_diff for added defs and add_parser verbs, then scan_full, failing open; call it beside concerns.safe_gaps in cli.py done() and finish
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:32Z set depends_on=['T-5236', 'T-5016', 'T-5026', 'T-5230']
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
