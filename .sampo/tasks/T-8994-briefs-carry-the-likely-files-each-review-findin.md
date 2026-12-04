---
id: T-8994
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:19Z
updated: 2026-12-04T00:57:10Z
asked: verbatim
builder: 2026-12-04T00:57:10Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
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
Reading 1 (chosen): three narrow, cheap levers in the lane pipeline. (a) lanes.py brief builder adds a 'Likely files' section: at brief time the top files by map rank, graph co-change (graph.blast, the sqlite the focus-time blast_line reads) and the files of past lanes on similar briefs (recall), each with its main symbols, minus files the brief already cites. (b) lanepilot.py, before a fix round, a cheap model writes one failing test per MEDIUM-or-worse finding, run red on the lane tip in the lane's existing check sandbox (redfirst's checks: ast-checked single test class, assertion failure only); the fix round is sent the test, the re-review runs it, and a finding no test can show stays as text. (c) a split (task_split in split.py, and big expand's children) whose children leave a file the parent names uncovered is refused. Reading 2 (ruled out): a new standalone service or a model on the critical path, and re-doing T-8884's fix-round cap and model escalation, because the request says link T-8884 and add no model call when a lane has no findings.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a brief lists the likely files from map rank and co-change — verify with `python3 plugin/tests/run.py test_lane_brief -k likely_files`
- [ ] a MEDIUM finding gets a test that is red on the lane tip before the fix round starts — verify with `python3 plugin/tests/run.py test_lanepilot -k finding_test`
- [ ] a split that leaves a parent file uncovered is refused — verify with `python3 plugin/tests/run.py test_split -k children_cover`
## Non-goals
## Approach (options → choice → why)
Option 1: three independent seams, each a small function plus one call site, all behind a fault-is-silence wrapper like redfirst.ready; likely outcome: the three DONE-WHEN tests go green with no new model call on a no-finding lane. Option 2: use-what-exists: reuse graph.blast and blast_line's fresh-graph guard for (a), redfirst's ast check and scratch-tree red run for (b), big.py's covers/gap analysis style for (c); likely outcome: least new code, same sandbox, no new jail. Option 3: do-less: only the likely-files section; fails if finding tests and the split check are what the user asked for, so two of three criteria stay red. Option 4: have the fix session write its own tests; fails if the fix session has no shell and cannot run them (lanepilot fix_rules deny the shell), so no red is ever proven. Choice 2 (85%): it is the only option meeting all three criteria with the MUST that no model call is added on a lane without findings, and every part rides code that already carries its own tests.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the three failing tests first (test_lane_brief likely_files, test_lanepilot finding_test, test_split children_cover), each red today  <- CURRENT
2. [ ] Likely files: add a section to the brief in plugin/lib/sampo/lanes.py from map rank, graph co-change and past lanes on similar briefs, with main symbols, excluding files the brief already cites; fault or stale graph is silence, never a wait
3. [ ] Finding tests: in plugin/lib/sampo/lanepilot.py before fix_prompt, for each MEDIUM-or-worse finding ask the cheap writer for one failing test, check it red on the lane tip in the existing check sandbox like redfirst, hand it to the fix round and the re-review; no model call when there are no findings; link T-8884 in the Log and do not touch its cap or escalation
4. [ ] Split cover: in plugin/lib/sampo/split.py (task_split) and big expand, refuse a split whose children leave a parent-named file uncovered, naming the files
5. [ ] Run sampo check --affected, then the three criteria, and record evidence
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k likely_files` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k likely_files [ran] [world c30dcdb9a4] (2026-12-03T19:09:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k finding_test` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k finding_test [ran] [world c30dcdb9a4] (2026-12-03T19:09:58Z)
- (ac 3) `python3 plugin/tests/run.py test_split -k children_cover` → ✗ exit 1 · run.py: no test matches test_split with -k children_cover [ran] [world c30dcdb9a4] (2026-12-03T19:09:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k likely_files` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k likely_files [ran] [world c30dcdb9a4] (2026-12-04T00:56:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k finding_test` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k finding_test [ran] [world c30dcdb9a4] (2026-12-04T00:56:50Z)
- (ac 3) `python3 plugin/tests/run.py test_split -k children_cover` → ✗ exit 1 · run.py: no test matches test_split with -k children_cover [ran] [world c30dcdb9a4] (2026-12-04T00:56:50Z)
## Log
- 2026-11-30T18:41:19Z created
- 2026-12-04T00:57:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8994.builder.md
## Follow-ups captured
