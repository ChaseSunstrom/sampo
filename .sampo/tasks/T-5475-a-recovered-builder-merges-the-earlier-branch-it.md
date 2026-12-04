---
id: T-5475
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:10:07Z
updated: 2026-11-22T00:29:01Z
base: 39e79daad976dc5fc252098b34e9ec26bd53c040
base_tree: 817a7b0b1e45a36ca2653f28631f3e1f1ce2dab3
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-22T00:19:15Z
plan0_scope: []
group: builder dispatch and recovery
verified: strong
---
# A recovered builder merges the earlier branch its brief's Resume section names: the builder contract allows that one merge (it forbade every merge, so recovered builders re-authored from scratch)
## Raw request
> A recovered builder merges the earlier branch its brief's Resume section names: the builder contract allows that one merge (it forbade every merge, so recovered builders re-authored from scratch)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fm-builder.md's never-merge rule names the Resume branch as allowed, and a resume brief says so beside its git merge line — verify with `python3 plugin/tests/run.py test_builder`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test in test_builder: the contract's merge clause allows the Resume branch; a brief built with resume_branch carries the merge line and the permission
2. [x] plugin/agents/fm-builder.md merge clause + lanes.py Resume text
## Resume here
<!-- auto -->
- 2026-11-22T00:24:35Z steps 2/2 done
- git: foreman/build; 4 uncommitted: CHANGELOG.md, plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py
- touched since last checkpoint: plugin/tests/test_builder.py, plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, CHANGELOG.md
## Docs impact
plugin/agents/fm-builder.md, CHANGELOG.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 71 tests in 34.0s (24 jobs, 16 at a time; slowest: BuilderHook 8s, EvidenceForms 3s, Brief 3s; cpu 33.3 s; waited 14 s of 34 s wall for a slot (42%), 139 s summed over jobs); 7 more green in the cache / FAILED (1 classes: test_builder.Brief) [ran] [tree c25738a1e8d1] [world c30dcdb9a4] (2026-11-22T00:20:46Z)
- (step 2) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 69 tests in 38.5s (36 jobs, 16 at a time; slowest: EvidenceForms 3s, Brief 3s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 34.7 s; waited 27 s of 38 s wall for a slot (70%), 279 s summed over jobs); 8 more green in the cache / OK [ran] [tree edeb98f3cdb7] [world c30dcdb9a4] (2026-11-22T00:21:33Z)
- `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 14 tests in 23.4s (4 jobs, 16 at a time; slowest: Brief 3s, Install 1s, ContractText 0s; cpu 15.1 s); 66 more green in the cache / FAILED (1 classes: test_builder.Brief) (start tree + this task's tests) [ran] [tree f2e5d05d0bcd] [world c30dcdb9a4] (2026-11-22T00:23:34Z)
- `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 20 tests in 87.1s (17 jobs, 16 at a time; slowest: BuilderMark 3s, LaneMergeGate 2s, Contract.test_lane_merge_over_unrelated_uncommitted_work 2s; cpu 19.0 s; waited 75 s of 87 s wall for a slot (86%), 222 s summed over jobs); 57 more green in the cache / OK [ran] [tree f2e5d05d0bcd] [world c30dcdb9a4] (2026-11-22T00:23:34Z)
- (ac 1) `python3 plugin/tests/run.py test_builder` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T00:23:34Z [ran] [tree f2e5d05d0bcd] [world c30dcdb9a4] (2026-11-22T00:23:50Z)
- (audit self) `self: read the contract line and the Resume text together as a recovered builder would; the test pins both copies (agent file, brief) and a real resume brief` → no findings [tree f2e5d05d0bcd] (2026-11-22T00:23:50Z)
- `python3 plugin/tests/run.py test_builder` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T00:23:50Z [ran] [tree f2e5d05d0bcd] [world c30dcdb9a4] (2026-11-22T00:28:46Z)
- (audit self) `self: the Resume brief and both contract copies now name the one allowed merge; a recovered builder builds on its earlier branch instead of re-authoring (T-5475 red→green in test_builder)` → no findings [tree f2e5d05d0bcd] (2026-11-22T00:28:46Z)
## Log
- 2026-11-22T00:10:07Z created
- 2026-11-22T00:19:13Z set priority=urgent
- 2026-11-22T00:19:15Z focused
- 2026-11-22T00:19:15Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-22T00:28:50Z affected tests waived: the builder contract text and one brief test; test_builder covers both copies and the real brief
- 2026-11-22T00:28:54Z done
- 2026-11-22T00:29:01Z committed 1c8c6f3be (4 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-3537 [FIX M, done, 3 steps] The Ward refused merging the build branch into a lane from inside that lane 5 times… — lesson: An exemption that trusts where a git command…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Lessons
- A brief that tells a builder to do what its contract forbids loses every time: change both together, and test the rendered brief, not only the contract text
## Plan gaps
- failed first: step 1 test in test_builder: the contract's merge clause allows the Resume branch; a brief built with resu…
## Files touched
- plugin/tests/test_builder.py
- plugin/agents/fm-builder.md
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
