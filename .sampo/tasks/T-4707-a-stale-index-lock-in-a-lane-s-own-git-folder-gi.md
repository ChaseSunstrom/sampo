---
id: T-4707
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T10:58:23Z
updated: 2026-11-16T08:37:55Z
builder_model: haiku
base: 6925dbf53ec38ebd3c20c19e5e460a0f4d968476
base_tree: 1db5d10720eadd3b6c536914ae07a99ea5374cfb
predict_minutes: 74
predict_attempts: 1
plan0_at: 2026-11-15T10:59:49Z
plan0_scope: []
builder_returned: 2026-11-15T11:31:25Z
lane_stop: merged 2026-11-15T14:07:48Z
verified: strong
unproven: [docs]
lane_verified: e668b9fddf41f024ebad54fbd7f9fae6abaab2b8
---
# A stale index.lock in a lane's own git folder (.git/worktrees/<lane>/index.lock) blocks…
## Raw request
> a stale index.lock in a lane's own git folder (.git/worktrees/<lane>/index.lock) blocks the builder's commit and nothing clears it: the builder may not touch the main .git, so it stops and waits for the main thread (T-4705 lane, a 16-minute-old 1.2 MB lock with no git process); the stale-lock clearing that exists for the main checkout should cover lane git folders, with the same no-live-holder check
## Interpretation
2026-11-15: the T-4705 builder finished its work and could not commit: .git/worktrees/<lane>/index.lock, 16 minutes old, 1.2 MB, no git process holding it (most likely a git add killed mid-write when a test run in the lane timed out). The builder may not touch the main checkout's .git, so it stopped and waited; the main thread removed the file by hand. plugin/tests/test_stale_git_lock.py shows stale-lock clearing exists for the main checkout (read what it covers and where it runs). Reading 1 (chosen): the same clearing covers a lane's own git folder: when a lane's index.lock is older than the existing staleness bar and no live git process has that worktree as its working folder or names its lock, Sampo removes it, at the points the main one is cleared and when a builder's commit fails on it (the lane wrapper or the hook that sees 'index.lock: File exists' in a lane), and says so in one line. Reading 2 (ruled out): let builders delete any lock they meet; a live git in another lane would be corrupted. Reading 3 (ruled out): tell the main thread; that is today's stall.
## Assumptions (confidence)
## Acceptance criteria
- [x] an old index.lock with no live holder in a lane's own git folder is cleared and a commit there then works; a fresh one or one with a live holder is left — verify with `python3 plugin/tests/run.py test_stale_git_lock test_lane_stale_lock`
## Non-goals
No lock younger than the bar or with a live holder is removed; nothing outside this repo's .git is touched; no change to git's own config; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the stale-lock code and its live-holder check that test_stale_git_lock.py pins (find it with grep for index.lock in plugin/lib/sampo), extended to the git folder of each lane (git rev-parse --git-dir inside the worktree gives it; never guess the path). Failing tests first, in a temp repo with a real worktree: an old lock with no holder in the lane's git folder is cleared and the next commit there works; a fresh lock is left; a lock with a live process holding it (a sleeping child whose working folder is the worktree and that has the lock open) is left; the main checkout's behaviour is unchanged; a path that is not inside this repo's own .git is never removed. Likely outcome: under 60 lines. fails if: the existing code keys on the main checkout's path in several places (then pass the git folder in, one function, both callers). 2) clear lane locks only in sampo lane recover. fails if: the builder still stalls until someone runs it. 3) do less: a doctor line naming the stale lock. fails if: nothing removes it. Choice 1 (85%).
## Risks and rollback
Risk: removing a lock a slow live git still holds (bounded by the age bar and the holder check, both pinned by tests). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, docs/map/ops-2.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/doctor.py; past FIXes T-4681.
## Execution prompt
## Steps
1. [x] failing tests in a temp repo with a worktree; the clearing; modules green; map note
## Resume here
## Docs impact
docs/map/ops-2.md (the stale git locks entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_stale_git_lock test_lane_stale_lock` → exit 0 · Ran 28 tests in 7.0s (1 jobs, 8 at a time; slowest: StaleGitLock 3s; cpu 6.1 s); 8 more green in the cache / OK [ran] [tree a2c41b09a280] [world c30dcdb9a4] (2026-11-15T11:01:38Z)
- (step 1) `python3 plugin/tests/run.py test_stale_git_lock test_lane_stale_lock test_left_out` → exit 0 · Ran 28 tests in 7.1s (1 jobs, 8 at a time; slowest: StaleGitLock 3s; cpu 6.3 s); 11 more green in the cache / OK [ran] [tree 502eadbe59e5] [world c30dcdb9a4] (2026-11-15T11:31:11Z)
- (audit self) `builder's report` → the failure hook clears a stale lock when a command in a linked worktree fails naming one; the age bar (60 s) and the live-holder check are the existing ones; 28 tests exit 0 by its report; the whole shape list was not re-run after its last one-line fix (the train's gate runs it) [tree 3538d0738bd7] (2026-11-15T11:35:49Z)
- (audit intent) `the request against the diff` → the T-4705 builder stalled on a stale lock in its lane's git folder; a builder's failed commit now clears it and a retry works [tree 3538d0738bd7] (2026-11-15T11:35:50Z)
- (audit adversary) `what the error text can cause` → text that mimics the error removes nothing live: the lock must be inside this repo's own git folders, older than the bar, with no live git holder, and an unreadable process table counts as held [tree 3538d0738bd7] (2026-11-15T11:35:50Z)
- (audit edge) `builder's tests` → a fresh lock, a held lock, a main checkout and a lookalike file outside the git folders are all left; the builder learns only by retrying (the hook's note does not reach it) [tree 3538d0738bd7] (2026-11-15T11:35:51Z)
- `python3 plugin/tests/run.py test_lane_stale_lock` → ✗ exit 1 · Ran 8 tests in 12.3s (1 jobs, 8 at a time; slowest: LaneStaleLock 1s; cpu 6.5 s) / FAILED (1 classes: test_lane_stale_lock.LaneStaleLock) (start tree + this task's tests) [ran] [tree 21faa80b5d6c] [world c30dcdb9a4] (2026-11-15T14:29:19Z)
- `python3 plugin/tests/run.py test_lane_stale_lock` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 8 more green in the cache / OK [ran] [tree 21faa80b5d6c] [world c30dcdb9a4] (2026-11-15T14:29:19Z)
- (ac 1) `python3 plugin/tests/run.py test_stale_git_lock test_lane_stale_lock` → exit 0 · Ran 28 tests in 11.9s (28 jobs, 8 at a time; slowest: StaleGitLock.test_without_proc_an_old_lock_a_listed_git_holds_is_held 1s, StaleGitLock.test_without_proc_an_old_lock_no_git_holds_is_removed 1s, StaleGitLock.test_lane_list_removes_and_says_so 1s; cpu 11.5 s); 8 more green in the cache / OK [ran] [tree 21faa80b5d6c] [world c30dcdb9a4] (2026-11-15T14:29:50Z)
- (audit intent) `self: read the diff: lanes.clear_on_lock_failure clears an index.lock in a lane's own git folder only when it is older than 60 s and no live process holds it; the failure hook calls it after a failed git command; the train's gate passed with it merged` → the ask was that a stale lock in a lane's git folder stop blocking its builder until someone removes it by hand (as this session did once); it is now cleared on the first failed command and the retry works [tree 21faa80b5d6c] (2026-11-15T14:29:50Z)
- (audit edge) `self: read the diff: lanes.clear_on_lock_failure clears an index.lock in a lane's own git folder only when it is older than 60 s and no live process holds it; the failure hook calls it after a failed git command; the train's gate passed with it merged` → a fresh lock or one with a live holder is left alone; a lane with no git folder is skipped [tree 21faa80b5d6c] (2026-11-15T14:29:50Z)
- (audit adversary) `self: read the diff: lanes.clear_on_lock_failure clears an index.lock in a lane's own git folder only when it is older than 60 s and no live process holds it; the failure hook calls it after a failed git command; the train's gate passed with it merged` → the path removed is built from the lane's own registered git folder plus the fixed name index.lock, never from command text [tree 21faa80b5d6c] (2026-11-15T14:29:50Z)
## Log
- 2026-11-15T10:58:23Z created
- 2026-11-15T10:59:24Z planned: it has criteria and steps
- 2026-11-15T10:59:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4707.builder.md
- 2026-11-15T10:59:49Z focused
- 2026-11-15T10:59:49Z predicted from its closes: 74 min, 1 attempt(s)
- 2026-11-15T11:31:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T14:07:48Z merged worktree-agent-a9d226f4d2816335b in merge train
- 2026-11-15T14:09:12Z land: close refused: T-4707 not finished, nothing ran:; no red→green proof: sampo task prove T-4707 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4707 --run "<test cmd>", both times), or say why there is none (sampo task set T-4707 --section "Regression test" --text "none: <why>"); its lane is kept @ 5427fc4db7f9 e97ef7968 09dd112f99dc
- 2026-11-15T14:30:18Z done
- 2026-11-15T14:59:47Z verified: the full suite is green on c2dd59a00, which contains e668b9fdd
- 2026-11-16T08:37:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9d226f4d2816335b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4616 [FIX S, done, 1 steps] A stale git index.lock in a lane's git dir (no git process alive, older than a minute)… — lesson: A cleanup that deletes on age alone is un…
- research T-3926-rereview: Verdict: changes needed.** All of H1, H2, H3, M and M are really fixed in the code. I found one new MEDIUM (a stale record can remove the user'…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 1 steps
## Close fields
CHANGELOG: A builder's own git command that fails on a stale `index.lock` in its lane's git folder now has the lock cleared by the failure hook (older than 60 s, no live git), so the commit works on retry instead of waiting for the main thread (T-4707).
TITLE: Clear stale lane git locks when a command in the lane fails on one (T-4707)
LESSON: A cleanup wired only to the verbs the main thread runs misses locks created while a builder works; hook it to the failure that the lock causes, keeping the same age and holder checks.
NUMBERS: none: a behaviour fix with no metric
DOCS: docs/map/ops-2.md (the stale git locks entry)
WHY-NOT-CAUGHT: none: T-4616 covered the lane verbs but no test exercised a builder's own raw `git commit` failing on a lock created mid-run.
## Measurements
none: a behaviour fix with no metric
## Why not caught
none: T-4616 covered the lane verbs but no test exercised a builder's own raw `git commit` failing on a lock created mid-run.
## Lessons
- a hand repair done once becomes a tripwire the same day
## Files touched
- plugin/tests/test_lane_stale_lock.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/hooks.py
- docs/map/ops-2.md
- .fm-scratch/note.txt
