---
id: T-4566
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T15:30:18Z
updated: 2026-11-14T03:40:44Z
builder_model: haiku
base: b6484e4decf3df12e4c9c5b7bb9a5b25293d7337
base_tree: 821d408fedf3264115c2f82d87c65ddfd1a61e16
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T15:55:51Z
plan0_scope: []
builder_returned: 2026-11-13T16:04:20Z
lane_stop: merged 2026-11-13T16:55:06Z
lane_verified: 2e1ade8dae9624c7df972de4f2275b55815b2789
group: Smith plan parsing refusals
verified: strong
unproven: [docs]
---
# FIX: the survey's SPEC line is never recognised when the summary arrives as one line, so…
## Raw request
> FIX: the survey's SPEC line is never recognised when the summary arrives as one line, so the specification is not handed whole to the planner and the plan is built from a lossy summary. Measured 2026-11-13 (exam run cascade10l, 27B planning and working alone): 2 of 2 summaries that carried a SPEC field had it inline at the end of a one-line summary ('… TESTS: pytest (…). SPEC: docs/warehouses.md (the design note specifying …)'), smith.spec_docs reads only lines that begin with SPEC and needs the rest to be exactly a path, so run.spec was empty and no 'specification:' note was emitted. Result on migrate-inventory-v4: the summary dropped the spec's warehouses command, the plan had no criterion for it, the run closed all three of its own criteria green and scored 0 of 16 hidden checks (every one fails first on 'invalid choice: warehouses'). spec_docs must find the SPEC field wherever it sits in the summary (the fields are the labels the survey prompt asks for: DOCS, CODE, TESTS, SPEC) and name each listed document whose path appears in that field's text, opened by the survey; a path followed by a parenthesis or prose still counts
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] smith.spec_docs names a listed, opened document when the SPEC field sits inline in a one-line summary, when the path is followed by a parenthesis or prose, and when several are named; a path only mentioned under DOCS or CODE names nothing, and the 'specification:' note is emitted for the 2026-11-13 summary text — verify with `python3 plugin/tests/run.py test_spec_docs_inline`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_spec_docs_inline.py using the two real summary shapes (inline at the end of one line; path then a parenthesis), then spec_docs reads the SPEC field up to the next field label or the end; run test_code_planner and the module that covers T-4457 too
## Resume here
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_spec_docs_inline 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 4.5s (2 jobs, 8 at a time; slowest: InlineEndToEnd 2s, SpecField 0s; cpu 4.4 s) / FAILED (2 classes: test_spec_docs_inline.SpecField, test_spec_docs_inline.InlineEndToEnd) [ran] [tree 8fda0b7abc56] [world c30dcdb9a4] (2026-11-13T15:56:45Z)
- (audit intent) `read the builder's two reports for commits 6dae4b461 and 6ce792342 against the failure I read by hand in cascade10l` → spec_docs and tests_line read their field by its label wherever it sits, so the one-line summaries the 27B writes name the specification and it is handed whole to the planner; the wrap prompt asks for SPEC too, which it never did [tree 36184d2a8995] (2026-11-13T16:04:29Z)
- (audit edge) `asked about a path under DOCS only, a path followed by prose, look-alike paths and a prose TESTS value` → DOCS or CODE alone names nothing; a parenthesis or prose after the path still counts; x.md.bak and x.mdx do not match; a prose TESTS value runs red and is dropped for the suite prove finds, pinned by a test. A capital label inside prose can end a field early (named) [tree 36184d2a8995] (2026-11-13T16:04:29Z)
- (audit adversary) `asked how real the evidence is` → the tests use the two summary shapes from the real run, not a live model; the effect on the exam is measured by the rerun cascade11l, not here. The builder ran test_spec_docs_inline, test_smith_survey, test_code_planner and the shape modules at the tip after merging trunk 686e4ba10: 281 tests run, 337 more green in the cache, OK [tree 36184d2a8995] (2026-11-13T16:04:29Z)
- `python3 plugin/tests/run.py test_spec_docs_inline` → ✗ exit 1 · Ran 14 tests in 10.2s (3 jobs, 8 at a time; slowest: InlineEndToEnd 2s, TestsField 0s, SpecField 0s; cpu 6.8 s) / FAILED (3 classes: test_spec_docs_inline.InlineEndToEnd, test_spec_docs_inline.TestsField, test_spec_docs_inline.SpecField) (start tree + this task's tests) [ran] [tree d8da91d85ab7] [world c30dcdb9a4] (2026-11-14T03:01:52Z)
- `python3 plugin/tests/run.py test_spec_docs_inline` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 14 more green in the cache / OK [ran] [tree d8da91d85ab7] [world c30dcdb9a4] (2026-11-14T03:01:52Z)
- (ac 1) `python3 plugin/tests/run.py test_spec_docs_inline` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 14 more green in the cache / OK [ran] [tree 100cefeab1b0] [world c30dcdb9a4] (2026-11-14T03:40:05Z)
- (step 1) `python3 plugin/tests/run.py test_spec_docs_inline` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 14 more green in the cache / OK [ran] [tree 100cefeab1b0] [world c30dcdb9a4] (2026-11-14T03:40:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ce792342)` → as recorded before the merge, after lane tip 6ce792342 [tree 100cefeab1b0] (2026-11-14T03:40:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ce792342)` → as recorded before the merge, after lane tip 6ce792342 [tree 100cefeab1b0] (2026-11-14T03:40:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ce792342)` → as recorded before the merge, after lane tip 6ce792342 [tree 100cefeab1b0] (2026-11-14T03:40:05Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6ce792342)` → as recorded before the merge, after lane tip 6ce792342 [tree 100cefeab1b0] (2026-11-14T03:40:05Z)
## Log
- 2026-11-13T15:30:18Z created
- 2026-11-13T15:30:30Z planned: it has criteria and steps
- 2026-11-13T15:30:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4566.builder.md
- 2026-11-13T15:55:51Z focused
- 2026-11-13T15:55:51Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T16:55:06Z merged worktree-agent-a76a4f5fa6f55359b in merge train
- 2026-11-13T17:06:03Z verified: the full suite is green on 2e1ade8da, which contains 2e1ade8da
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:45:00Z land: close refused: T-4566 not finished, nothing ran:; no red→green proof: sampo task prove T-4566 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4566 --run "<test cmd>", both times), or say why there is none (sampo task set T-4566 --section "Regression test" --text "none: <why>"); its lane is kept @ fe0c38f1e8c6 6ce792342 7ce9d49ea61d
- 2026-11-14T02:53:37Z land --merged: left active: T-4566 not finished, nothing ran:; no red→green proof: sampo task prove T-4566 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4566 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T03:40:28Z done
- 2026-11-14T03:40:38Z committed 0b9cf18dd (1 file)
- 2026-11-14T03:40:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a76a4f5fa6f55359b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4457 [FIX M, done, 4 steps] FIX: sampo code plans and builds from the survey's paraphrase of a specification, not… — lesson: A summary written by the model under test …
- T-4425 [FEATURE M, done, 3 steps] FEATURE: sampo code grounds before it plans and keeps the project's own tests green: on… — lesson: A new model call placed before an ol…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
## Close fields
CHANGELOG: sampo code now finds the survey's SPEC field wherever it sits, including inline at the end of a one-line summary, so the specification is handed whole to the planner, and the wrap prompt asks for SPEC too (T-4566)
TITLE: spec_docs reads the SPEC field wherever it sits in the survey summary (T-4566)
LESSON: Parse a model-written field by its label (to the next label), never by line position, because the model may put every field on one line; and a fallback prompt must list the same fields as the main one.
NUMBERS: none: a parsing fix; its effect (exam run cascade10l, migrate-inventory-v4, 0 of 16 hidden checks) is not measured here
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: T-4457's tests only fed SPEC on its own line; no test used a one-line summary, the shape the model actually writes.
## Measurements
none: a parsing fix; its effect (exam run cascade10l, migrate-inventory-v4, 0 of 16 hidden checks) is not measured here
## Why not caught
T-4457's tests only fed SPEC on its own line; no test used a one-line summary, the shape the model actually writes.
## Lessons
- Parse a model-written field by its label (to the next label), never by line position, because the model may put every field on one line; and a fallback prompt must list the same fields as the main one.
## Files touched
- plugin/tests/test_spec_docs_inline.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
