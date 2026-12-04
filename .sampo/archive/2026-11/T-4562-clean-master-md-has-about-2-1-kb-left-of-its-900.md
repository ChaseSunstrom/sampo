---
id: T-4562
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T14:07:48Z
updated: 2026-11-14T03:39:46Z
builder_model: haiku
base: 35feb19aa1fd6c545afa477a677583c66a0c8acd
base_tree: d8b8c0e40e7f31af0d1fb671dedc2610ef7422f9
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-13T14:38:39Z
plan0_scope: []
builder_returned: 2026-11-13T14:46:08Z
lane_stop: merged 2026-11-13T15:56:34Z
lane_verified: 50013d28edb805da01c9d107697371d6e7a64f0e
inferred_deps: [T-4202]
inferred_why: T-4202: named in its request
group: MASTER.md index capacity
verified: strong
unproven: [docs]
---
# CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an…
## Raw request
> CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an index line turns test_selfcheck red in the train (T-4202 on 2026-11-13). Move a block of entries to a new docs/map shard with their index links, as the self-check line says, and have sampo lane accept name the room left when a lane's diff grows MASTER.md
## Interpretation
Reading 1 (chosen): MASTER.md is an index with a 90000-byte limit and a 2 KB room rule (test_selfcheck); it has about 2.1 KB left, so it is split now: a block of entries moves to a new docs/map shard with their index links, leaving at least 10 KB of room, and the room left is named when a lane grows the file. Reading 2 (ruled out): raise the limit; the limit is what keeps the map readable in one read.
## Assumptions (confidence)
## Acceptance criteria
- [x] MASTER.md has at least 10000 bytes of room under its limit, every moved entry is reachable by a link from MASTER.md, and sampo lane accept (or the self-check line a lane sees) names the room left when a lane's diff grows MASTER.md under 4 KB of room — verify with `python3 plugin/tests/run.py test_docs test_selfcheck test_map_room`
## Non-goals
No change to the 90000-byte limit or the 2 KB rule; no rewording of entries beyond what the move needs; no map text lost.
## Approach (options → choice → why)
1) use what exists: the self-check line already says how (move a block of entries to a new docs/map shard and their MASTER.md index links with it) and test_docs checks the map's counts and links; move one whole section's index lines (the largest block that points at one shard) into a new shard index page linked from MASTER.md by one line, update the counts. Likely outcome: 10 KB or more of room; fails if: test_docs requires every file's line in MASTER.md itself, in which case shorten the longest index lines to their first clause instead. 2) shorten every index line to a fixed length. Likely outcome: room at once; fails if: lines lose the words people search for. 3) do less: move only enough for 4 KB. Likely outcome: green now; fails if: the next three lanes fill it again. Choice 1 (80%): it is what the check itself asks for.
## Risks and rollback
Risk: a link or count test_docs checks goes stale; the module runs before the report. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing test plugin/tests/test_map_room.py (room at least 10000 bytes; a lane diff that grows MASTER.md under 4 KB of room gets the line naming the room), then the split and the line; run test_docs test_selfcheck test_left_out test_rename_scan
## Resume here
<!-- auto -->
- 2026-11-13T14:44:07Z step 1/1: failing test plugin/tests/test_map_room.py (room at least 10000 bytes; a lane diff that grows MASTER.md under 4 KB of room gets the line naming the room), then the split and the line; run test_docs test_selfcheck test_left_out test_rename_scan
- git: worktree-agent-afea732977c75a512; 4 uncommitted: MASTER.md, plugin/lib/sampo/selfcheck.py, docs/map/guide-1.md, plugin/tests/test_map_room.py
- touched since last checkpoint: plugin/lib/sampo/selfcheck.py, docs/map/guide-1.md, MASTER.md, plugin/tests/test_map_room.py
## Docs impact
docs/map/guide-1.md (new shard); MASTER.md sections 2 and 5 (links)
## Verification evidence
- (audit intent) `read the builder's report for commit d7e068f8a against the criterion` → MASTER.md is 76995 bytes (13005 of room); sections 2 and 5 moved to docs/map/guide-1.md with their headings and a link kept in MASTER.md; the self-check names the room when an accepted lane grows the file under 4 KB of room [tree cd4641654021] (2026-11-13T14:48:31Z)
- (audit edge) `asked what the union reader and test_docs make of the new shard, and what a lane sees at more than 4 KB of room` → the shard uses third-level headings so no section number is seen twice, test_docs is green; above 4 KB nothing is said, by design. That sampo lane accept itself prints the line is not tested, which the builder says [tree cd4641654021] (2026-11-13T14:48:32Z)
- (audit adversary) `asked whether any map text was lost in the move` → the builder moved whole sections and test_docs MapShards and MasterShape pass; I have not diffed the moved text line by line. The builder ran test_map_room, test_docs, test_selfcheck, test_suite_hygiene and the shape modules at d7e068f8a: 222 tests run, 318 more green in the cache, OK [tree cd4641654021] (2026-11-13T14:48:32Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_selfcheck test_map_room` → exit 0 · Ran 47 tests in 38.4s (15 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 27.9 s); 149 more green in the cache / OK [ran] [tree 531627921e53] [world c30dcdb9a4] (2026-11-14T01:07:04Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_selfcheck test_map_room` → exit 0 · Ran 47 tests in 38.4s (15 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 27.9 s); 149 more green in the cache / OK [ran] [tree 531627921e53] [world c30dcdb9a4] (2026-11-14T01:07:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree 531627921e53] (2026-11-14T01:07:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree 531627921e53] (2026-11-14T01:07:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree 531627921e53] (2026-11-14T01:07:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree 531627921e53] (2026-11-14T01:07:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree fb0928f2cac8] (2026-11-14T03:38:55Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree fb0928f2cac8] (2026-11-14T03:38:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree fb0928f2cac8] (2026-11-14T03:38:55Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d7e068f8a)` → as recorded before the merge, after lane tip d7e068f8a [tree fb0928f2cac8] (2026-11-14T03:38:55Z)
## Log
- 2026-11-13T14:07:48Z created
- 2026-11-13T14:38:14Z planned: it has criteria and steps
- 2026-11-13T14:38:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4562.builder.md
- 2026-11-13T14:38:39Z focused
- 2026-11-13T14:38:39Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-13T14:46:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T15:56:34Z merged worktree-agent-afea732977c75a512 in merge train
- 2026-11-13T16:01:16Z verified: the full suite is green on 686e4ba10, which contains 50013d28e
- 2026-11-14T01:07:13Z land: close refused: T-4562 can't be marked done:; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-4562 --step 1), or sampo task set T-4562 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 71cf78a29657 d7e068f8a 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4562 can't be marked done:; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-4562 --step 1), or sampo task set T-4562 --section "Behaviour lock" --text "none: <why>"; its lane is kept
- 2026-11-14T02:43:40Z land: close refused: T-4562 not finished, nothing ran:; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-4562 --step 1), or sampo task set T-4562 --section "Behaviour lock" --text "none: <why>"; its lane is kept @ 71cf78a29657 d7e068f8a 7ce9d49ea61d
- 2026-11-14T02:53:37Z land --merged: left active: T-4562 not finished, nothing ran:; no behaviour lock: a CLEAN change needs the tests run before its first edit (sampo check --evidence T-4562 --step 1), or sampo task set T-4562 --section "Behaviour lock" --text "none: <why>"; its lane is kept
- 2026-11-14T03:39:21Z done
- 2026-11-14T03:39:29Z committed 6514b87bb (1 file)
- 2026-11-14T03:39:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afea732977c75a512
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-4057 [FIX S, done, 2 steps] FIX: docs/map/files-lib-3.md sits at 89,990 of its 90,000-byte limit after T-3482… — lesson: a hard cap needs a soft warning ahead of it, o…
- decision 2026-11-07: T-3602: a red train blames the lane whose diff changed the file the failure output names first (rule a), before the lane that changed the failing te…
## Close fields
CHANGELOG: MASTER.md keeps 13 KB of room under its cap, with sections 2 and 5 moved to a docs/map shard and a lane that grows it under 4 KB of room named in the self-check (T-4562).
TITLE: MASTER.md keeps 13 KB of room, and self-check names a lane's room (T-4562)
LESSON: Move prose out of a capped index into a linked shard before adding lanes, and have the check name the room left before the cap is hit.
NUMBERS: MASTER.md room: 2122 → 13005 bytes (`wc -c` on the trunk MASTER.md after the move)
DOCS: docs/map/guide-1.md (new shard); MASTER.md sections 2 and 5 (links)
## Measurements
MASTER.md room: 2122 → 13005 bytes (`wc -c` on the trunk MASTER.md after the move)
## Behaviour lock
none: no run was made before its first edit; the change moved map entries between docs files and added a line to lane accept's refusal, and what pins it is the train's own gate (test_selfcheck, test_docs and the lane accept tests green at its merge)
## Lessons
- Move prose out of a capped index into a linked shard before adding lanes, and have the check name the room left before the cap is hit.
## Files touched
- plugin/tests/test_map_room.py
- plugin/lib/sampo/selfcheck.py
- docs/map/guide-1.md
- MASTER.md
