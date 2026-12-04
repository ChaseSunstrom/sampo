---
id: T-10014
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T11:18:17Z
updated: 2026-12-03T18:45:59Z
asked: derived
---
# Lane brief --ready never starts the cold rival read for a task whose only plan gap is…
## Raw request
> FIX: lane brief --ready never starts the cold rival read for a task whose only plan gap is that read: brief_ready's not_ready (lanes.py ~6425) returns 'isn't planned enough' without _rival_spawn, while single lane brief does via _plan_refusal. T-9262 covered only the runner. 32 tasks sat on rival-only gaps 2026-12-02 until fed by hand. Done when: brief --ready on a rival-only-gap task starts the read once (claim_mark) and says pending, with a test in test_lanes.
## Interpretation
Reading 1 (chosen): sampo lane brief --ready skips a planned task whose only plan gap is the cold rival read with the line 'isn't planned enough: missing a cold rival read ...' and never starts that read (brief_ready's not_ready in plugin/lib/sampo/lanes.py), while the single-task path (_plan_refusal) and the runner (T-9262, serve._cold_read_heads) do start it; the fix is that not_ready starts the read once through lanes._rival_spawn (second.claim_mark makes it once) and reports the task as pending on its read, not as unplanned. Reading 2 (ruled out): make brief --ready wait for the read like the single-task call does (RIVAL_WAIT 90 s), because a batch over 32 tasks would block for up to 32 waits inside one tool call; the batch must start the reads and move on.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lane brief --ready on a planned task whose only plan gap is the cold rival read starts the read once (second.claim_mark, _rival_spawn called once even over two calls while a read is live) and the skip reason says pending, not 'isn't planned enough', with a test in test_lanes — verify with `python3 plugin/tests/run.py test_lanes.BriefReadyRival`
- [ ] A task with a real plan gap besides the rival read starts no read in brief --ready and keeps its 'isn't planned enough' reason; a read that cannot start (FOREMAN_NO_BACKGROUND) keeps the old reason too — verify with `python3 plugin/tests/run.py test_lanes.BriefReadyRival`
- [ ] The existing brief --ready and single-task rival tests stay green — verify with `python3 plugin/tests/run.py test_lanes test_plan_gate`
## Non-goals
## Approach (options → choice → why)
Option 1: in not_ready, when every plan gap starts with 'a cold rival read', call _rival_spawn(p, b) and return 'waits on its cold rival read (...): pending, started in the background; rerun sampo lane brief --ready in a minute' (a failed start keeps the old 'isn't planned enough' text), likely outcome: small diff of about 10 lines in lanes.py plus tests, the one claim_mark keeps a repeat call from starting a second read. Option 2: use-what-exists: reuse serve._cold_read_within / COLD_READS_PER_PASS budget so a batch starts at most the runner's per-pass number of reads, likely outcome: bounds CPU and local-model load but imports serve into lanes and hides the rest as still unplanned, so more reruns. Option 3: do-less: only change the skip text to name the command to run by hand, fails if the 32 tasks sitting on rival-only gaps still need a person to feed them, which is the reported defect. Option 4: have the runner pre-start reads for every planned task, not only heads, fails if the lead calls brief --ready with no runner up, and it widens the runner's read budget the T-9262 limit was set against. Choice 1 (85%): start the read in not_ready through the existing _rival_spawn, because it is the one place single brief and the runner already share and claim_mark makes it once per task.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: class BriefReadyRival in plugin/tests/test_lanes.py (setup like BriefRival: pop FOREMAN_NO_RIVAL, a planned M task from BR_OPTIONS with 'Choice 3 ... 70%'), with _rival_spawn mocked: one test that brief_ready calls it once for a rival-only gap and the skip reason says pending, one that a task with another gap starts no read, one that a False start keeps the old reason. Run it red.  <- CURRENT
2. [ ] Edit not_ready in brief_ready (plugin/lib/sampo/lanes.py, the plan_gaps branch near line 6900): when gaps are non-empty and every gap starts with 'a cold rival read', call _rival_spawn(p, b); if it returns True return the pending text naming the reason from the gap (the same wording _plan_refusal uses: 'waits on its cold rival read (...): pending, started in the background'), else fall through to the existing 'isn't planned enough' line.
3. [ ] Run python3 plugin/tests/run.py test_lanes test_plan_gate test_serve green, then sampo check --affected, and note the change in the task's Log.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes.BriefReadyRival` → ✗ exit 1 · run.py: no test matches test_lanes.BriefReadyRival [ran] [world c30dcdb9a4] (2026-12-03T18:45:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes.BriefReadyRival` → ✗ exit 1 · run.py: no test matches test_lanes.BriefReadyRival [ran] [world c30dcdb9a4] (2026-12-03T18:45:59Z)
## Log
- 2026-12-02T11:18:17Z created
## Follow-ups captured
