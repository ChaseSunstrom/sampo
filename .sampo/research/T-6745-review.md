Reviewer pass (sampo:fm-reviewer, read-only) on T-6745. Verdict: changes needed.

intent
- HIGH: scorecard tests for lanes, cpu, steers and ship mocked the input to the bar value and asserted ok; they proved only one side of the bar. FIXED: lanes, cpu and steers now assert the over-bar side fails too.
- HIGH: test_user_asks_not_landed_within_bar never archived the task, so the archive-inclusive change was untested. FIXED: new test_user_asks_whose_work_is_archived_and_landed_are_not_waiting archives the linked task.
- MEDIUM: a landed concern leaves the nudge with no line saying it landed. NOT FIXED: captured as a follow-up.
- Live values still past their bars (asks 563 open, ship 44.8 h vs 2 h, CPU 72.9% vs 10%, steers 20.4/day vs 3). Not a code defect: ship needs a publish grant, asks need user or lead decisions, CPU and steers track live usage.

edge
- MEDIUM (pre-existing, same class as T-4348): lanes.py stall check (~5766), lanes.py local-run made check (~7849), hooks.py close check (~10125) diff against main HEAD only. NOT FIXED here: the batch names finished_lanes and stop_causes only; captured as a follow-up.

adversary: ok. Destructive sinks in the new tests run inside temp repos.

Base check: test_lanes, test_selfcheck and test_concerns at HEAD fail the same 7 tests as this branch (lock timeout, RecoverAfterStop, DerivedChangelog x2, BuilderChores multiedit, Lanes without_edit, selfcheck mock signature). None are caused by this diff.
