---
id: T-5466
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-21T20:53:37Z
updated: 2026-11-22T14:05:42Z
builder_model: sonnet
base: 6cf53e3bf2d8cf4622d58e1f4533d81ebf8241b7
base_tree: 432b2845adb4d32b6fb0074ea60e60daa5ab003a
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T12:53:45Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
builder_returned: 2026-11-22T12:56:34Z
pilot_for: 2026-11-22T12:56:34Z
reviewed_tip: 7e427411f3f6750a8fb3c63affd5b9be00ef9b7b
accepted_at: 1795352218.0
lane_stop: merged 2026-11-22T14:04:45Z
verified: strong
---
# A lane's ignored .cargo/config.toml that holds only build-location keys ([build]…
## Raw request
> a lane's ignored .cargo/config.toml that holds only build-location keys ([build] target-dir, jobs, incremental) is a cache the lane's removal may delete: 21 kith tasks closed in their lanes kept their worktrees because each lane's own target-dir config was not Sampo-marked
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane's ignored `.cargo/config.toml` that is a regular file (not a link) and parses with tomllib to exactly one table `[build]` whose keys are all in {target-dir, jobs, incremental} counts as a cache the lane's removal may delete (lanes._own_cargo_config / _cache_name); a file with any other key or table, a link, an unparsable file or one over 4 KB keeps the lane as today — verify with `python3 plugin/tests/run.py test_lanes -k cargo`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first: tests in plugin/tests/test_lanes.py next to the existing ignored-files / cargo config tests: a lane whose ignored .cargo/config.toml holds `[build]\ntarget-dir = '/x/T-1'\njobs = 4` is removable; one with an extra `[env]` table, a `rustflags` key, a symlink, or bad TOML is not.
2. [x] In plugin/lib/sampo/lanes.py `_own_cargo_config`: keep the Sampo-mark check (c.cargo_config_ours) and also accept the build-location-only file (tomllib, size cap 4 KB, regular file, keys subset of {target-dir, jobs, incremental}); docstring names T-5466 and why (kith builders write a per-task target-dir config without Sampo's mark; 31 merged kith lanes stay open on it).
## Resume here
## Docs impact
none: internal lane-removal rule, no user-facing doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k cargo 2>&1 | tail -20` → exit 0 · Ran 3 tests in 3.4s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 3.4 s) / OK [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:54:42Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k cargo` → exit 0 · Ran 3 tests in 4.9s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 3.3 s) / OK [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:54:51Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k cargo` → exit 0 · Ran 3 tests in 4.7s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 3.3 s) / OK [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:54:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k cargo` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 3.3 s) / OK [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:55:03Z)
- `python3 plugin/tests/run.py test_lanes -k cargo` → ✗ exit 1 · Ran 3 tests in 10.8s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 0s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 7.0 s) / FAILED (2 classes: test_lanes.Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys, test_lanes.Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache) (start tree + this task's tests) [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:55:21Z)
- `python3 plugin/tests/run.py test_lanes -k cargo` → exit 0 · Ran 3 tests in 5.1s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 2s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 0s; cpu 3.3 s) / OK [ran] [tree 94c329a24873] [world c30dcdb9a4] (2026-11-22T12:55:21Z)
- (audit intent) `read _own_cargo_config and _build_location_only; test_lanes -k cargo 3 OK (red on the start tree via task prove), -k rm 17 OK` → pass: an ignored .cargo/config.toml holding only [build] target-dir/jobs/incremental makes the lane removable, as kith's per-task target-dir configs need [tree 94c329a24873] (2026-11-22T12:56:55Z)
- (audit adversary) `checked links, FIFOs, a swap between check and open, oversize and nested values` → pass: islink check plus O_NOFOLLOW open; fstat S_ISREG refuses a FIFO (O_NONBLOCK so it never hangs); 4 KB cap; dict/list values, extra tables or keys keep the lane [tree 94c329a24873] (2026-11-22T12:56:56Z)
- (audit edge) `checked empty [build], empty file, non-UTF-8, a config below the lane root` → pass: empty [build] is removable; empty file, bad bytes and bad TOML keep the lane; only the lane-root path counts [tree 94c329a24873] (2026-11-22T12:56:56Z)
- (audit operator) `checked cost` → pass: one 4 KB read per removal check on lanes that have the file [tree 94c329a24873] (2026-11-22T12:56:56Z)
- (audit maintainer) `read the diff` → pass: small helper beside the T-4764 rule, constants named, docstring says why; a symlinked .cargo dir stays unmatched (kept, safe side) [tree 94c329a24873] (2026-11-22T12:56:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k cargo` → exit 0 · Ran 3 tests in 4.8s (3 jobs, 16 at a time; slowest: Lanes.test_rm_keeps_a_lane_whose_cargo_config_holds_anything_else 3s, Lanes.test_rm_discards_a_lane_whose_cargo_config_holds_only_build_location_keys 1s, Lanes.test_a_cargo_config_elsewhere_than_the_lane_root_is_not_a_cache 1s; cpu 3.5 s) / OK [ran] [tree a6bfa4d69273] [world c30dcdb9a4] (2026-11-22T14:05:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7e427411f)` → as recorded before the merge, after lane tip 7e427411f [tree a6bfa4d69273] (2026-11-22T14:05:09Z)
## Log
- 2026-11-21T20:53:37Z created
- 2026-11-22T12:53:18Z planned: it has criteria and steps
- 2026-11-22T12:53:19Z set priority=urgent, scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-22T12:53:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5466.builder.md
- 2026-11-22T12:53:45Z focused
- 2026-11-22T12:53:45Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T12:56:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T14:04:45Z merged worktree-agent-a0e09df83b4e2ac42 in merge train
- 2026-11-22T14:05:21Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T14:05:26Z done
- 2026-11-22T14:05:26Z land: close commit pending
- 2026-11-22T14:05:38Z committed e43bde786 (1 file)
- 2026-11-22T14:05:41Z land: close committed
- 2026-11-22T14:05:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0e09df83b4e2ac42
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- research T-4717-review: Verdict: changes needed.** One finding blocks the merge (F1). The rest are non-blocking and ranked below. [stale: plugin/lib/sampo/lanes.py chang…
- T-4575 [FEATURE M, done, 2 steps] FEATURE: builder lanes of a Rust project each compile into their own target folder… — lesson: A per-lane build cache multiplies disk by…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, pl…
## Preflight
Changed in scope since this was planned (2026-11-21): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A lane whose ignored .cargo/config.toml holds only [build] target-dir, jobs or incremental is now removable, so merged kith lanes no longer stay open on their own target-dir config (T-5466).
TITLE: Build-location-only cargo config is a lane cache (T-5466)
LESSON: A cache rule keyed on our own mark misses the same file written by another tool; accept it by what it holds (a closed key set, size-capped, regular file), not who wrote it.
NUMBERS: none: a removal rule, no metric measured
DOCS: none: internal lane-removal rule, no user-facing doc names it
WHY-NOT-CAUGHT: none: T-4764's cache rule keyed on Sampo's mark, and no test used a config another tool wrote.
## Measurements
none: a removal rule, no metric measured
## Why not caught
none: T-4764's cache rule keyed on Sampo's mark, and no test used a config another tool wrote.
## Lessons
- A cache rule keyed on our own mark misses the same file written by another tool; accept it by what it holds (a closed key set, size-capped, regular file), not who wrote it.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
