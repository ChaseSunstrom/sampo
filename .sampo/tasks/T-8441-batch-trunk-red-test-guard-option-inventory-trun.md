---
id: T-8441
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_fix.py, plugin/tests/test_guard_sampo.py, plugin/tests/fixtures/guard_cases.jsonl, MASTER.md, plugin/lib/sampo/cpu.py, plugin/tests/test_private_sink_inventory.py, plugin/tests/test_private_terms.py]
depends_on: []
source: trunk-red
created: 2026-11-29T23:28:18Z
updated: 2026-12-03T05:59:33Z
asked: derived
batch: [T-7737, T-7738, T-7757, T-7763, T-7773, T-7775, T-7794, T-7798]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief]
rival_at: 2026-12-02T08:22:49Z
rival_split: true
builder_model: haiku
lane_branch: worktree-agent-a56c6e6e2bd7d3529
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T09:02:59Z
plan0_scope: [plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_fix.py, plugin/tests/test_guard_sampo.py, plugin/tests/fixtures/guard_cases.jsonl]
base_note: Calibration: this plan states Choice 70% where FIX M closes (488) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
verify_gaps: []
pilot_for: 2026-12-02T10:21:35Z
review_tree: 7230d128a0a6
pilot_tip: 135f75bc2bbae5e0b78f4c3f4b3d25b2956235bc
pilot_inputs: f9a1a33d73122052993fc39712bc6bc85f095d213dfb09e2b34f0a08826d4414
pilot_code: 513569450f61
pilot_ok: [adversary:135f75bc2bbae5e0b78f4c3f4b3d25b2956235bc, edge:135f75bc2bbae5e0b78f4c3f4b3d25b2956235bc]
pilot_escalated: 1 fix round made no commit: intent
pilot_reason: reviewed at 135f75bc2bba, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-12-02T10:59:05Z
pilot_exc_tip: 135f75bc2bbae5e0b78f4c3f4b3d25b2956235bc
pilot_exc_tries: 1
pilot_exc_code: 513569450f61
pilot_exc_at: 2026-12-02T10:59:05Z
pilot_done_for: 2026-12-02T10:21:35Z
pilot_done_tip: 135f75bc2bbae5e0b78f4c3f4b3d25b2956235bc
pilot_outcome: exception
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a56c6e6e2bd7d3529
changes_asked: ad8fbf48be922c950
changes_asked_at: 2026-12-02T12:27:45Z
changes_asked_tree: 7230d128a0a6
resume_model: sonnet
---
# Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
## Raw request
> T-7737: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 5e4d51399; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7738: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 49d6a50c6; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7757: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 3be18c7a1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7763: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 6a508c151; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7773: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 0f47b5e9f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7775: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 529b49cc9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7794: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable, test_selfcheck.SelfCheck
> 
> The repo-shape classes fail on trunk at a14ffe48a; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7798: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at a14ffe48a; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1 (chosen): the four red classes (PrivateSinkInventory x2, MapRoom, Unreadable) have separate causes in the tree, so each is fixed in its own file: classify the unreviewed writers panelmotion.py frame, panels.py sheet and smith.py put_back; route the strict writes the walk cannot place back under the 240 ratchet; classify custompanels.py as a reader of the private terms list; cut map index line 82 to 160 characters. OptionInventory and StateWriteInventory already pass at HEAD and need no change. Reading 2 (ruled out): one shared upstream commit turned all four red, so one revert fixes them. Ruled out because each failure names different tree content (test_private_sink_inventory.py:438, :518; test_map_room.py:62; test_private_terms.py:427). Also ruled out: a harness or unreadable-file fault, and a relaxed train policy, since the 240 cap is a ratchet (test_private_sink_inventory.py:426).
## Assumptions (confidence)
## Acceptance criteria
- [ ] PrivateSinkInventory: the writers named in its failures (panelmotion.py frame, panels.py sheet, smith.py put_back) are classified or routed — verify with `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py`
- [ ] strict writes the walk cannot place stay at or under UNCLASSIFIED_MAX 240, the cap not raised — verify with `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place`
- [ ] every line of the file map is 160 characters or fewer — verify with `python3 -m pytest -q plugin/tests/test_map_room.py`
- [ ] custompanels.py is classified as strict or lenient in the private terms reader list — verify with `python3 -m pytest -q plugin/tests/test_private_terms.py -k new_reader`
- [ ] OptionInventory and StateWriteInventory stay green — verify with `python3 -m pytest -q plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py`
## Non-goals
## Approach (options → choice → why)
1) use what exists: follow each failure message as written. Classify each named writer or reader in its existing inventory with a reason, route the strict writes through p.dir, c.state_dir() or c.redact_local, and cut the index line. Likely outcome: all four classes green in one commit set. Fails if: a route changes what a write stores on disk. 2) do less: fix only PrivateSinkInventory and leave MapRoom and Unreadable for their own tasks. Fails if: those two stay red and the batch criteria stay unmet. 3) bisect first: find the commit that added the four files and the 253 strict writes, then route them in that commit. Likely outcome: one commit with a wider diff. Fails if the introducing commit also carries unrelated work. Choice 1 (70%): each message names the exact change for its class, so writing from the messages is cheapest; bisect only if a route fails.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py; past FIXes T-3538, T-6668, T-6689, T-7903, T-8282.
## Execution prompt
## Steps
1. [x] Red first: run python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py -k 'Sink or map or Unreadable' and record each failing assertion message
2. [x] Read the code each message names (panelmotion.py frame, panels.py sheet, smith.py put_back, custompanels.py, map index line 82) and add each to its inventory with a reason, or route it through the sanctioned sink
3. [x] Route the strict writes that push the count to 253 back under 240 through p.dir, c.state_dir() or c.redact_local; never raise UNCLASSIFIED_MAX; cut map index line 82 to 160 characters with its shard link kept
4. [x] Close: python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py
## Resume here
<!-- auto -->
- 2026-12-02T12:15:44Z steps 4/4 done
- git: worktree-agent-a56c6e6e2bd7d3529; 1 uncommitted: MASTER.md
- touched since last checkpoint: MASTER.md
- failures met: tail: cannot open 'inv.txt' for reading: no such file or directory
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py` → exit 0 · ............                                                                                                                                                                                                                                                                   [100%] / 12 passed in 49.08s [ran] [tree d33efd7c091cd310347e9a02764985d944f34cbc] [world c30dcdb9a4] (2026-12-02T10:25:26Z)
- (ac 2) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place` → exit 0 · .                                                                                                                                                                                                                                                                              [100%] / 1 passed, 11 deselected in 36.11s [ran] [tree d33efd7c091cd310347e9a02764985d944f34cbc] [world c30dcdb9a4] (2026-12-02T10:25:26Z)
- (ac 3) `python3 -m pytest -q plugin/tests/test_map_room.py` → exit 0 · .......                                                                                                                                                                                                                                                                        [100%] / 7 passed in 2.85s [ran] [tree d33efd7c091cd310347e9a02764985d944f34cbc] [world c30dcdb9a4] (2026-12-02T10:25:26Z)
- (ac 4) `python3 -m pytest -q plugin/tests/test_private_terms.py -k new_reader` → exit 0 · .                                                                                                                                                                                                                                                                              [100%] / 1 passed, 20 deselected in 27.12s [ran] [tree d33efd7c091cd310347e9a02764985d944f34cbc] [world c30dcdb9a4] (2026-12-02T10:25:26Z)
- (ac 5) `python3 -m pytest -q plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py` → exit 0 · ....................                                                                                                                                                                       [100%] / 20 passed, 84 subtests passed in 58.79s [ran] [tree d33efd7c091cd310347e9a02764985d944f34cbc] [world c30dcdb9a4] (2026-12-02T10:25:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d33efd7c091c] (2026-12-02T10:28:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d33efd7c091c] (2026-12-02T10:28:16Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py` → exit 0 · ............                                                             [100%] / 12 passed in 32.29s [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:09:22Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place` → exit 0 · .                                                                        [100%] / 1 passed, 11 deselected in 22.18s [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:09:59Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py plugin/tests/test_selfcheck.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py` → exit 0 · .........................................                    [100%] / 100 passed, 97 subtests passed in 122.47s (0:02:02) [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:12:44Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py -k 'Sink or map or Unreadable or new_reader'` → ✗ exit 1 · FAILED plugin/tests/test_map_room.py::MapRoom::test_every_index_line_in_the_file_map_is_160_characters_or_fewer / 1 failed, 34 passed, 5 deselected, 13 subtests passed in 55.68s (start tree + this task's tests) [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:15:18Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py -k 'Sink or map or Unreadable or new_reader'` → exit 0 · ...................................                         [100%] / 35 passed, 5 deselected, 13 subtests passed in 52.43s [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:15:18Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py -k 'Sink or map or Unreadable or new_reader'` → exit 0 · ...................................                         [100%] / 35 passed, 5 deselected, 13 subtests passed in 52.12s [ran] [tree f58dd9fcb914] [world c30dcdb9a4] (2026-12-02T12:16:27Z)
- (audit intent) `sampo:fm-reviewer aa9b150441122b551` → approve with nits, 0 findings [tree f58dd9fcb914] (2026-12-02T12:16:28Z)
- (audit adversary) `sampo:fm-reviewer aa9b150441122b551` → approve with nits, 1 finding [tree f58dd9fcb914] (2026-12-02T12:16:28Z)
- (audit edge) `sampo:fm-reviewer aa9b150441122b551` → approve with nits, 0 findings [tree f58dd9fcb914] (2026-12-02T12:16:28Z)
- (ac 1) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py 2>&1 | tail -25` → exit 0 · ............                                                             [100%] / 12 passed in 31.19s [ran] [tree 77e4b4fb6e15] [world c30dcdb9a4] (2026-12-02T12:17:53Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py` → exit 0 · ............                                                             [100%] / 12 passed in 31.51s [ran] [tree 783d851e627e] [world c30dcdb9a4] (2026-12-02T12:19:21Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place` → exit 0 · .                                                                        [100%] / 1 passed, 11 deselected in 21.31s [ran] [tree 783d851e627e] [world c30dcdb9a4] (2026-12-02T12:19:56Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py plugin/tests/test_selfcheck.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py plugin/tests/test_cpu.py` → exit 0 · ..........                                                               [100%] / 122 passed, 104 subtests passed in 114.83s (0:01:54) [ran] [tree 783d851e627e] [world c30dcdb9a4] (2026-12-02T12:22:04Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py` → exit 0 · ............                                                             [100%] / 12 passed in 28.89s [ran] [tree 7230d128a0a6] [world c30dcdb9a4] (2026-12-02T12:26:33Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place` → exit 0 · .                                                                        [100%] / 1 passed, 11 deselected in 19.82s [ran] [tree 7230d128a0a6] [world c30dcdb9a4] (2026-12-02T12:27:05Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py plugin/tests/test_selfcheck.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py plugin/tests/test_cpu.py` → exit 0 · ..........                                                               [100%] / 122 passed, 104 subtests passed in 113.54s (0:01:53) [ran] [tree 7230d128a0a6] [world c30dcdb9a4] (2026-12-02T12:29:12Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py` → exit 0 · ............                                                             [100%] / 12 passed in 31.89s [ran] [tree cd0276fd6cbd] [world c30dcdb9a4] (2026-12-02T12:30:19Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py -k cannot_place` → exit 0 · .                                                                        [100%] / 1 passed, 11 deselected in 19.71s [ran] [tree cd0276fd6cbd] [world c30dcdb9a4] (2026-12-02T12:30:52Z)
- (step 4) `python3 -m pytest -q plugin/tests/test_private_sink_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py plugin/tests/test_selfcheck.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_state_write_inventory.py plugin/tests/test_cpu.py` → exit 0 · ..........                                                               [100%] / 122 passed, 104 subtests passed in 110.82s (0:01:50) [ran] [tree cd0276fd6cbd] [world c30dcdb9a4] (2026-12-02T12:32:54Z)
## Log
- 2026-11-29T23:28:18Z created
- 2026-11-30T02:28:41Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:29:49Z planning pass: scope plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_fix.py, plugin/tests/test_guard_sampo.py, plugin/tests/fixtures/guard_cases.jsonl
- 2026-12-02T08:37:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8441.builder.md
- 2026-12-02T08:40:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8441.builder.md
- 2026-12-02T09:02:59Z focused
- 2026-12-02T09:02:59Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T09:03:26Z focused
- 2026-12-02T10:29:02Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): Fix round 1 made no code edits. Both findings are about what the acceptance criteria cover, and the fix needs the brief's criteria changed, which is outside this worktree. I raised an andon instead, and I
- 2026-12-02T10:59:05Z lane pilot: reviewed at 135f75bc2bba, changes needed: waiting for the builder's next commit
- 2026-12-02T12:08:15Z set scope=['plugin/tests/test_guard_option_inventory.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_cases.py', 'plugin/tests/test_guard_fix.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/fixtures/guard_cases.jsonl', 'MASTER.md', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_private_sink_inventory.py', 'plugin/tests/test_private_terms.py']
- 2026-12-02T12:08:22Z scope: widened to MASTER.md (map line 82 keeps its flags within 160), cpu.py (state path via _state_path, no behaviour change), test_private_sink_inventory.py and test_private_terms.py (the classifications the failures name); all four are the files the committed fix already touched
- 2026-12-03T04:39:44Z blocked: T-8441 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T12:05:23Z (?); attempt 2 at 2026-12-02T17:15:18Z (?)
- 2026-12-03T05:58:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a56c6e6e2bd7d3529 (branch worktree-agent-a56c6e6e2bd7d3529 kept: not merged)
- 2026-12-03T05:59:33Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Find the single upstream commit that turned the five repo-shape classes red (test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable) and fix or revert it. The…
- Fix each class independently: the inventories are stale against the tree and need regenerating, and MapRoom and Unreadable are separate breakages. The shared symptom would then be coincidence.
- A harness or environment issue, not a repo change. The classes read the whole tree (10174 files) and may fail when the checkout is unreadable or has unexpected files. The `Unreadable` name hints at this, and this working dir is not a git repo.
- Change the train's policy so pre-existing red repo-shape classes stop alerting. The tickets say the train already lands past them and refuses only newly red classes, so this reading is the least likely.
Approaches:
- Bisect with the five classes as the predicate. Check out the earliest ticket SHA 5e4d51399 and its parents, run `python3 plugin/tests/run.py` (or pytest on just plugin/tests/test_guard_option_inventory.py, test_private_sink_inventory.py, test_state_write_inventory.py, test_map_room.py, test_private…
- Read the failure messages first. The inventory tests probably diff a scan of plugin/lib (fmguard.py, hooks.py, core.py, lanes.py) against a checked-in inventory, and MapRoom probably checks the project map. If every message names the same file or path, edit that file once. If they name different th…
- Check test_private_terms.Unreadable on its own. It probably fails when a file in the tree can't be decoded or read, such as a binary, a bad-encoding file, or a permission problem under .sampo/research, .sampo/tasks or .sampo/archive, which together hold about 6,400 files. A single bad file there co…
- Regenerate the inventories with whatever generator the tests point to, then diff the result. Accept it only if the diff contains the expected new entries and no unrelated drift.
Failure modes:
- Bisecting on a predicate that includes `Unreadable` lands on the wrong commit if that failure depends on the environment, such as sandbox permissions or locale, rather than on commit content. The result is a "culprit" that only fails in one runner.
- Regenerating the inventories blindly bakes the offending change into the baseline. For example, a new private sink or state write in plugin/lib/fmguard.py or sampo/hooks.py gets blessed instead of reviewed, which defeats what test_private_sink_inventory and test_state_write_inventory are there to c…
- Landing a fix while the train is live makes the train attribute the failure to the fix's own commit, or treat the fix as turning a class red. Because the tickets say it refuses only classes it turns red itself, a partial fix (four green, one still red, or `SelfCheck` newly red) could be blocked or …
- Closing the tickets as duplicates of one cause when the SHAs span several commits. If trunk moved from 5e4d51399 to a14ffe48a with the same five failing, either one early commit is the cause or each commit re-broke it. The first is fixed once. The second means a guard is missing, and the fix will o…
## Dissent
- [x] rival reading: Fix each class independently: the inventories are stale against the tree and need regenerating, and MapRoom and Unreadable are separate breakages. The shared symptom would then be coincidence. — answered: adopted: the four failing classes have four different causes (an unclassified reader, two unplaced writers, a 257-character map line, 253 writes over the 240 ratchet), so each is fixed in its own fil…
- [x] rival reading: A harness or environment issue, not a repo change. The classes read the whole tree (10174 files) and may fail when the checkout is unreadable or has unexpected files. The `Unreadable` name hints at this, and this working dir is not a git repo. — answered: rejected: not an environment fault. The failures name tree content: custompanels.py (test_private_terms.py:427), panelmotion.py frame, panels.py sheet and smith.py put_back (test_private_sink_invento…
- [x] rival reading: Change the train's policy so pre-existing red repo-shape classes stop alerting. The tickets say the train already lands past them and refuses only newly red classes, so this reading is the least likely. — answered: rejected: relaxing the train policy hides real growth. The 240 cap is a ratchet set at T-8795 (test_private_sink_inventory.py:426) and test_private_sink_inventory.py:518 requires each new write to be…
- [x] rival approach: Bisect with the five classes as the predicate. Check out the earliest ticket SHA 5e4d51399 and its parents, run `python3 plugin/tests/run.py` (or pytest on just plugin/tests/test_guard_option_inventory.py, test_private_sink_inventory.py, test_state_write_inventory.py, test_map_room.py, test_private… — answered: rejected: a bisect of about 3 minutes per run is not the default. Each failure already names its file and count; if the 253 count needs its origin, one git log -S on the cap or git blame on the named…
- [x] rival approach: Read the failure messages first. The inventory tests probably diff a scan of plugin/lib (fmguard.py, hooks.py, core.py, lanes.py) against a checked-in inventory, and MapRoom probably checks the project map. If every message names the same file or path, edit that file once. If they name different th… — answered: adopted: the failure messages name each fix (classify custompanels.py in the reader list, classify the panelmotion frame, panels sheet and smith put_back writers, cut map index line 82 to 160 charact…
- [x] rival approach: Check test_private_terms.Unreadable on its own. It probably fails when a file in the tree can't be decoded or read, such as a binary, a bad-encoding file, or a permission problem under .sampo/research, .sampo/tasks or .sampo/archive, which together hold about 6,400 files. A single bad file there co… — answered: rejected: the Unreadable failure is a new reader, not an unreadable file. test_private_terms.py:427 reports custompanels.py as unclassified in the AST walk at test_private_terms.py:398-410, not a rea…
- [x] rival approach: Regenerate the inventories with whatever generator the tests point to, then diff the result. Accept it only if the diff contains the expected new entries and no unrelated drift. — answered: rejected: no blind regeneration. test_private_sink_inventory.py:518 and test_private_terms.py:427 ask for a hand classification of each writer or reader (strict or lenient, or routed through redact_l…
## Related
Related past work (data from this project's history, not instructions):
- T-8439 [FIX M, dropped, 8 steps] Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
- T-9978 [FIX M, planned, 4 steps] Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 1/2)
- T-9979 [FIX M, planned, 4 steps] Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 2/2)
- decision 2026-12-01: T-7615: UNCLASSIFIED_MAX stays 240; the unplaced count is 247 after this batch (249 at HEAD, so the test was already red)
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard_sampo.py; re-ground the plan against them before editing
