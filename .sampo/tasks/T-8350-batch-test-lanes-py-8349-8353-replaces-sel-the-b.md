---
id: T-8350
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:29Z
updated: 2026-12-01T03:44:21Z
asked: derived
batch: [T-6928, T-7168, T-7287, T-7381, T-7514, T-7916, T-8076, T-8086]
inferred_deps: [T-5796, T-6807, T-7479]
inferred_why: T-5796: named in its request; T-6807: named in its request; T-7479: named in its request
---
# Batch: - test_lanes.py:8349–8353 replaces `sel…; The branch diff includes other tasks' m…; Review fixers delete a depen…
## Raw request
> T-6928: - test_lanes.py:8349–8353 replaces `self.git("branch")` with a subprocess call. Not requested
> (noticed by an agent; research T-6896-review)
> T-7168: the branch diff includes other tasks' merged commits, so "Files vs steps" and "Destructive sinks" are inflated for T-4968. The filter for merged files should run before the review
> (noticed by an agent; research T-4968-review)
> T-7287: Review fixers delete a dependency's merged code as unasked: when a lane's review diff includes another task's merged commits (the merged-files filter did not run), the intent lens reports that task's feature as 'done but not asked for' and the fixer removes it (T-7061's fixer removed T-7051's sampo run --service). The fixer brief should refuse to delete code whose blame is another closed task, and the review diff should drop dependency commits
> T-7381: sketch docstring said "ghost line" but code draws hatch. FIXED
> (noticed by an agent; research T-6855-review)
> T-7514: the lane's CHANGELOG carries other tasks' merged work (a known past finding). The `_glued_close_on` refactor in this diff is unrelated to T-7479 and belongs in its own task
> (noticed by an agent; research T-7479-review)
> T-7916: the landed-lane fallback (core.py:1903-1907) and the main-checkout case need a decision on which base the close should read; a per-close memo of `lane_base` would cut the git fan-out across about 12 …
> (noticed by an agent; research T-7297-review)
> T-8076: Close drafts a CHANGELOG bullet from the task's work log: T-5796's close re-added the shape-checks bullet the lane pilot had flagged as a task-id work log
> T-8086: - Serve-loop cost of `review_hold` should get a NUMBERS line
> (noticed by an agent; research T-6807-review)
## Interpretation
Eight review and close members that share one theme: a lane's review and close read other tasks' merged work. (a) T-6928 replaces a self.git call in test_lanes.py (~8349) with a raw subprocess call; (b) T-7168 and T-7287 are one defect: the branch diff includes other tasks' merged commits, so Files vs steps (cli.py:4986) and Destructive sinks (cli.py:10231) are inflated and the fixer deletes a dependency's code (the fixer brief must refuse it); the merged-files filter must run before the review; (c) T-7514 and T-8076 are the close's CHANGELOG draft, which carries other tasks' lines and a task-id work log (cli.py:2274 _changelog_line); T-7514's unrelated _glued_close_on refactor is split out; (d) T-7916 is the lane_base fan-out (core.py:1920, memo per close) and T-8086 adds the NUMBERS line for review_hold's serve-loop cost (lanes.py:8913). T-7381 is a docstring: 'ghost line' should read 'hatch'. Reading 1 (chosen): one batch, one plan read, one gate run, one review. Reading 2 (ruled out): each alone; ruled out because (b) and (c) share the same diff-filter helper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6928 and T-7381: the merge-trunk test uses self.git, and the sketch docstring says hatch — verify with `python3 plugin/tests/run.py test_lanes -k merge_trunk`
- [ ] T-7168 and T-7287: the review diff drops other tasks' merged files before Files vs steps and Destructive sinks are built, and the fixer brief refuses to delete code whose blame is another closed task — verify with `python3 plugin/tests/run.py test_audit -k MergedFilesFilter`
- [ ] T-7514 and T-8076: the close's CHANGELOG draft carries only this task's own line and no task-id work log bullet — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k Changelog`
- [ ] T-7916 and T-8086: lane_base is computed once per close and review_hold's serve-loop cost has a NUMBERS line — verify with `python3 plugin/tests/run.py test_train -k ReviewHold`
## Non-goals
## Approach (options → choice → why)
1. use what exists: apply the existing merged-files filter (the one _others_merged_in uses) before the review diff and the sink scan, and add a per-close memo for lane_base at the call sites; fails if: the filter needs the lane's base, which the close does not carry, then pass it from the caller. 2. one shared refactor of diff filtering, changelog drafting and the review brief; likely outcome: a large diff with overlapping review and a risk of changing close output for every task. 3. do less: fix T-6928, T-7381 and T-8076 only and leave the filter and memo for later; likely outcome: fixers keep deleting dependencies' code. Choice 1 (75%): the filter already exists, so the fix is calling it earlier; the memo is local to one close.
## Risks and rollback
Filtering merged commits out of the review diff can hide a real change that a lane re-applied; the filter must key on the merge commit, not on file names alone. Moving _glued_close_on out of this batch must leave its callers compiling.
## Execution prompt
## Steps
1. [ ] T-6928/T-7381 red-first: a test in plugin/tests/test_lanes.py that fails while the test uses a raw subprocess call; switch it to self.git; fix the docstring in plugin/lib/sampo/sketch code (grep for 'ghost line').  <- CURRENT
2. [ ] T-7168/T-7287 red-first: a MergedFilesFilter test in plugin/tests/test_audit.py where another task's merged file appears in the diff; then filter in plugin/lib/sampo/cli.py before the Files vs steps and sink scans, and refuse deletion in the fixer brief in plugin/lib/sampo/lanepilot.py.
3. [ ] T-7514/T-8076 red-first: a Changelog test in plugin/tests/test_close_fields_trailer.py that closes a lane whose CHANGELOG holds another task's line; fix plugin/lib/sampo/cli.py _changelog_line; move _glued_close_on out of this diff into its own task.
4. [ ] T-7916/T-8086 red-first: a ReviewHold test in plugin/tests/test_train.py; add a per-close memo for lane_base in plugin/lib/sampo/core.py call sites and the NUMBERS line in plugin/lib/sampo/lanes.py review_hold.
5. [ ] Run only the new -k tests per step; the module runs and review happen once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:29Z created
- 2026-12-01T03:44:21Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_audit.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_train.py']
## Follow-ups captured
