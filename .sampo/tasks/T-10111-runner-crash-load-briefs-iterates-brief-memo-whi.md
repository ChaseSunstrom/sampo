---
id: T-10111
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:09:28Z
updated: 2026-12-03T13:00:10Z
asked: derived
builder: 2026-12-02T17:10:04Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a1d7fa242aa86180a
lane_branch: worktree-agent-a1d7fa242aa86180a
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T17:11:28Z
plan0_scope: []
lane_started: 2026-12-02T17:12:26Z
builder_returned: 2026-12-02T17:18:09Z
returned_tip: 384e0e4c3faea8a2bf0c4141b85810b550aa97e5
verify_gaps: []
pilot_for: 2026-12-02T17:18:09Z
lane_passed: {"tree": "1ee6341eaa6c87d5e86687b24e5d82e4b68487b6", "cmds": ["python3 plugin/tests/run.py test_core -k BriefIndex"]}
review_tree: 1ee6341eaa6c
reviewed_tip: 384e0e4c3faea8a2bf0c4141b85810b550aa97e5
ptier: small
ptier_why: claimed S
accepted_tip: 384e0e4c3faea8a2bf0c4141b85810b550aa97e5
accepted_at: 1796232198.2
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-02T17:18:09Z
pilot_done_tip: 990f3722322eadc61168664406ab89bc0030e3c9
pilot_done_at: 2026-12-02T17:22:52Z
lane_stop: merged 2026-12-02T21:02:12Z
---
# Runner crash: load_briefs iterates _BRIEF_MEMO while a pool thread writes it (RuntimeError: dictionary changed size during iteration; the runner died 2026-12-02 11:02)
## Raw request
> Runner crash: load_briefs iterates _BRIEF_MEMO while a pool thread writes it (RuntimeError: dictionary changed size during iteration; the runner died 2026-12-02 11:02)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] load_briefs prunes gone keys from a snapshot of _BRIEF_MEMO (list() taken in C, atomic under the GIL), so a write during the prune cannot raise; a test whose key's startswith inserts into _BRIEF_MEMO mid-prune is red before and green after — verify with `python3 plugin/tests/run.py test_core -k BriefIndex`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test in test_core.py BriefIndex: seed _BRIEF_MEMO with a str-subclass key under the tasks folder whose startswith() inserts a new key into c._BRIEF_MEMO; load_briefs(p) raises RuntimeError on the old code
2. [x] Fix core.py:6738: iterate list(_BRIEF_MEMO) (snapshot) instead of the live dict; keep pop(gone, None); no lock needed for this read
## Resume here
<!-- auto -->
- 2026-12-02T17:19:58Z steps 2/2 done
- git: worktree-agent-a1d7fa242aa86180a; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_core.py, plugin/lib/sampo/core.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_core -k BriefIndex` → ✗ exit 1 · Ran 13 tests in 43.9s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 3s, BriefIndex.test_brief_index_an_open_brief_in_the_closed_index_is_read_and_moved 3s, BriefIndex.test_brief_index_a_write_during_the_prune_does_not_raise 3s; cpu 11.5 s; waited 16 s of 44 s wall for a slot (36%), 83 s summed over jobs) / FAILED (1 classes: test_core.BriefIndex.test_brief_index_a_write_during_the_prune_does_not_raise) [ran] [tree 1044e477a3bd] [world c30dcdb9a4] (2026-12-02T17:13:34Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k BriefIndex` → exit 0 · Ran 13 tests in 13.2s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_a_just_written_brief_is_indexed_and_a_rewrite_is_not_served_stale 2s, BriefIndex.test_brief_index_the_fast_scan_reads_only_the_closed_keys 2s, BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 2s; cpu 6.7 s; waited 6 s of 13 s wall for a slot (43%), 31 s summed over jobs) / OK [ran] [tree 1ee6341eaa6c] [world c30dcdb9a4] (2026-12-02T17:15:12Z)
- (step 2) `python3 plugin/tests/run.py test_core -k BriefIndex` → exit 0 · Ran 13 tests in 13.2s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_a_just_written_brief_is_indexed_and_a_rewrite_is_not_served_stale 2s, BriefIndex.test_brief_index_the_fast_scan_reads_only_the_closed_keys 2s, BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 2s; cpu 6.7 s; waited 6 s of 13 s wall for a slot (43%), 31 s summed over jobs) / OK [ran] [tree 1ee6341eaa6c] [world c30dcdb9a4] (2026-12-02T17:15:12Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k BriefIndex` → exit 0 · Ran 13 tests in 14.9s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 2s, BriefIndex.test_brief_index_open_briefs_list_without_reading_their_files 1s, BriefIndex.test_brief_index_a_corrupt_index_is_ignored 1s; cpu 6.4 s; waited 8 s of 15 s wall for a slot (56%), 49 s summed over jobs) / OK [ran] [tree 1ee6341eaa6c87d5e86687b24e5d82e4b68487b6] [world c30dcdb9a4] (2026-12-02T17:18:43Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a1d7fa242aa86180a && python3 plugin/tests/run.py test_core -k BriefIndex 2>&1 | tail -3` → exit 0 · Ran 13 tests in 10.3s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 1s, BriefIndex.test_brief_index_a_save_between_stat_and_read_is_never_served_stale 1s, BriefIndex.test_brief_index_an_edited_brief_is_read_again 1s; cpu 6.4 s; waited 6 s of 10 s wall for a slot (60%), 45 s summed over jobs) / OK [ran] [tree 1ee6341eaa6c] [world c30dcdb9a4] (2026-12-02T17:19:55Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a1d7fa242aa86180a && python3 plugin/tests/run.py test_core -k BriefIndex 2>&1 | tail -3` → exit 0 · Ran 13 tests in 10.3s (13 jobs, 14 at a time; slowest: BriefIndex.test_brief_index_concurrent_saves_and_loads_end_like_a_full_parse 1s, BriefIndex.test_brief_index_a_save_between_stat_and_read_is_never_served_stale 1s, BriefIndex.test_brief_index_an_edited_brief_is_read_again 1s; cpu 6.4 s; waited 6 s of 10 s wall for a slot (60%), 45 s summed over jobs) / OK [ran] [tree 1ee6341eaa6c] [world c30dcdb9a4] (2026-12-02T17:19:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1ee6341eaa6c] (2026-12-02T17:21:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ee6341eaa6c] (2026-12-02T17:22:00Z)
- (audit adversary) `read the diff: the brief-index prune in core.py iterates a list() snapshot and pops with a default; read the str-subclass test` → approve: only the project's own task paths reach it; a key added by a pool thread during the prune no longer raises; no new read or write path [tree 1ee6341eaa6c] (2026-12-02T17:22:34Z)
- (audit intent) `checked against the task: the RuntimeError 'dictionary changed size during iteration' from the brief-index prune that crashed the runner` → approve: the new test is red on the old line (RuntimeError at core.py:6756) and green on the fix; test_core -k BriefIndex 13 OK, rerun by the lead in the lane [tree 1ee6341eaa6c] (2026-12-02T17:22:38Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 1ee6341eaa6c] (2026-12-02T17:23:02Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 1ee6341eaa6c] (2026-12-02T17:23:03Z)
## Log
- 2026-12-02T17:09:28Z created
- 2026-12-02T17:10:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10111.builder.md
- 2026-12-02T17:11:28Z focused
- 2026-12-02T17:11:28Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T17:12:03Z focused
- 2026-12-02T21:02:12Z merged worktree-agent-a1d7fa242aa86180a in merge train
- 2026-12-02T21:02:33Z land: close refused: T-10111 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10111, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 5256b8ceb75f 384e0e4c3f 9e8ea7ebf0d7
- 2026-12-03T02:25:29Z land: close refused: T-10111 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10111, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 5256b8ceb75f 384e0e4c3f 658827d7068b
- 2026-12-03T04:04:55Z land: close refused: T-10111 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10111, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 5256b8ceb75f 384e0e4c3f d58d8f6f420a
- 2026-12-03T06:30:43Z land: close refused: T-10111 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10111, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 5256b8ceb75f 384e0e4c3f 9a0e20653e24
- 2026-12-03T13:00:10Z land: close refused: T-10111 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10111, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 5256b8ceb75f 384e0e4c3f 367993d7fef6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7051 [FEATURE M, done, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs every …
- T-9715 [FIX M, active, 2 steps] A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap — lesson: a finish …
- decision 2026-12-01: [cites: plugin/lib/sampo/wardhead.py attack()] One family's failed attacker call is counted and skipped; the run still writes weights, research and …
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
