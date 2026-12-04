---
id: T-10375
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T13:27:25Z
updated: 2026-12-03T18:43:15Z
asked: derived
---
# Trunk red:…
## Raw request
> Trunk red: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named (21 MB sparse log at the gate): planner gets a 4th request its script doesn't cover. Bisect: a83b1df0b1 (T-6668 guard) is the first bad commit; the parent guard passes the test. Guard judge of the verify command alone returns no refusal, so the change is elsewhere in the gate flow. DONE-WHEN: python3 test_code_planner.py VerifyDoor green with the T-6668 guard; verify: python3 -m unittest discover -s plugin/tests -p 'test_code_planner.py'
> (a follow-up captured on T-6668)
## Interpretation
Reading 1 (chosen): the planner's verify-door test (test_code_planner.VerifyDoor, the gate case with a 21 MB sparse log) is red since the T-6668 guard commit because the guard's draft scan (fmguard._draft_run, the per-segment word scan) takes the verify's redirect target `> /tmp/.../day.log` for a draft python might load: the file sits in a scratch folder, is read up to 1 MiB + 1, and a file past that cap is refused as a draft, so doors._cats returns a category, the door reads as the guard's, the gate neither parks nor asks, and the planner gets a later request its script does not cover. Fix the guard so a truncating redirect target is never judged as a draft. Reading 2 (ruled out): the test or the door gate is wrong and the sparse-log case should be dropped or the cap raised, because the test pins a real behaviour (T-4466: a verify that would overwrite an untracked file is parked and the planner is told the path) and a file written over with `>` is never code python loads, so the guard is what over-refuses.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_code_planner.VerifyDoor is green: the gate case with a 21 MB sparse log asks the planner again with the path named — verify with `python3 plugin/tests/run.py test_code_planner -k VerifyDoor`
- [ ] the guard does not judge a truncating redirect target in scratch as a draft (a verify redirecting into a file past the 1 MiB read bound is not refused), while a draft named as a plain word is still refused — verify with `python3 plugin/tests/run.py test_guard -k Batch6668`
## Non-goals
## Approach (options → choice → why)
Option 1: in fmguard._draft_run's word scan, skip words that are the target of a truncating redirect (`>`, `1>`, `2>`, `&>`) in the segment; keep `>>` and every other word scanned (fail closed); add a guard test (red: the verify with a >1 MiB scratch redirect target is refused today; green: not refused; a draft named again as a plain word still refused) and keep VerifyDoor green. likely outcome: both tests green, the T-6668 guard tests unchanged, no new bypass because a `>` target is emptied before python starts. Option 2: use-what-exists: raise _DRAFT_READ_LIMIT or make an oversized file read as non-draft. likely outcome: reopens the adversary case T-6668 closed (python reads a whole file past the cap), so a real bypass. Option 3: do-less: change the test to a file under 1 MiB, or doors._cats to ignore the guard for a verify. fails if: the over-refusal stays for real users, who then get a refusal on `cmd > big.log` in scratch with no door and the planner never told the path, and the gate stops reading the guard's categories (doors never overrides fmguard). Option 4: make doors.gate treat a guard refusal that names no path as two-way (the local_only idea) and ask on the redirect target. fails if: the refusal here is a guard category the gate must leave to the guard, and the verify would still be refused at run time. Choice 1 (80%): it fixes the cause where the over-refusal is made, keeps fail-closed for every other spelling, and leaves the door and test untouched.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce: run VerifyDoor red and confirm the cause: write a guard test in Batch6668 (plugin/tests/test_guard.py) that makes a sparse file past 1 MiB in the scratch root and judges `python3 test_calc.py > THAT_FILE` with the scratch root as a draft folder; it must be red now (refused as a draft) and a second case where the same file is named as a plain word (`python3 THAT_FILE`) must stay refused  <- CURRENT
2. [ ] Fix fmguard._draft_run: build the words of each python segment without the target of a truncating redirect (`>`, `1>`, `2>`, `&>`; the word after it, attached or spaced); leave `>>` and every other spelling scanned so the T-6668 adversary cases still refuse; keep the change small and comment it with T-10375
3. [ ] Run test_guard (Batch6668 and the draft classes) and test_code_planner VerifyDoor green; run the other classes that touch the guard's draft scan (ScratchTreeRun, ConfineScratchRoot) green; then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_code_planner -k VerifyDoor` → ✗ exit 1 · Ran 3 tests in 19.1s (3 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_is_not_made_of_the_plan_checks_own_output 4s, VerifyDoor.test_verify_door_at_the_plan_is_never_run_and_the_planner_is_told_the_path 4s, VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 1s; cpu 13.3 s; waited 9 s of 19 s wall for a slot (45%), 13 s summed over jobs) / FAILED (1 classes: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named) [ran] [world c30dcdb9a4] (2026-12-03T18:43:15Z)
## Log
- 2026-12-03T13:27:25Z created
## Follow-ups captured
