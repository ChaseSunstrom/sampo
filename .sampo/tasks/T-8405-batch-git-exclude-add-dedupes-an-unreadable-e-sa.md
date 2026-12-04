---
id: T-8405
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cost.py, plugin/tests/test_lanepilot.py, plugin/tests/test_cost.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:37Z
updated: 2026-12-01T03:25:30Z
asked: derived
batch: [T-7261, T-7566, T-7663, T-7675]
inferred_deps: [T-6846]
inferred_why: T-6846: named in its request
---
# Batch: git_exclude_add dedupes an unreadable e…; Sampo cost --per-lane reviewer tokens l…; FIX: Two lane pilots can rev…
## Raw request
> T-7261: git_exclude_add dedupes an unreadable exclude: blind append repeats every call (pre-existing); also _git(fail="") 2 s timeout returns silently while smith counts the folder left out
> T-7566: FIX: sampo cost --per-lane reviewer tokens leave out the pilot reviews (review_cost events): vs-native prices them now (T-7146), per-lane still shows only the subagent reviewers' tokens
> T-7663: FIX: Two lane pilots can review one lane worktree at once; the tip moves under the other's reviewers, so the pilot refuses ('tip moved during review', 25 refusals since 2026-11-25). Needs a per-lane lock with a busy outcome, a path-safe lock file (hard links, a replaced .lock inode), and its own tests. Split out of T-6846.
> T-7675: FIX: lane pilot: an empty tip read (_lane_tip returning '' on a transient git failure) counts as a tip move and stops the review; treat '' as unreadable and read it once more (T-6846 review, pre-existing)
## Interpretation
Reading 1: do T-7261, T-7566, T-7663, T-7675 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8405. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7261: git_exclude_add does not append a line that is already present when the exclude is unreadable — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-7566: sampo cost --per-lane counts the pilot review_cost tokens for each lane — verify with `python3 plugin/tests/run.py test_cost`
- [ ] T-7663: a second pilot on one lane gets a busy outcome while the first holds the per-lane lock — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-7675: an empty tip read is retried once and is not a tip move — verify with `python3 plugin/tests/run.py test_lanepilot_fix`
## Non-goals
## Approach (options → choice → why)
Four lane-pilot and cost defects: exclude-file dedupe, per-lane review tokens, concurrent pilot reviews of one worktree, and an empty tip read. Three are local fixes and one needs a new per-lane lock. 1. Fix each member at its named function: the exclude dedupe in git_exclude_add (the blind append when the exclude is unreadable) and its _git(fail='') two-second timeout; cost.py per-lane tokens to add review_cost events (cost.py 1596-1609 and the per-lane join at 2061); a per-lane review lock in lanepilot.py around the review (2510-2569) with a busy outcome, a path-safe lock file opened with O_NOFOLLOW and checked for st_nlink, and a replaced-inode check; train._lane_tip (train.py 7106, used by lanepilot 410, 439, 2424, 2510, 2698, 2783) treated as unreadable on '' and read once more. fails if: the per-lane lock is held across a full review run, which blocks the second pilot for minutes and then reports busy every time. 2. Reuse helpers: lanepilot already has take_lock and a drain for the guard lock (2612-2641), and cost.py already joins review_cost into the per-lane totals for the vs-native view (2022-2044). likely outcome: the per-lane lock is a sibling of the existing lock and the cost fix reuses the join. fails if: take_lock is only for the exclude file and cannot be reused for a review lock without a rename. 3. Do less: fix the empty tip read and the cost join now, and file the per-lane review lock as a follow-up. likely outcome: two pilots can still review one worktree, so the 25 refusals since 2026-11-25 continue. Choice 2 (66%): reuse take_lock and the cost join, add the per-lane lock beside the existing lock with a busy outcome, and one test per member. Option 3 is the fallback if the lock needs a schema change.
## Risks and rollback
Touches the lane pilot review path (every accepted lane), the git exclude file written by Sampo (a bad dedupe can hide or duplicate lines), and the cost report (sampo cost --per-lane). A review lock that is never released would stop every review for that lane; the lock must release in a finally. Affected: lane pilot, lane accept, cost reports. Gap: no definition of git_exclude_add or exclude_paths exists on foreman/build (grep finds none), so T-7261 cannot be edited until its code is located. Rollback: revert the merge commit; a leftover lock file is removed by the lane stale-lock path (test_lane_stale_lock).
## Execution prompt
## Steps
1. [ ] Write failing tests: exclude dedupe with an unreadable exclude in test_lanepilot, cost join in test_cost, two pilots on one lane in test_lanepilot, empty tip read in test_lanepilot_fix. Run each alone with -k and confirm red.  <- CURRENT
2. [ ] Fix T-7261 in git_exclude_add and its _git timeout path.
3. [ ] Fix T-7566 in cost.py where per-lane totals are built.
4. [ ] Fix T-7675 in train._lane_tip callers, treating '' as unreadable and reading once more.
5. [ ] Fix T-7663 with the per-lane lock in lanepilot.py, released in a finally.
6. [ ] Run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:37Z created
- 2026-12-01T03:25:30Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cost.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_lanepilot_fix.py']
## Follow-ups captured
