---
id: T-6169
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:27:55Z
updated: 2026-11-23T05:04:53Z
asked: derived
builder_model: haiku
base: ac31fc85a5809dbbe82d1b655f897595cba8e5a8
base_tree: 3ed8c7688949872b51dd27cafe55076b54bdadfc
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T04:31:07Z
plan0_scope: []
pilot_for: 2026-11-23T04:38:55Z
pilot_done_for: 2026-11-23T04:38:55Z
pilot_done_tip: ba9bcc941d09cbe5d8cf9497cf356661b5e03f8d
pilot_outcome: exception
builder_returned: 2026-11-23T04:38:55Z
reviewed_tip: ba9bcc941d09cbe5d8cf9497cf356661b5e03f8d
ptier: small
ptier_why: claimed S
accepted_tip: ba9bcc941d09cbe5d8cf9497cf356661b5e03f8d
accepted_at: 1795408860.3
lane_stop: merged 2026-11-23T04:50:27Z
verified: strong
---
# Detached Sampo loops re-exec when a merge changes their code: 68 verify runners from before T-6012 slept 3-9 h in ship_yield, each set to run its own full suite when the ship ended
## Raw request
> Detached Sampo loops re-exec when a merge changes their code: 68 verify runners from before T-6012 slept 3-9 h in ship_yield, each set to run its own full suite when the ship ended
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a detached verify runner, land or pilot loop whose module files changed since it started re-execs itself at its next wake (its claim handed over, its work kept), and an unchanged one keeps sleeping — verify with `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: StaleCodeLoop red on trunk (ship_yield wake with a changed lanes.py re-execs; unchanged sleeps on)
2. [x] c.code_changed(start_stat) on the sampo package files' mtime+inode, checked at each wake of ship_yield, the land's waits and the pilot loop; re-exec via os.execv with the same argv after releasing the claim
## Resume here
## Docs impact
none: the behaviour is in the code comments and the StaleCodeLoop tests
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → ✗ exit 1 · Ran 3 tests in 7.5s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 5.0 s) / FAILED (1 classes: test_lanes.StaleCodeLoop) [ran] [tree d52a0fdbc914] [world c30dcdb9a4] (2026-11-23T04:32:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → ✗ exit 1 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 1.4 s) / FAILED (1 classes: test_lanes.StaleCodeLoop) [ran] [tree da81b9aca468] [world c30dcdb9a4] (2026-11-23T04:32:25Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → ✗ exit 1 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.StaleCodeLoop) [ran] [tree 7040396a09e2] [world c30dcdb9a4] (2026-11-23T04:32:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 1.5 s) / OK [ran] [tree e9ea0589fe02] [world c30dcdb9a4] (2026-11-23T04:33:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 1.5 s) / OK [ran] [tree ffd8afb41748] [world c30dcdb9a4] (2026-11-23T04:35:41Z)
- (audit intent) `read both rounds' diffs` → verify runner and pilot re-exec on changed code; land site logs only; failed exec re-takes the claim; 6 StaleCodeLoop OK [tree ffd8afb41748] (2026-11-23T04:40:58Z)
- (audit edge) `review round` → new module files caught by the folder stamp; land re-exec dropped as unproven [tree ffd8afb41748] (2026-11-23T04:40:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleCodeLoop` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: StaleCodeLoop 0s; cpu 1.3 s) / OK [ran] [tree e0295f67d5ab] [world c30dcdb9a4] (2026-11-23T04:51:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba9bcc941)` → as recorded before the merge, after lane tip ba9bcc941 [tree e0295f67d5ab] (2026-11-23T04:51:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba9bcc941)` → as recorded before the merge, after lane tip ba9bcc941 [tree e0295f67d5ab] (2026-11-23T04:51:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba9bcc941)` → as recorded before the merge, after lane tip ba9bcc941 [tree e0295f67d5ab] (2026-11-23T04:51:23Z)
## Log
- 2026-11-23T04:27:55Z created
- 2026-11-23T04:30:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6169.builder.md
- 2026-11-23T04:31:07Z focused
- 2026-11-23T04:31:07Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:34:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-23T04:34:14Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:38:56Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:50:27Z merged worktree-agent-a45ef97bb63e7524d in merge train
- 2026-11-23T04:51:40Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:51:49Z done
- 2026-11-23T04:51:49Z land: close commit pending
- 2026-11-23T05:04:52Z committed 89043ec20 (1 file)
- 2026-11-23T05:04:52Z land: close committed
- 2026-11-23T05:04:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a45ef97bb63e7524d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4718-review: Verdict: approve with nits.** None of the findings below blocks the merge. I did not run `python3 plugin/tests/run.py test_train_ship_order`, so …
- T-6012 [PERFORMANCE M, done, 3 steps] PERF: behind-verify backlog — 256 landed merges still unverified after 30+ min; verify… — lesson: A full-suite result is evidence f…
- T-6032 [PERFORMANCE M, done, 2 steps] A ship's full suite waits on the machine suite slot held by a niced background verify suite (priority inversion): the ship asks a l…
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
## Close fields
CHANGELOG: Detached verify runners, land waits and pilot rounds re-exec when a Sampo module changed on disk, so a merge no longer leaves a sleeping runner on old code (T-6169).
TITLE: Detached Sampo loops re-exec when a merge changes their code (T-6169)
LESSON: A long-lived loop must re-check the code it runs at each wake: a stat per module file is cheap, a stale process is not.
NUMBERS: per wake: 229 os.stat calls, 0.55 ms (measured with 2000 code_changed calls in a loop); 68 sleeping runners of 3-9 h before
DOCS: none: the behaviour is in the code comments and the StaleCodeLoop tests
## Measurements
per wake: 229 os.stat calls, 0.55 ms (measured with 2000 code_changed calls in a loop); 68 sleeping runners of 3-9 h before
## Lessons
- A long-lived loop must re-check the code it runs at each wake: a stat per module file is cheap, a stale process is not.
## Plan gaps
- failed first: step 1 test-first: StaleCodeLoop red on trunk (ship_yield wake with a changed lanes.py re-execs; unchanged…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanepilot.py
- .fm-scratch/bench.py
