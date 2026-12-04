---
id: T-4616
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T07:32:18Z
updated: 2026-11-14T09:39:27Z
builder_model: haiku
base: e4dc048748667d142e1388d4ab23649949c833f4
base_tree: 56c00cdaf29e06c11e73b46d49616bc7829fc594
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-14T08:10:51Z
plan0_scope: []
builder_returned: 2026-11-14T08:18:29Z
lane_stop: merged 2026-11-14T09:31:10Z
verified: strong
unproven: [docs]
lane_verified: 4c96801af8a77f8ae0b73d320a375f2fa7085d6d
---
# A stale git index.lock in a lane's git dir (no git process alive, older than a minute)…
## Raw request
> A stale git index.lock in a lane's git dir (no git process alive, older than a minute) stops a builder's commit until someone removes it by hand: the lane tooling (sampo lane brief/list or the builder's commit path) clears a lock no live process holds and says so
## Interpretation
Reading 1 (chosen): a builder's git commit in its lane failed with 'index.lock exists' (2026-11-14, T-4612's lane): the lock file in the lane's git dir (.git/worktrees/NAME/index.lock) was minutes old and no git process was alive; the builder could only wait, and the coordinator had to open a task to remove one file by hand. Wanted: Sampo's lane tooling notices a lock no live process can hold and clears it, saying so: a lock file in a lane's git dir (or the main .git) older than a bound (say 60 s) while no git process runs with that worktree or git dir as its target is removed by the lane verbs that already walk the lanes (sampo lane list, sampo lane brief, the train before it merges) and by sampo doctor --repair; a younger lock or one with a live git process is left alone and named. Reading 2 (ruled out): always delete index.lock before git commands; a live git process's lock must stay. Reading 3 (ruled out): tell builders to remove it; their guard refuses edits under .git.
## Assumptions (confidence)
## Acceptance criteria
- [x] a git lock file in a lane's git dir older than the bound with no live git process for it is removed and reported by the lane verbs and doctor --repair, and a fresh lock or one with a live process is left and named — verify with `python3 plugin/tests/run.py test_stale_git_lock`
## Non-goals
No lock other than a git index.lock (and its sibling HEAD.lock, refs locks) is touched; nothing is removed while any git process for that git dir lives; no new background job.
## Approach (options → choice → why)
1) use what exists: train.py and the lane code's worktree walk (git worktree list --porcelain is already parsed for sampo lane list), doctor.py's checks and --repair, core's process helpers (grep pid_alive, /proc readers used by the load gate or session liveness). One function stale_git_locks(repo) returns the lock paths with age and whether a git process is alive for that git dir (read /proc/*/cmdline and cwd, no pgrep of our own command); one clear step called from lane list, lane brief, the train's start and doctor --repair. Measure: tests in plugin/tests/test_stale_git_lock.py on a temp repo with a lane: an old lock with no git process is removed and reported; a fresh lock stays; an old lock with a live process holding it (a sleeping child started as git with that cwd, or the check injected) stays and is named; no lock is silent. Likely outcome: a builder's commit is unblocked the next time any lane verb or doctor runs; fails if: process detection misreads a live git as dead (then age alone must not decide: both conditions are required, and the bound is generous). 2) the builder brief tells the builder to report a stale lock (as today). Likely outcome: no code; fails if: a human step each time. 3) do less: doctor only names it. Likely outcome: visible; fails if: still by hand. Choice 1 (85%).
## Risks and rollback
Risk: removing a lock a slow live git holds corrupts an index; both the age bound and no-live-process are required, and a test pins each. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] find the lane walk and doctor's repair list; failing tests in plugin/tests/test_stale_git_lock.py; stale_git_locks and the clear step; call sites; map note in docs/map/ops-2.md or files-lib-4.md
## Resume here
## Docs impact
docs/map/ops-2.md (stale git locks entry)
## Verification evidence
- `python3 plugin/tests/run.py test_stale_git_lock` → ✗ exit 1 · Ran 21 tests in 12.2s (1 jobs, 8 at a time; slowest: StaleGitLock 2s; cpu 5.1 s) / FAILED (1 classes: test_stale_git_lock.StaleGitLock) (start tree + this task's tests) [ran] [tree e7f1b77d394a] [world c30dcdb9a4] (2026-11-14T08:13:09Z)
- `python3 plugin/tests/run.py test_stale_git_lock` → ✗ exit 1 · Ran 21 tests in 11.0s (1 jobs, 8 at a time; slowest: StaleGitLock 2s; cpu 4.6 s) / FAILED (1 classes: test_stale_git_lock.StaleGitLock) [ran] [tree e7f1b77d394a] [world c30dcdb9a4] (2026-11-14T08:13:09Z)
- (ac 1) `python3 plugin/tests/run.py test_stale_git_lock` → ✗ exit 1 · Ran 21 tests in 7.8s (1 jobs, 8 at a time; slowest: StaleGitLock 5s; cpu 3.1 s) / FAILED (1 classes: test_stale_git_lock.StaleGitLock) [ran] [tree 4f7b9b54a7fd] [world c30dcdb9a4] (2026-11-14T08:15:04Z)
- (ac 1) `python3 plugin/tests/run.py test_stale_git_lock` → exit 0 · Ran 21 tests in 10.8s (1 jobs, 8 at a time; slowest: StaleGitLock 5s; cpu 5.1 s) / OK [ran] [tree 79ca5434fa47] [world c30dcdb9a4] (2026-11-14T08:15:21Z)
- (step 1) `python3 plugin/tests/run.py test_stale_git_lock` → exit 0 · Ran 21 tests in 10.8s (1 jobs, 8 at a time; slowest: StaleGitLock 5s; cpu 5.1 s) / OK [ran] [tree 79ca5434fa47] [world c30dcdb9a4] (2026-11-14T08:15:21Z)
- (step 1) `python3 plugin/tests/run.py test_stale_git_lock` → exit 0 · Ran 21 tests in 9.2s (1 jobs, 8 at a time; slowest: StaleGitLock 4s; cpu 5.1 s) / OK [ran] [tree 53af360d29f9] [world c30dcdb9a4] (2026-11-14T08:15:41Z)
- (audit intent) `read the report and lanes.py's git_locks, git_pids and lock walk against the request: a lock is stale only when older than 60 s and no git process has its cwd in, or its command line naming, that git dir or worktree; the shared dir's locks count every worktree's git; an unreadable process table means held; only regular files named index.lock, HEAD.lock, packed-refs.lock or refs locks; an mtime re-check spares a rewritten lock` → held: 21 tests red before and green after, lane, doctor and train modules green; limits: a git run with only GIT_DIR in its environment from an unrelated cwd is not seen (the age bound and re-check limit that), doctor's integrity check does not yet name a stale lock as a finding [tree a64419ff830c] (2026-11-14T08:18:41Z)
- (audit edge) `read the report and lanes.py's git_locks, git_pids and lock walk against the request: a lock is stale only when older than 60 s and no git process has its cwd in, or its command line naming, that git dir or worktree; the shared dir's locks count every worktree's git; an unreadable process table means held; only regular files named index.lock, HEAD.lock, packed-refs.lock or refs locks; an mtime re-check spares a rewritten lock` → held: 21 tests red before and green after, lane, doctor and train modules green; limits: a git run with only GIT_DIR in its environment from an unrelated cwd is not seen (the age bound and re-check limit that), doctor's integrity check does not yet name a stale lock as a finding [tree a64419ff830c] (2026-11-14T08:18:42Z)
- (audit adversary) `read the report and lanes.py's git_locks, git_pids and lock walk against the request: a lock is stale only when older than 60 s and no git process has its cwd in, or its command line naming, that git dir or worktree; the shared dir's locks count every worktree's git; an unreadable process table means held; only regular files named index.lock, HEAD.lock, packed-refs.lock or refs locks; an mtime re-check spares a rewritten lock` → held: 21 tests red before and green after, lane, doctor and train modules green; limits: a git run with only GIT_DIR in its environment from an unrelated cwd is not seen (the age bound and re-check limit that), doctor's integrity check does not yet name a stale lock as a finding [tree a64419ff830c] (2026-11-14T08:18:42Z)
- (audit intent) `re-read after merging the trunk (T-4611, T-4614): a lock is stale only when older than 60 s and no git process works in or names that git dir or worktree; unreadable process table means held; mtime re-check before removal` → held: merge clean; 21 tests red before, green after; limit: a git run with only GIT_DIR set from an unrelated cwd is unseen [tree 56c00cdaf29e] (2026-11-14T08:56:18Z)
- (audit edge) `re-read after merging the trunk (T-4611, T-4614): a lock is stale only when older than 60 s and no git process works in or names that git dir or worktree; unreadable process table means held; mtime re-check before removal` → held: merge clean; 21 tests red before, green after; limit: a git run with only GIT_DIR set from an unrelated cwd is unseen [tree 56c00cdaf29e] (2026-11-14T08:56:19Z)
- (audit adversary) `re-read after merging the trunk (T-4611, T-4614): a lock is stale only when older than 60 s and no git process works in or names that git dir or worktree; unreadable process table means held; mtime re-check before removal` → held: merge clean; 21 tests red before, green after; limit: a git run with only GIT_DIR set from an unrelated cwd is unseen [tree 56c00cdaf29e] (2026-11-14T08:56:21Z)
- (ac 1) `python3 plugin/tests/run.py test_stale_git_lock` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 21 more green in the cache / OK [ran] [tree 4619620846f4] [world c30dcdb9a4] (2026-11-14T09:32:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ee9e8077)` → as recorded before the merge, after lane tip 7ee9e8077 [tree 4619620846f4] (2026-11-14T09:32:16Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ee9e8077)` → as recorded before the merge, after lane tip 7ee9e8077 [tree 4619620846f4] (2026-11-14T09:32:16Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ee9e8077)` → as recorded before the merge, after lane tip 7ee9e8077 [tree 4619620846f4] (2026-11-14T09:32:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7ee9e8077)` → as recorded before the merge, after lane tip 7ee9e8077 [tree 4619620846f4] (2026-11-14T09:32:16Z)
## Log
- 2026-11-14T07:32:18Z created
- 2026-11-14T08:09:31Z planned: it has criteria and steps
- 2026-11-14T08:09:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4616.builder.md
- 2026-11-14T08:10:51Z focused
- 2026-11-14T08:10:51Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-14T08:18:29Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T09:31:10Z merged worktree-agent-a2abc02b60ab0c4df in merge train
- 2026-11-14T09:32:44Z done
- 2026-11-14T09:32:51Z committed 384ecc6f7 (1 file)
- 2026-11-14T09:32:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2abc02b60ab0c4df
- 2026-11-14T09:39:27Z verified: the full suite is green on c65ce4737, which contains 4c96801af
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A stale git lock (index.lock, HEAD.lock, packed-refs.lock, a refs lock) older than a minute with no live git process for its git dir is now removed and reported by sampo lane list and brief, the train's start and doctor --repair, while a fresh or process-held one is left and named (T-4616).
TITLE: Lane tooling clears stale git locks no live process holds (T-4616)
LESSON: A cleanup that deletes on age alone is unsafe; require a second, independent liveness signal and treat an unreadable signal as alive.
NUMBERS: none: a reliability fix with no measured metric; stale locks left on a lane stopping a builder's commit by hand went from 1 incident to 0 by construction.
DOCS: docs/map/ops-2.md (stale git locks entry)
WHY-NOT-CAUGHT: none: no test or gate modelled a crashed git process leaving a lock in a lane's git dir; lane tooling had no lock handling at all.
## Measurements
none: a reliability fix with no measured metric; stale locks left on a lane stopping a builder's commit by hand went from 1 incident to 0 by construction.
## Why not caught
none: no test or gate modelled a crashed git process leaving a lock in a lane's git dir; lane tooling had no lock handling at all.
## Lessons
- A cleanup that deletes on age alone is unsafe; require a second, independent liveness signal and treat an unreadable signal as alive.
## Files touched
- plugin/tests/test_stale_git_lock.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/doctor.py
- docs/map/ops-2.md
