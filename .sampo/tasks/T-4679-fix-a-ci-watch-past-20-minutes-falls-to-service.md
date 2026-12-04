---
id: T-4679
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T23:04:30Z
updated: 2026-11-16T08:37:52Z
inferred_deps: [T-4670]
inferred_why: T-4670: named in its request
group: drive idle and wait timers
builder_model: haiku
base: cf3319e7150b2b6d8c04b8ef8de6de2643bd4970
base_tree: 771026a2b0521fd11e43ba01d3daf24a0289fd5c
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-15T06:23:59Z
plan0_scope: []
builder_returned: 2026-11-15T06:27:02Z
lane_stop: merged 2026-11-15T10:05:00Z
lane_verified: b79c4337ac2f7cd68c83ae979450e38d5a79557d
verified: strong
unproven: [docs]
---
# FIX: a CI watch past 20 minutes falls to 'service' in the drive while the wait timer…
## Raw request
> FIX: a CI watch past 20 minutes falls to 'service' in the drive while the wait timer (T-4670) now gives it 60 minutes: one table of a job kind's typical time, read by both (noticed by T-4670's builder)
## Interpretation
Reading 1 (chosen): T-4670 (landed 2026-11-14; read plugin/lib/sampo/hooks.py: job_kind, job_limit, JOB_TYPICAL_MIN, _runs_ci_watch) gave the wait timer a typical time per kind of background job (a close 60 minutes, a CI watch 30; called stuck at twice that). The drive's own reading of a waited-on job (grep for where a background job is demoted to 'service' after a fixed number of minutes, about 20, so the drive stops waiting on it and pushes the session on) still uses its own fixed figure: a CI watch past 20 minutes falls to 'service' in the drive while the timer allows it 60. Wanted: one table of a job kind's typical time that both read, so the two never disagree; the drive's demotion uses the kind's limit from that table; kinds with no entry keep today's figure. Reading 2 (ruled out): raise the drive's figure to 60 for everything; an unknown long job would hold the drive three times longer. Reading 3 (ruled out): copy the table into the drive; two copies drift, which is this bug.
## Assumptions (confidence)
## Acceptance criteria
- [x] the drive's demotion of a waited-on job reads the same per-kind table as the wait timer: a CI watch or close inside its limit is still waited on, past it demoted, an unknown job unchanged — verify with `python3 plugin/tests/run.py test_drive_job_table test_drive_wait_requeue`
## Non-goals
No change to the typical times themselves or to how a job's kind is read; no word lists; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: JOB_TYPICAL_MIN, job_kind and job_limit from T-4670 and the drive's demotion code. Measure: failing tests first: a CI watch (known by its own ci-watch verb, as T-4670 reads it) waited on for 25 minutes is still a job the drive waits on (red today), and past its table limit it is demoted; a close likewise; an unknown job is demoted at today's figure (the pin); a test asserts the drive and the timer read the same table (one object, not equal numbers). Then test_drive_wait_requeue and the drive's own test modules green. Likely outcome: under 40 lines; fails if: the demotion reads a job description with no command (then the kind is unknown and today's figure stays, said in the report). 2) do less: a comment naming the mismatch. fails if: the drive keeps dropping a CI watch early. Choice 1 (90%).
## Risks and rollback
Risk: the drive waits longer on a hung CI watch (bounded by the table's limit, twice the typical time). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests; the drive reads the table; modules green; map note
## Resume here
## Docs impact
docs/map/files-lib-4.md (the T-4644 line gained the T-4679 clause and its test module)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_drive_job_table test_drive_wait_requeue` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 37 more green in the cache / OK [ran] [tree f256b4e5beda] [world c30dcdb9a4] (2026-11-15T06:25:30Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_drive_job_table test_drive_wait_requeue test_drive_queued_finish` → exit 0 · Ran 51 tests in 5.6s (20 jobs, 8 at a time; slowest: RepeatOffer 4s, Drive 4s, DetachedClose 3s; cpu 15.2 s) / OK [ran] [tree f256b4e5beda] [world c30dcdb9a4] (2026-11-15T06:26:50Z)
- (audit self) `read the hooks.py diff of 9027eb57c (drive_waits_on and its one call in _drive_push)` → the drive's demotion and the timer's stale check both go through job_limit over one table; a job with no kind keeps 20 minutes; the close-holding job keeps the longer of its two limits; I ran none of its tests [tree a481cde19b1d] (2026-11-15T06:27:16Z)
- (audit edge) `what changes for a session` → a close of another task is now waited on for up to 2 hours (was 20 minutes) and a CI watch 60: a hung one holds the drive that long, bounded by the table; the patched-table test never reaches the live hook subprocess [tree a481cde19b1d] (2026-11-15T06:27:16Z)
- (audit adversary) `whether a job can lengthen its own wait` → no: the kind comes from the command's own verb as in T-4670 (not from description text), the table is code, and the longest wait is 2 hours [tree a481cde19b1d] (2026-11-15T06:27:16Z)
- `python3 plugin/tests/run.py test_drive_job_table` → ✗ exit 1 · Ran 9 tests in 18.3s (2 jobs, 8 at a time; slowest: Drive 5s, Table 0s; cpu 8.0 s) / FAILED (2 classes: test_drive_job_table.Drive, test_drive_job_table.Table) (start tree + this task's tests) [ran] [tree 8fa7af494ab9] [world c30dcdb9a4] (2026-11-15T10:31:32Z)
- `python3 plugin/tests/run.py test_drive_job_table` → exit 0 · Ran 4 tests in 7.8s (1 jobs, 8 at a time; slowest: Table 0s; cpu 4.9 s); 5 more green in the cache / OK [ran] [tree 8fa7af494ab9] [world c30dcdb9a4] (2026-11-15T10:31:32Z)
- (ac 1) `python3 plugin/tests/run.py test_drive_job_table test_drive_wait_requeue` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 37 more green in the cache / OK [ran] [tree 8fa7af494ab9] [world c30dcdb9a4] (2026-11-15T10:31:46Z)
- (audit intent) `self: read the diff: hooks.drive_waits_on reads job_limit and JOB_TYPICAL_MIN, the same objects the wait timer reads; an unknown job keeps the old figure; the train's gate passed with it merged` → the ask was one table for the drive and the wait timer so a CI watch inside its limit is still waited on; the test asserts both read the same object [tree 8fa7af494ab9] (2026-11-15T10:31:46Z)
- (audit edge) `self: read the diff: hooks.drive_waits_on reads job_limit and JOB_TYPICAL_MIN, the same objects the wait timer reads; an unknown job keeps the old figure; the train's gate passed with it merged` → a job with no command text is an unknown kind and is demoted at the old figure [tree 8fa7af494ab9] (2026-11-15T10:31:46Z)
- (audit adversary) `self: read the diff: hooks.drive_waits_on reads job_limit and JOB_TYPICAL_MIN, the same objects the wait timer reads; an unknown job keeps the old figure; the train's gate passed with it merged` → a hung CI watch holds the drive at most to twice its typical time, then it is demoted as before [tree 8fa7af494ab9] (2026-11-15T10:31:46Z)
- (audit self) `self: read the diff: hooks.drive_waits_on reads job_limit and JOB_TYPICAL_MIN, the same objects the wait timer reads; an unknown job keeps the old figure; the train's gate passed with it merged` → no findings [tree 8fa7af494ab9] (2026-11-15T10:31:46Z)
## Log
- 2026-11-14T23:04:30Z created
- 2026-11-15T06:23:44Z planned: it has criteria and steps
- 2026-11-15T06:23:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4679.builder.md
- 2026-11-15T06:23:59Z focused
- 2026-11-15T06:23:59Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-15T06:27:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T10:05:00Z merged worktree-agent-ada332fab7fb489e3 in merge train
- 2026-11-15T10:09:19Z verified: the full suite is green on 7d0e6b68a, which contains b79c4337a
- 2026-11-15T10:09:51Z land: close refused: T-4679 not finished, nothing ran:; no red→green proof: sampo task prove T-4679 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4679 --run "<test cmd>", both times), or say why there is none (sampo task set T-4679 --section "Regression test" --text "none: <why>"); its lane is kept @ 04ee85709950 9027eb57c abd2340552af
- 2026-11-15T10:32:06Z done
- 2026-11-16T08:37:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ada332fab7fb489e3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4670 [FIX S, done, 1 steps] FIX: the drive's 'waits for background work' stop lets a session sit idle although its… — lesson: A once-per-session offer plus a said-once…
- T-4644 [FIX M, done, 1 steps] Drive's stop hook keeps telling a session to run 'sampo task finish ID' while a… — lesson: A time-based demotion of long jobs must not appl…
- T-4611 [FIX M, done, 1 steps] The drive lets a session end its turn to wait for one background job ('the drive waits… — lesson: A fallback that exists for the common cas…
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
## Close fields
CHANGELOG: The drive's demotion of a waited-on job to a service now reads the wait timer's per-kind table of typical times (a CI watch is waited on for 60 minutes, a close for 2 hours, a job of no kind 20), so the two never disagree (T-4679).
TITLE: The drive's service demotion reads the wait timer's per-kind job table (T-4679)
LESSON: When two readers of one fact each carry a figure, give them one function over one table and test that both flip together under a patched table, not that their numbers match today.
NUMBERS: none: a correctness fix with no metric.
DOCS: docs/map/files-lib-4.md (the T-4644 line gained the T-4679 clause and its test module)
WHY-NOT-CAUGHT: T-4670's tests covered only the timer's side of the wait, so the drive's own fixed 20 minutes was never compared with it; a test that patched the table and watched both readers would have caught it.
## Measurements
none: a correctness fix with no metric.
## Why not caught
T-4670's tests covered only the timer's side of the wait, so the drive's own fixed 20 minutes was never compared with it; a test that patched the table and watched both readers would have caught it.
## Lessons
- two readers of one threshold need one table, asserted by identity, not two equal numbers
## Files touched
- plugin/tests/test_drive_job_table.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_drive_queued_finish.py
- docs/map/files-lib-4.md
