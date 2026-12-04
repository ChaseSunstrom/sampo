---
id: T-4059
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_planning.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T09:29:08Z
updated: 2026-11-11T08:56:34Z
base: a50395d5f14bffb0adf1a6c6e45fc8532e762daf
base_tree: 07c5735bbe236877f00fa57aa0a94cf5df066355
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-09T09:34:49Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_planning.py, CHANGELOG.md]
verified: strong
unproven: [meaning]
---
# FIX: a close's scope check counts .fm-scratch/ files (a builder's probes and edit…
## Raw request
> FIX: a close's scope check counts .fm-scratch/ files (a builder's probes and edit drafts, never committed) as out-of-scope edits: T-2952 and T-3340 were left for a hand close by the land for .fm-scratch/e.json, probe.py, edits.json; scratch is not the change
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] files under .fm-scratch/ (a builder's drafts, git-ignored) never count as edits outside a task's scope — verify with `python3 plugin/tests/run.py test_planning`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: test_planning scope_drift leaves .fm-scratch/ files out
2. [x] fix: core.scope_drift skips .fm-scratch/ as it skips the mirror
## Resume here
## Docs impact
none: the scope rule's docstring names the folder
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_planning` → exit 0 · Ran 2 tests in 9.5s (2 jobs, 16 at a time; slowest: CaptureAndIntake 0s, DeferRevisit 0s; cpu 5.0 s); 22 more green in the cache / OK [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:36:05Z)
- (step 2) `python3 plugin/tests/run.py test_planning` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: CaptureAndIntake 0s; cpu 3.0 s); 23 more green in the cache / OK [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:36:09Z)
- (ac 1) `python3 plugin/tests/run.py test_planning` → exit 0 · Ran 1 tests in 11.3s (1 jobs, 16 at a time; slowest: CaptureAndIntake 0s; cpu 2.9 s); 23 more green in the cache / OK [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:36:21Z)
- `python3 plugin/tests/run.py test_planning` → ✗ exit 1 · Ran 9 tests in 26.1s (1 jobs, 16 at a time; slowest: CalibrationLedger 7s; cpu 11.1 s); 41 more green in the cache / FAILED (1 classes: test_planning.CalibrationLedger) (start tree + this task's tests) [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:36:57Z)
- `python3 plugin/tests/run.py test_planning` → exit 0 · Ran 2 tests in 7.5s (2 jobs, 16 at a time; slowest: CaptureAndIntake 0s, PlanRigour 0s; cpu 4.7 s); 22 more green in the cache / OK [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:36:57Z)
- (ac 1) `python3 plugin/tests/run.py test_planning` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T09:36:57Z [ran] [tree 6385fd2915b7] [world 3c28630d6b] (2026-11-09T09:37:01Z)
- (audit edge) `self: read the diff: core.scope_drift, the one function finish, done and the land's scope gap read, now skips paths under .fm-scratch/ the way it skips the mirror; .gitignore already ignores the folder and fm-builder.md tells builders to write their edit batches and drafts there` → only the repo-relative prefix .fm-scratch/ is skipped; a file named .fm-scratch.py or src/.fm-scratch/x still counts; an empty scope still returns nothing as before [tree 6385fd2915b7] (2026-11-09T09:37:01Z)
- (audit self) `self: read the diff: core.scope_drift, the one function finish, done and the land's scope gap read, now skips paths under .fm-scratch/ the way it skips the mirror; .gitignore already ignores the folder and fm-builder.md tells builders to write their edit batches and drafts there` → no findings [tree 6385fd2915b7] (2026-11-09T09:37:01Z)
## Log
- 2026-11-09T09:29:08Z created
- 2026-11-09T09:31:57Z planned: it has criteria and steps
- 2026-11-09T09:31:58Z set status=planned, scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_planning.py', 'CHANGELOG.md']
- 2026-11-09T09:34:42Z lane: ~/.claude/foreman.lanes/T-4059 on foreman/T-4059
- 2026-11-09T09:34:49Z focused
- 2026-11-09T09:34:49Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-09T09:46:44Z done
- 2026-11-09T09:46:48Z committed dd83263c7 (1 file)
- 2026-11-11T08:56:34Z lane removed: ~/.claude/foreman.lanes/T-4059
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3550 [FIX S, done, 2 steps] Finish checks scope before the gates: an out-of-scope edit refusal comes from done()… — lesson: A close's refusal belongs in the checks tha…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- decision 2026-11-05: T-3082 merges with night wired and drive left for a follow-up
- similar finished tasks took 2–5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_verify_alias.py, plugin/tests/test_verify_unittest_form.py
## Close fields
CHANGELOG: a builder's .fm-scratch/ drafts (edit batches, probes) no longer count as edits outside its task's scope, so the land stops leaving those closes for a hand close (T-4059)
TITLE: scratch drafts are not out-of-scope edits (T-4059)
LESSON: a place the rules send agents to must be exempt from the checks that punish writing there
NUMBERS: 2 closes left for a hand close by .fm-scratch/ files on 2026-11-09 (T-2952, T-3340); 0 from them now
DOCS: none: the scope rule's docstring names the folder
## Measurements
2 closes left for a hand close by .fm-scratch/ files on 2026-11-09 (T-2952, T-3340); 0 from them now
## Lessons
- a place the rules send agents to must be exempt from the checks that punish writing there
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_planning.py
