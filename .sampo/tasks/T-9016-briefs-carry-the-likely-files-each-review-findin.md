---
id: T-9016
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T19:16:27Z
updated: 2026-11-30T19:21:43Z
asked: verbatim
---
# Briefs carry the likely files; each review finding becomes a failing test before its fix…
## Raw request
> FEATURE: Briefs carry the likely files; each review finding becomes a failing test before its fix round; split children cover the parent's files
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: lane briefs check the files they cite (T-4928) but add none of the files most likely to change; T-6155 turns each criterion into a failing test at brief time, yet review findings get no such test (lanepilot.py fix_prompt, about line 868: the fix session has no shell and cannot run tests); split.py (88) does not check that children cover the files the parent names. Missing: (1) at focus, the top files by map rank, co-change (foresight.py 475) and past lanes on similar briefs go into the brief as likely files, with their main symbols; (2) before a fix round, a cheap model writes a failing test for each MEDIUM or worse finding, checked red on the lane tip as T-6155 does for criteria; the fix round gets the test and the re-review runs it; a finding no test can show stays as text; (3) a split whose children leave a parent-named file uncovered is refused. Related: T-8884 (fix-round cap and model escalation: link it, do not duplicate it), T-7562, T-6155.
> MUST: the finding tests run in the lane's existing check sandbox and add no model call when a lane has no findings.
> DONE-WHEN: a brief lists the likely files from map rank and co-change :: python3 plugin/tests/run.py test_lane_brief -k likely_files
> DONE-WHEN: a MEDIUM finding gets a test that is red on the lane tip before the fix round starts :: python3 plugin/tests/run.py test_lanepilot -k finding_test
> DONE-WHEN: a split that leaves a parent file uncovered is refused :: python3 plugin/tests/run.py test_split -k children_cover
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:16:27Z created
- 2026-11-30T19:21:43Z dropped: duplicate of the same slate filed at 18:41 as T-8991..T-8999 (which the decision log cites); this intake pass repeated it
## Follow-ups captured
