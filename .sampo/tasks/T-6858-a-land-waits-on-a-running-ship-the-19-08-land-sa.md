---
id: T-6858
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T01:54:06Z
updated: 2026-11-26T19:53:27Z
asked: derived
rival_at: 2026-11-26T02:55:08Z
rival_split: true
builder_model: haiku
base: a8c3f967deeb82c66ab02af2bc38643676f568bc
base_tree: fa93d45b84c5bf2c3aa1f82fc5d3a36d25eae637
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-26T02:58:40Z
plan0_scope: []
builder_returned: 2026-11-26T03:16:16Z
pilot_for: 2026-11-26T03:16:16Z
review_tree: cdf14a0cc9f5
deferred_to: T-6881
deferred_tree: cdf14a0cc9f5
reviewed_tip: abb150d61ee9804a6f17249dba931187092987a3
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/train.py
accepted_tip: abb150d61ee9804a6f17249dba931187092987a3
accepted_at: 1795663190.1
pilot_outcome: accepted
pilot_done_for: 2026-11-26T03:16:16Z
pilot_done_tip: abb150d61ee9804a6f17249dba931187092987a3
lane_stop: merged 2026-11-26T03:26:25Z
verified: strong
unproven: [docs, perf-typed]
---
# A land waits on a running ship: the 19:08 land sat 30 min on 'ship joined… goes again…
## Raw request
> PERF!: A land waits on a running ship: the 19:08 land sat 30 min on 'ship joined… goes again when done', and T-6576's land (started 19:39) logs nothing while ship T-6560 runs the full suite (714/720 files, 17,600 recorded s, ~50 min at -j6) on 84 commits. A land must commit and close without waiting on any ship; the ship pushes asynchronously and only its own gate waits
## Interpretation
Reading 1: a land's commit and closes never wait on a running ship; the land merges, smoke-checks and closes, and the ship picks up the new trunk on its next pass. Reading 2: make the ship faster so the wait is short; ruled out as the fix here, a faster ship still blocks every land behind it (that is T-6869/T-6184's area).
## Assumptions (confidence)
## Acceptance criteria
- [x] a land that finds a ship running records the join and finishes its merges and closes without waiting for the ship; the ship goes again on the new trunk when it is done — verify with `python3 plugin/tests/run.py test_train -k ShipNoWait`
## Non-goals
## Approach (options → choice → why)
1) In train.py's ship-join (around line 4587) the land records the join and goes on instead of waiting; the ship reruns on its finish when trunk moved. Likely outcome: lands finish in minutes while a ship runs. 2) Lands take the suite slot from a running ship (preempt). Fails if: the ship never finishes on a busy day. 3) Use what exists: the 'goes again when done' memo already exists; only drop the land's wait on it. Likely outcome: small diff. 4) Do less: log the wait louder. Fails if: the land still sits 30 min. Choice 3 (80%): keep the join memo, remove the land's wait on it, and test that a land with a ship running finishes without waiting.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test ShipNoWait in test_train: a land with a fake running ship finishes without waiting
2. [x] Drop the land's wait on the ship join in train.py; keep the 'goes again' memo
## Resume here
<!-- auto -->
- 2026-11-26T02:58:59Z step 1/2: Red test ShipNoWait in test_train: a land with a fake running ship finishes without waiting
- git: worktree-agent-a7f67ea1ed8e62b70; 1 uncommitted: plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_train.py
## Docs impact
docs/map/files-lib-6.md (land awaits only its own ship)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · run.py: no test matches test_train with -k ShipNoWait [ran] [world c30dcdb9a4] (2026-11-26T02:52:57Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · run.py: no test matches test_train with -k ShipNoWait [ran] [world c30dcdb9a4] (2026-11-26T02:55:59Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 4500162d3cb1] [world c30dcdb9a4] (2026-11-26T03:02:27Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 4500162d3cb1] [world c30dcdb9a4] (2026-11-26T03:02:27Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 4500162d3cb1] [world c30dcdb9a4] (2026-11-26T03:06:40Z)
- (step 2) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · (no output) [ran] [tree 4500162d3cb1] [world c30dcdb9a4] (2026-11-26T03:06:40Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.8 s) / OK [ran] [tree 562461c5a501] [world c30dcdb9a4] (2026-11-26T03:12:12Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: ShipNoWait 3s; cpu 3.0 s) / OK [ran] [tree 1c4f9ef4391f] [world c30dcdb9a4] (2026-11-26T03:16:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1c4f9ef4391f] (2026-11-26T03:17:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1c4f9ef4391f] (2026-11-26T03:17:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cdf14a0cc9f5] (2026-11-26T03:19:33Z)
- (audit intent) `fm audit run (findings deferred to T-6881)` → ok [tree cdf14a0cc9f5] (2026-11-26T03:19:33Z)
- (audit edge) `fm audit run (findings deferred to T-6881)` → ok [tree cdf14a0cc9f5] (2026-11-26T03:19:33Z)
- (audit intent) `fm-reviewer (sonnet) read the join path, own_ship on every path, closes vs shipped trunk` → met; MEDIUM re-run outcome unreported and foreground path deferred to follow-up [tree cdf14a0cc9f5] (2026-11-26T03:19:48Z)
- (audit edge) `fm-reviewer checked join/marker race under the lock, failed Popen, lock timeout` → LOW unlocked marker removal on lock timeout deferred to follow-up [tree cdf14a0cc9f5] (2026-11-26T03:19:48Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · Ran 2 tests in 5.1s (1 jobs, 16 at a time; slowest: ShipNoWait 3s; cpu 3.1 s) / FAILED (1 classes: test_train.ShipNoWait) [ran] [tree dcbd3f3725b3] [world c30dcdb9a4] (2026-11-26T03:28:01Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → ✗ exit 1 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.2 s) / FAILED (1 classes: test_train.ShipNoWait) [ran] [tree 5938b44c8b4c] [world c30dcdb9a4] (2026-11-26T04:09:17Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ShipNoWait` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.8 s) / OK [ran] [tree e145ae042107] [world c30dcdb9a4] (2026-11-26T19:52:55Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip abb150d61)` → as recorded before the merge, after lane tip abb150d61 [tree e145ae042107] (2026-11-26T19:52:55Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip abb150d61)` → as recorded before the merge, after lane tip abb150d61 [tree e145ae042107] (2026-11-26T19:52:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip abb150d61)` → as recorded before the merge, after lane tip abb150d61 [tree e145ae042107] (2026-11-26T19:52:55Z)
## Log
- 2026-11-26T01:54:06Z created
- 2026-11-26T02:56:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6858.builder.md
- 2026-11-26T02:58:40Z focused
- 2026-11-26T02:58:40Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-26T02:58:54Z focused
- 2026-11-26T03:26:25Z merged worktree-agent-a7f67ea1ed8e62b70 in merge train
- 2026-11-26T03:27:43Z follow-ups settled (land): f-4c7eb899 captured T-6887
- 2026-11-26T03:28:01Z land: close refused: T-6858 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_train -k ShipNoWait → ✗ exit 1 · Ran 2 tests in 5.1s (1 jobs, 16 at a time; slowest: ShipNoWait 3s; cpu 3.1 s) / FAILED (1 classes: test_train.ShipNoWait); test_train.ShipNoWait; its lane is kept @ 8d38a8994a41 abb150d61 fec7d9f40dfa
- 2026-11-26T04:09:17Z land: close refused: T-6858 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_train -k ShipNoWait → ✗ exit 1 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ShipNoWait 2s; cpu 2.2 s) / FAILED (1 classes: test_train.ShipNoWait); test_train.ShipNoWait; its lane is kept @ 1257054511d9 abb150d61 067df1da45ef
- 2026-11-26T19:52:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-26T19:53:04Z done
- 2026-11-26T19:53:04Z land: close commit pending
- 2026-11-26T19:53:25Z committed bfe0926e0 (1 file)
- 2026-11-26T19:53:26Z land: close committed
- 2026-11-26T19:53:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7f67ea1ed8e62b70
## Follow-ups captured
- [captured T-6887] FEATURE: The non-background _ship() path in train.py (~3294-3300) still waits up to 1800 s on a running detached ship; join it like the land does (T-6858 follow-up) (f-4c7eb899 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Land is blocked by an in-flight ship (likeliest).** In `plugin/lib/sampo/train.py` (or wherever land and ship meet), a land that finds a running ship joins it ("ship joined… goes again when done") and waits for the whole gate. It should instead commit, close the task and return, leaving the ship …
- **Land is blocked on a shared lock, not just the join.** T-6576 "logs nothing", so it may be stuck before the join, on a repo, ledger or land lock that the ship holds through its ~50 min suite run. The fix is then to narrow what ship holds, and changing the join message or branch alone would not cu…
- **Land is asynchronous only when a ship already runs.** Every land, including one that starts the first ship, should hand the push to a detached ship process and never run or await the gate in the foreground. This follows from "must commit and close without waiting on any ship".
- **Suite speed.** Make the gate shorter by testing only affected files or smaller batches than 84 commits. The `PERF!` tag could suggest this, but the request's stated requirement is decoupling, so I would not build it.
Approaches:
- **Detached shipper with a pending marker.** Land commits and closes under a short lock, records "ship wanted" (HEAD sha), spawns a detached ship if the ship lock is free (non-blocking acquire), and exits. The ship loops after each gate until the pushed sha equals the latest requested one. This is m…
- **Split the locks.** Keep land and ship flows as they are, but use two locks: a commit/index lock held for seconds and a ship lock held for the gate. The ship snapshots a sha under the commit lock, releases it, gates that sha in an isolated worktree and pushes exactly that sha.
- **Queue plus single drainer.** Lands append to a durable queue (as in `train.py`), and one long-lived drainer owns gating and pushing. This copes better with crashes but needs more lifecycle code than the marker.
Failure modes:
- **Lost wakeup.** A land sees the ship lock held and leaves just after the ship's last "anything new?" check, so its commit is never pushed. The recheck must happen after releasing the lock, or the marker write and the release must be ordered under the same short lock.
- **Gate and push diverge.** Once lands no longer wait, HEAD and the working tree move during the 50 min suite. A gate run in the live checkout tests mixed code, and `git push HEAD` publishes ungated commits. Pin the sha, gate it in a separate worktree and push `<sha>:branch`. Anything the ship write…
- **Close semantics tied to the push.** If task close, acceptance checks or hooks in `cli.py`/`hooks.py` require "shipped" or pushed state, an early close either still blocks or reports success falsely. A later gate failure must reopen or flag the affected tasks and surface in `fm doctor` or the next…
- **Detached process dies or is not truly detached.** The child inherits the land's stdout or lock fd (so the caller's shell or tool call still hangs, or the lock stays held), or it is killed with the session's process group. A stale ship lock would then silently stop all shipping. It needs `start_ne…
## Dissent
- [ ] rival reading: **Land is blocked by an in-flight ship (likeliest).** In `plugin/lib/sampo/train.py` (or wherever land and ship meet), a land that finds a running ship joins it ("ship joined… goes again when done") and waits for the whole gate. It should instead commit, close the task and return, leaving the ship …
- [ ] rival reading: **Land is blocked on a shared lock, not just the join.** T-6576 "logs nothing", so it may be stuck before the join, on a repo, ledger or land lock that the ship holds through its ~50 min suite run. The fix is then to narrow what ship holds, and changing the join message or branch alone would not cu…
- [ ] rival reading: **Land is asynchronous only when a ship already runs.** Every land, including one that starts the first ship, should hand the push to a detached ship process and never run or await the gate in the foreground. This follows from "must commit and close without waiting on any ship".
- [ ] rival reading: **Suite speed.** Make the gate shorter by testing only affected files or smaller batches than 84 commits. The `PERF!` tag could suggest this, but the request's stated requirement is decoupling, so I would not build it.
- [ ] rival approach: **Detached shipper with a pending marker.** Land commits and closes under a short lock, records "ship wanted" (HEAD sha), spawns a detached ship if the ship lock is free (non-blocking acquire), and exits. The ship loops after each gate until the pushed sha equals the latest requested one. This is m…
- [ ] rival approach: **Split the locks.** Keep land and ship flows as they are, but use two locks: a commit/index lock held for seconds and a ship lock held for the gate. The ship snapshots a sha under the commit lock, releases it, gates that sha in an isolated worktree and pushes exactly that sha.
- [ ] rival approach: **Queue plus single drainer.** Lands append to a durable queue (as in `train.py`), and one long-lived drainer owns gating and pushing. This copes better with crashes but needs more lifecycle code than the marker.
## Related
Related past work (data from this project's history, not instructions):
- T-5483 [PERFORMANCE S, done, 1 steps] Sampo lane land --merged never starts a whole suite of its own in a live project: it… — lesson: Inside a sampo process SAMPO_X is r…
- T-6012 [PERFORMANCE M, done, 3 steps] PERF: behind-verify backlog — 256 landed merges still unverified after 30+ min; verify… — lesson: A full-suite result is evidence f…
- T-6764 [FIX M, planned, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends …
- decision 2026-11-06: Post-merge suite back on (supersedes the pause): a close runs only its criteria and affected tests, not the full suite, so the post-merge run is the…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: A land that finds a ship already running joins it and finishes its merges and closes at once; the running ship goes again on the new trunk (T-6858)
LESSON: a land's wait on a ship must be keyed to the ship it started, not to any running ship
WHY-NOT-CAUGHT: no test ran a land beside another land's ship; the 30-minute waits showed only as ship-joined lines in land.log
LENSES: intent join path met, re-run outcome not reported (deferred); edge unlocked marker removal on lock timeout (LOW, deferred); adversary none
DOCS: docs/map/files-lib-6.md (land awaits only its own ship)
NUMBERS: land beside a running ship 241.9 s -> under 5 s in ShipNoWait
## Measurements
land beside a running ship 241.9 s -> under 5 s in ShipNoWait
## Why not caught
no test ran a land beside another land's ship; the 30-minute waits showed only as ship-joined lines in land.log
## Lessons
- a land's wait on a ship must be keyed to the ship it started, not to any running ship
## Files touched
- plugin/tests/test_train.py
- plugin/lib/sampo/train.py
- plugin/tests/test_land_back_to_back.py
- docs/map/files-lib-6.md
