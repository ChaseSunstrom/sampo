---
id: T-7499
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T22:51:12Z
updated: 2026-11-28T00:08:56Z
asked: derived
base: b451dd86290f3418789356324b1041043dcbbb08
base_tree: cfcc001fd95a6323cf40eb09f69f5a285ea84bce
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T22:51:39Z
plan0_scope: []
ptier: normal
ptier_why: claimed M; no diff to measure
verified: strong
lane_stop: merged 2026-11-28T00:08:50Z
---
# Batch: record the eight standing directions from T-6611 as decisions (GIL, direction, no 5-hour window, surfaces, UI quality, conflicts, Sampo as product, cost)
## Raw request
> Batch: record the eight standing directions from T-6611 as decisions (GIL, direction, no 5-hour window, surfaces, UI quality, conflicts, Sampo as product, cost)
## Interpretation
Reading 1: the eight standing decisions from T-6611 are already recorded in Sampo state; this task makes their acceptance checks read the whole decision list, reverts the bookkeeping CHANGELOG line, and answers the pilot review (intent, adversary, edge). Reading 2 (ruled out): re-record the decisions, which would duplicate them.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3136 GIL direction recorded as a standing decision (enforcement pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'`
- [x] T-3838 build-the-direction standing decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: build the direction from everything' | grep -qx '[1-9][0-9]*'`
- [x] T-3848 no-5-hour-window decision recorded; code removal tracked in T-7107 — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: Claude and Claude Code have no 5-hour' | grep -qx '[1-9][0-9]*'`
- [x] T-3863 map-every-surface decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: for every task, map every surface' | grep -qx '[1-9][0-9]*'`
- [x] T-3894 UI-quality decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: UI quality is an acceptance criterion' | grep -qx '[1-9][0-9]*'`
- [x] T-5510 conflicts-and-rework decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: prevent conflicts and later rework' | grep -qx '[1-9][0-9]*'`
- [x] T-5773 Sampo-is-the-product decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: Sampo is the product' | grep -qx '[1-9][0-9]*'`
- [x] T-6059 cost-first-class decision recorded (check pending T-7106) — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: cost is a first-class goal' | grep -qx '[1-9][0-9]*'`
## Non-goals
## Approach (options → choice → why)
1) keep the -n 40 checks and re-record decisions when they age out: fails if the next batch ages them out again.
2) per-direction checks that grep the full decision list (-n 100000) for each Standing phrase: likely outcome green now, no code change.
3) change sampo decide --list to print every row by default: fails if other callers read its current window.
4) use what exists: option 2, the existing decision list and its -n flag.
5) do less: keep only the count check: fails because it cannot tell these eight from the ninth standing row.
Choice 2 (85%): the flag and the decision text already exist, so the checks need no code and match each decision by its own phrase.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Record the eight standing directions in the decision list; their checks are pending T-7106 and T-7107
## Resume here
## Docs impact
none: the CHANGELOG line was reverted (bookkeeping, not a release note); the decisions live in Sampo state and their enforcement is T-7106 and T-7107
## Verification evidence
- (step 1) `sampo decide --list -n 100000 | grep -qi 'Standing: treat the GIL' && sampo decide --list -n 100000 | grep -qi 'Standing: build the direction from everything' && sampo decide --list -n 100000 | grep -qi 'Standing: Claude and Claude Code have no 5-hour' && sampo decide --list -n 100000 | grep -qi 'Standing: for every task, map every surface' && sampo decide --list -n 100000 | grep -qi 'Standing: UI quality is an acceptance criterion' && sampo decide --list -n 100000 | grep -qi 'Standing: prevent conflicts and later rework' && sampo decide --list -n 100000 | grep -qi 'Standing: Sampo is the product' && sampo decide --list -n 100000 | grep -qi 'Standing: cost is a first-class goal' && echo all-eight-present` → ✗ exit 141 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 / fm: exit 141 is SIGPIPE: a later stage (| head) closed the pipe early; use | tail or drop the pipe [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:51:59Z)
- (step 1) `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: build the direction from everything' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: Claude and Claude Code have no 5-hour' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: for every task, map every surface' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: UI quality is an acceptance criterion' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: prevent conflicts and later rework' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: Sampo is the product' | grep -qx '[1-9][0-9]*' && sampo decide --list -n 100000 | grep -ci 'Standing: cost is a first-class goal' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 / sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:27Z)
- (ac 1) `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:31Z)
- (ac 2) `sampo decide --list -n 100000 | grep -ci 'Standing: build the direction from everything' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:31Z)
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'Standing: Claude and Claude Code have no 5-hour' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:32Z)
- (ac 4) `sampo decide --list -n 100000 | grep -ci 'Standing: for every task, map every surface' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:34Z)
- (ac 5) `sampo decide --list -n 100000 | grep -ci 'Standing: UI quality is an acceptance criterion' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:35Z)
- (ac 6) `sampo decide --list -n 100000 | grep -ci 'Standing: prevent conflicts and later rework' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:37Z)
- (ac 7) `sampo decide --list -n 100000 | grep -ci 'Standing: Sampo is the product' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:37Z)
- (ac 8) `sampo decide --list -n 100000 | grep -ci 'Standing: cost is a first-class goal' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6611 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:52:38Z)
- (audit intent) `fresh reviewer pass on inline code, then checked by hand` → the eight criteria read the full decision list; each phrase matches one Standing row; decision 3 vs budget.py:411-425 is tracked in T-7107, not claimed done [tree 4191a1b4370d] (2026-11-27T22:53:34Z)
- (audit adversary) `checks are fixed strings, no untrusted input` → the Standing: prefix stops cross-matches; no secrets, no outward or destructive action [tree 4191a1b4370d] (2026-11-27T22:53:36Z)
- (audit edge) `git diff 0bdeec7b7~1 HEAD` → empty: the revert restores CHANGELOG.md and every other file to the tree before the close commit [tree 4191a1b4370d] (2026-11-27T22:53:37Z)
- (ac 1) `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:31Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 2) `sampo decide --list -n 100000 | grep -ci 'Standing: build the direction from everything' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:31Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'Standing: Claude and Claude Code have no 5-hour' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:32Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 4) `sampo decide --list -n 100000 | grep -ci 'Standing: for every task, map every surface' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:34Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 5) `sampo decide --list -n 100000 | grep -ci 'Standing: UI quality is an acceptance criterion' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:35Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 6) `sampo decide --list -n 100000 | grep -ci 'Standing: prevent conflicts and later rework' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:37Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 7) `sampo decide --list -n 100000 | grep -ci 'Standing: Sampo is the product' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:37Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (ac 8) `sampo decide --list -n 100000 | grep -ci 'Standing: cost is a first-class goal' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T22:52:38Z [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T22:54:15Z)
- (audit intent) `fresh reviewer pass on inline code, plus hand checks: all eight Standing rows present once; revert 6317c7b78 restores the pre-close tree` → ok, two checks re-pointed to the full list; decision 3 tracked in T-7107 [tree 4191a1b4370d] (2026-11-27T22:54:15Z)
- (audit adversary) `fresh reviewer pass on inline code, plus hand checks: all eight Standing rows present once; revert 6317c7b78 restores the pre-close tree` → ok, fixed-string checks, Standing: prefix [tree 4191a1b4370d] (2026-11-27T22:54:15Z)
- (audit edge) `fresh reviewer pass on inline code, plus hand checks: all eight Standing rows present once; revert 6317c7b78 restores the pre-close tree` → ok, git diff 0bdeec7b7~1 HEAD is empty [tree 4191a1b4370d] (2026-11-27T22:54:15Z)
## Log
- 2026-11-27T22:51:12Z created
- 2026-11-27T22:51:12Z redo of T-6611: takes over its start point and edited files
- 2026-11-27T22:51:39Z moved from the main checkout to lane ~/.claude/foreman.lanes/T-6611: its start point is now this checkout's (was 164767741); work done in the other is not in this diff
- 2026-11-27T22:51:39Z focused
- 2026-11-27T22:51:39Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T22:51:49Z focused
- 2026-11-27T22:52:12Z criterion 1 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: treat the GIL'` → `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:13Z criterion 2 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: build the direction from everything'` → `sampo decide --list -n 100000 | grep -ci 'Standing: build the direction from everything' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:14Z criterion 3 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: Claude and Claude Code have no 5-hour'` → `sampo decide --list -n 100000 | grep -ci 'Standing: Claude and Claude Code have no 5-hour' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:15Z criterion 4 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: for every task, map every surface'` → `sampo decide --list -n 100000 | grep -ci 'Standing: for every task, map every surface' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:16Z criterion 5 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: UI quality is an acceptance criterion'` → `sampo decide --list -n 100000 | grep -ci 'Standing: UI quality is an acceptance criterion' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:19Z criterion 6 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: prevent conflicts and later rework'` → `sampo decide --list -n 100000 | grep -ci 'Standing: prevent conflicts and later rework' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:20Z criterion 7 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: Sampo is the product'` → `sampo decide --list -n 100000 | grep -ci 'Standing: Sampo is the product' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:52:21Z criterion 8 verify: `sampo decide --list -n 100000 | grep -qi 'Standing: cost is a first-class goal'` → `sampo decide --list -n 100000 | grep -ci 'Standing: cost is a first-class goal' | grep -qx '[1-9][0-9]*'`
- 2026-11-27T22:54:22Z done
- 2026-11-28T00:08:50Z merged foreman/T-6611 in merge train
- 2026-11-28T00:08:56Z lane removed: ~/.claude/foreman.lanes/T-6611
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7106 [FEATURE M, planned, 5 steps] Build the standing-direction checks: plugin/tests/test_standing_directions.py, one runnable check per direction recorded in T-6611 (…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by han…
- T-6159 [FEATURE M, blocked, 3 steps] The brief carries the code, not pointers. The working-set note's line ranges are…
- decision 2026-11-27: [cites: review intent MEDIUM] T-6611: the criteria read sampo decide --list -n 40, which shows only the last 40 rows, so they went red once the eigh…
## Lessons
- A check that greps a window (decide --list -n N) goes red once the rows age out: read the full list (-n 100000) and match a phrase per row
## Plan gaps
- failed first: step 1 Record the eight standing directions in the decision list; their checks are pending T-7106 and T-71…
## Files touched
- CHANGELOG.md
