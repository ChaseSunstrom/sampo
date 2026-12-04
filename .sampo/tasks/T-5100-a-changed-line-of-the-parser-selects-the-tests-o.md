---
id: T-5100
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/map.py, plugin/tests/test_parser_segments.py]
depends_on: [T-5098, T-4288]
source: user
created: 2026-11-19T06:10:26Z
updated: 2026-11-29T18:06:38Z
parent: T-4309
big_key: b5
big_sig: e17c497a
harness_plan: big
review_freed: 2026-11-22T17:00:28Z
batched_in: T-6774
---
# A changed line of the parser selects the tests of its verb
## Raw request
> Child b5 of T-4309 (Tests cost what changed): A changed line of the parser selects the tests of its verb
## Interpretation
T-4309's Design, the interfaces this child touches:
- note: existing (in flight, lanes): T-4288 tests stop stating the package for the covered note, the sampo.stamp audit event, sampo check --affected --why and the newest-record rule (cli.py, map.py, recall.py, helpers.py, runcover.py); T-5046 a refused ship full run names failing tests from its record (release._red_tests, built); T-5047 the train base probe and lane probe name failing tests from their record (train._first_failures, being built); T-4862 a lane check retry keeps the first try log; T-4986 a train bisection finds every culprit in one round (built, not merged: it reworks train._blame and the bisection in train._run, which c4 also edits).
- interface: a run-cache key plugin/lib/sampo/cli.py::_build_parser@VERB names one verb registration; a class records it when its process registered that verb for real (a sampo.parser audit event from cli add), and the whole function when it built every verb (b1); map.py names the segment a changed line falls in by the same rule (b5)
- note: external tasks each child waits on (no field for them in a block, so said here and in its first step): c1 on T-5046 and T-5047; c3 on T-5046; c4 on T-5047 and T-4986; a1, b1, b2, b3 and b5 on T-4288 (it edits run.py, runcover.py, cli.py, map.py, recall.py and helpers.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] map.ran_tests names the verb segment a changed line of _build_parser falls in, so a new flag on one verb selects only the test modules whose records hold that segment or the whole builder, and a change before the first add selects every class that ran the builder — verify with `python3 plugin/tests/run.py test_parser_segments`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] the diff-to-function mapping in map.py (_ran_quals) splits _build_parser by the segment rule run.py values() uses (run.py imports no sampo module, so the rule is written twice), and a test holds both to the same segments on the real cli.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:26Z created
- 2026-11-19T06:18:04Z set depends_on=['T-5098', 'T-4288']
- 2026-11-19T13:02:38Z blocked: can't brief now: the load gate refuses new lanes (load ~40 on 16 CPUs while train 7's land closes tasks and conflict lanes rerun tests) and 100 lanes wait to land; brief with T-5093 once trains land the backlog and the load is under 24
- 2026-11-22T17:00:50Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T01:51:10Z batched into T-6774
## Follow-ups captured
- [ ] FIX: board.py:275 keys the run-cache file on p.root while map.py:549 keys it on the git common dir: the board's test-cell lookup may always miss in a lane worktree; check against the writer and share one key function (f-ee58546e discovered)
- [ ] FIX: outline brace matching: _BRACE_CODE strips comments and strings one line at a time; carry block-comment and string state across lines (plugin/lib/sampo/map.py) (f-a41bfdf9 discovered)
