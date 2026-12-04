---
id: T-5247
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/placebench.py, plugin/lib/fmplacebench.py, plugin/tests/test_placebench.py, MASTER.md, docs/map/files-lib-3.md]
depends_on: []
source: user
created: 2026-11-19T06:13:01Z
updated: 2026-11-29T02:33:55Z
parent: T-4324
big_key: bench
big_sig: 02ec4704
harness_plan: big
builder_model: haiku
big_base: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
base: 1e4539dbe379de8b82339c10289d7b8043d0b7f1
base_tree: cae0434a0913eff3dc4a17a57a48045794f0752d
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-11-25T17:15:07Z
plan0_scope: [plugin/lib/sampo/placebench.py, plugin/lib/fmplacebench.py, plugin/tests/test_placebench.py]
review_tree: 8fd7f177ec04
recoveries: [run_unfinished@2026-11-25T17:27:36Z, run_unfinished@2026-11-25T18:33:36Z]
run_kept: ~/.claude/foreman.lanes/T-5247
changes_asked: a9aac5be8a3c8b24a
changes_asked_at: 2026-11-25T18:38:40Z
changes_asked_tree: 0d3ca15428a2
pilot_for: tip:fbdc3284c8dd5f8213186840a6032702aacfaece
deferred_to: T-7021
deferred_tree: 8fd7f177ec04
reviewed_tip: 04a28d37759c64f99c75b9b562d82904ee001637
ptier: normal
ptier_why: claimed M; 5 files; 356 changed lines; no linked test for plugin/lib/fmplacebench.py, plugin/lib/sampo/placebench.py
accepted_tip: 04a28d37759c64f99c75b9b562d82904ee001637
accepted_at: 1795737298.3
pilot_outcome: accepted
pilot_done_for: tip:fbdc3284c8dd5f8213186840a6032702aacfaece
pilot_done_tip: fbdc3284c8dd5f8213186840a6032702aacfaece
pilot_done_at: 2026-11-26T23:54:59Z
lane_stop: merged 2026-11-27T01:02:38Z
resume_why: its builder stopped with nothing running in its lane for 6.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
---
# Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
## Raw request
> Child bench of T-4324 (Placed at capture): Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
## Interpretation
T-4324's Design, the interfaces this child touches:
- none names its files: read T-4324's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] on planted capture events and briefs, rows give truth merge or duplicate from done_in (host open or done at capture), child from folded_into, join from a joined step kept on a target closed done, new from a task closed done on its own, and no row for open work or a drop with no host; score gives rule and model hits and the Wilson lower bound on the same rows; adopt writes model-live: capture-place citing the run only when the model lower bound beats the rule over at least LIVE_MIN rows, model-shadow when a live one falls under, and nothing on too few rows — verify with `python3 plugin/tests/run.py test_placebench`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/placebench.py: rows(p) from capture events with data.placed and the briefs they name, score(rows), adopt(p, res, run) through models._set_state in the decision-row form models.live reads
2. [x] plugin/tests/test_placebench.py: each truth, open work and hostless drops skipped, a model that beats the rule, one that does not, too few rows, a live use demoted
## Resume here
<!-- auto -->
- 2026-11-25T18:37:51Z steps 2/2 done
- git: foreman/T-5247; 0 uncommitted
- failures met: run.py: error: unrecognized arguments: -v
## Docs impact
MASTER.md: the fmplacebench bullet. docs/map/files-lib-3.md: the fmplacebench entry (rows, score, adopt: adopt reads its rows itself and writes model-live or model-shadow only past models.LIVE_MIN rows and the Wilson bound). Both written in the lane; no other doc names the bench.
## Verification evidence
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 16 at a time; slowest: Placebench 3s; cpu 3.5 s) / OK [ran] [tree a7462d42f06d] [world c30dcdb9a4] (2026-11-25T17:18:57Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 16 at a time; slowest: Placebench 3s; cpu 3.5 s) / OK [ran] [tree a7462d42f06d] [world c30dcdb9a4] (2026-11-25T17:18:57Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 10 tests in 4.5s (1 jobs, 16 at a time; slowest: Placebench 3s; cpu 3.7 s) / OK [ran] [tree 2adf0a5bf33f] [world c30dcdb9a4] (2026-11-25T17:19:26Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 10 tests in 4.7s (1 jobs, 16 at a time; slowest: Placebench 3s; cpu 3.7 s) / OK [ran] [tree 2adf0a5bf33f] [world c30dcdb9a4] (2026-11-25T17:19:33Z)
- (ac 1) `python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 0 tests in 12.4s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 10 more green in the cache / OK [ran] [tree 2adf0a5bf33f] [world c30dcdb9a4] (2026-11-25T17:19:47Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 6.1s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 4.9 s) / OK [ran] [tree b4fec8af4e84] [world c30dcdb9a4] (2026-11-25T17:26:22Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 5.9s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 4.8 s) / OK [ran] [tree b4fec8af4e84] [world c30dcdb9a4] (2026-11-25T17:26:29Z)
- (ac 1) `python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 25.8s (1 jobs, 16 at a time; slowest: Placebench 6s; cpu 21.8 s) / OK [ran] [tree b4fec8af4e84] [world c30dcdb9a4] (2026-11-25T17:26:55Z)
- (ac 1) `python3 plugin/tests/run.py test_placebench 2>&1 | tail -40` → exit 0 · Ran 0 tests in 14.3s (0 jobs, 16 at a time; slowest: ; cpu 11.8 s); 15 more green in the cache / OK [ran] [tree b4fec8af4e84] [world c30dcdb9a4] (2026-11-25T17:28:02Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 6.5s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 5.0 s) / OK [ran] [tree b4fec8af4e84] [world c30dcdb9a4] (2026-11-25T17:28:34Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 6.0s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 4.9 s) / OK [ran] [tree 0d3ca15428a2] [world c30dcdb9a4] (2026-11-25T17:46:34Z)
- (audit intent) `sampo:fm-reviewer ab3f082a956c3f81c` → approve with nits, 1 finding [tree 0d3ca15428a2] (2026-11-25T17:51:12Z)
- (audit adversary) `sampo:fm-reviewer ab3f082a956c3f81c` → approve with nits, 1 finding [tree 0d3ca15428a2] (2026-11-25T17:51:12Z)
- (audit edge) `sampo:fm-reviewer ab3f082a956c3f81c` → approve with nits, 1 finding [tree 0d3ca15428a2] (2026-11-25T17:51:12Z)
- (step 2) `python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 11.7 s); 15 more green in the cache / OK [ran] [tree 0d3ca15428a2] [world c30dcdb9a4] (2026-11-25T18:34:41Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 15 tests in 6.6s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 5.1 s) / OK [ran] [tree 0d3ca15428a2] [world c30dcdb9a4] (2026-11-25T18:34:59Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_placebench` → exit 0 · Ran 16 tests in 5.8s (1 jobs, 16 at a time; slowest: Placebench 5s; cpu 5.1 s) / OK [ran] [tree 21a2c744aa1d] [world c30dcdb9a4] (2026-11-25T18:39:25Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 21a2c744aa1d] (2026-11-26T23:53:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 21a2c744aa1d] (2026-11-26T23:53:05Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8fd7f177ec04] (2026-11-26T23:54:49Z)
- (audit adversary) `fm audit run (findings deferred to T-7021)` → ok [tree 8fd7f177ec04] (2026-11-26T23:54:49Z)
- (audit edge) `fm audit run (findings deferred to T-7021)` → ok [tree 8fd7f177ec04] (2026-11-26T23:54:51Z)
## Log
- 2026-11-19T06:13:01Z created
- 2026-11-22T08:33:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5247.builder.md
- 2026-11-25T17:14:58Z lane: ~/.claude/foreman.lanes/T-5247 on foreman/T-5247
- 2026-11-25T17:15:07Z focused
- 2026-11-25T17:15:07Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-11-25T17:15:12Z focused
- 2026-11-25T17:19:13Z set scope=['plugin/lib/sampo/placebench.py', 'plugin/lib/fmplacebench.py', 'plugin/tests/test_placebench.py', 'MASTER.md', 'docs/map/files-lib-3.md']
- 2026-11-25T17:19:16Z scope widened to MASTER.md and docs/map/files-lib-3.md: the new module's MASTER bullet and docs map line (the rule: each new module brings its shim, MASTER bullet and docs/map line)
- 2026-11-25T20:20:23Z lane pilot: its builder has not returned
- 2026-11-25T20:31:52Z lane pilot: its builder has not returned
- 2026-11-25T20:45:52Z lane pilot: its builder has not returned
- 2026-11-25T21:19:16Z lane pilot: its builder has not returned
- 2026-11-25T21:35:58Z lane pilot: its builder has not returned
- 2026-11-25T23:28:30Z lane pilot: its builder has not returned
- 2026-11-25T23:56:40Z lane pilot: its builder has not returned
- 2026-11-26T00:24:00Z lane pilot: its builder has not returned
- 2026-11-26T00:58:38Z lane pilot: its builder has not returned
- 2026-11-26T01:39:15Z lane pilot: its builder has not returned
- 2026-11-26T02:09:41Z lane pilot: its builder has not returned
- 2026-11-26T02:39:42Z lane pilot: its builder has not returned
- 2026-11-26T03:00:33Z lane pilot: its builder has not returned
- 2026-11-26T03:58:19Z lane pilot: its builder has not returned
- 2026-11-26T04:11:08Z lane pilot: its builder has not returned
- 2026-11-26T04:26:25Z lane pilot: its builder has not returned
- 2026-11-26T07:01:05Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:16Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:08Z lane pilot: its builder has not returned
- 2026-11-26T20:38:00Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:05Z lane pilot: its builder has not returned
- 2026-11-26T22:47:47Z lane pilot: its builder has not returned
- 2026-11-26T23:15:01Z lane pilot: its builder has not returned
- 2026-11-26T23:20:58Z lane pilot: its builder has not returned
- 2026-11-26T23:39:47Z lane pilot: its builder has not returned
- 2026-11-27T01:02:38Z merged foreman/T-5247 in merge train
- 2026-11-27T04:35:49Z follow-ups settled (land): f-a8cef490 captured T-7132
- 2026-11-27T04:35:49Z follow-ups settled (land): f-9ac2adde captured T-7133
- 2026-11-27T04:35:55Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 086252646932
- 2026-11-27T05:35:57Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 31b3c9fece16
- 2026-11-27T06:23:26Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 019eb241dec9
- 2026-11-27T06:24:39Z blocked: its builder stopped with nothing running in its lane for 6.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T07:56:29Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 0ff814682343
- 2026-11-27T09:17:40Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 6954aeac344c
- 2026-11-27T12:13:26Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 e4ef49da996b
- 2026-11-27T17:36:22Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 0f8355a7f083
- 2026-11-28T00:14:22Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 2d66108e6db0
- 2026-11-28T06:35:48Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d377 a12788e040d5
- 2026-11-28T12:52:44Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d3775 d47c19a5c16c
- 2026-11-28T14:03:47Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d3775 33d5ad23c5d6
- 2026-11-28T16:33:12Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d3775 f154969c294f
- 2026-11-28T17:42:44Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d3775 3cab5188a4ed
- 2026-11-28T21:50:36Z land: close refused: T-5247 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ b83c45614c36 04a28d3775 5c08a89e8aef
- 2026-11-29T00:15:50Z lane removed: ~/.claude/foreman.lanes/T-5247
- 2026-11-29T02:33:55Z lesson: a gate that authorises a live change reads its own evidence; a caller that can pass the rows or the score in can authorise anything
## Follow-ups captured
- [captured T-7132] FIX: louhi.adopt_models (louhi.py ~1524) takes a caller-supplied result, the same class as the placebench adopt fix in T-5247; make it read its own rows (f-a8cef490 folded)
- [captured T-7133] FEATURE: place.py has no verb that yields a child placement, so placebench's child truth rows only lower both hit rates; add the verb or drop child from scoring (T-5247 intent note) (f-9ac2adde folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5248 [FEATURE M, planned, 3 steps] Capture-place adopt runs in the exam, and the doctor names each live use with its exam run
- T-5121 [FEATURE M, active, 2 steps] Steward labels: training rows for every decision from what actually happened
- T-5250 [FEATURE M, planned, 2 steps] Capture writes the placement record on the reply, the brief and the event; a child verdict folds into its big task
- decision 2026-11-10: model-shadow: intake-type: live agreement 160/280 under the floor 0.96
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: The capture-place bench scores what happened to each captured task, and makes the model the placer only when it measurably beats the rule over enough rows (T-5247)
TITLE: Capture-place bench: what happened to each capture scores the rule and the model (T-5247)
LESSON: a gate that authorises a live change must read its own evidence: if a caller can pass the rows or the score in, the caller can authorise anything, so the function takes only its input and computes the rest
NUMBERS: none: the bench is a decision tool with no runtime metric of its own; its scores appear when it runs on real capture history
DOCS: MASTER.md and docs/map/files-lib-3.md (the fmplacebench bullet and entry)
