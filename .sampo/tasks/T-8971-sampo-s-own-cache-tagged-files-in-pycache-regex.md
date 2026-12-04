---
id: T-8971
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T17:51:09Z
updated: 2026-11-30T19:00:42Z
asked: derived
base: 2da332f03226f3dabf3baadd88f3dd939047951a
base_tree: ed317f39124c4dd158fcb9e87c6e2193b95268b5
reviewed_tip: f731d0d526d420a437baa4fea29b883aac602e07
ptier: small
ptier_why: claimed S
accepted_tip: f731d0d526d420a437baa4fea29b883aac602e07
accepted_at: 1796061446.2
lane_stop: merged 2026-11-30T18:59:34Z
verified: strong
---
# Sampo's own cache-tagged files in __pycache__ (regex marshal, playbooks and verb-docs json) count as regenerable caches: lanes holding them skip pilot fix rounds, recover and removal
## Raw request
> Sampo's own cache-tagged files in __pycache__ (regex marshal, playbooks and verb-docs json) count as regenerable caches: lanes holding them skip pilot fix rounds, recover and removal
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose only ignored files are __pycache__/<name>.cpython-NNN.marshal or .json reads as cache-only (_ignored empty); a notes.md in __pycache__ still counts — verify with `python3 plugin/tests/run.py test_lanes -k Cache`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: cache-tagged marshal/json under __pycache__ are caches, other names are not
2. [x] extend _REGEN_CACHE in lanes.py
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `tag and suffix both needed; untagged notes.json, other suffix, subfolder and non-pycache folder stay work (test_only_tagged_cache_names_count_in_pycache)` → LaneRm 28 tests OK, both new tests red before the fix [tree f767ea5d7bfe] (2026-11-30T17:57:22Z)
- `python3 plugin/tests/run.py test_lanes -k pycache` → ✗ exit 1 · Ran 3 tests in 10.9s (3 jobs, 16 at a time; slowest: LaneRm.test_sampo_own_cache_tagged_files_in_pycache_are_caches 1s, LaneRm.test_a_non_bytecode_file_in_an_untracked_pycache_is_kept 1s, LaneRm.test_only_tagged_cache_names_count_in_pycache 0s; cpu 7.8 s) / FAILED (2 classes: test_lanes.LaneRm.test_sampo_own_cache_tagged_files_in_pycache_are_caches, test_lanes.LaneRm.test_only_tagged_cache_names_count_in_pycache) (start tree + this task's tests) [ran] [tree f767ea5d7bfe] [world c30dcdb9a4] (2026-11-30T17:57:50Z)
- `python3 plugin/tests/run.py test_lanes -k pycache` → exit 0 · Ran 3 tests in 5.0s (3 jobs, 16 at a time; slowest: LaneRm.test_sampo_own_cache_tagged_files_in_pycache_are_caches 1s, LaneRm.test_a_non_bytecode_file_in_an_untracked_pycache_is_kept 1s, LaneRm.test_only_tagged_cache_names_count_in_pycache 1s; cpu 2.6 s) / OK · ran in lane ../foreman.lanes/T-8971 [ran] [tree f767ea5d7bfe] [world c30dcdb9a4] (2026-11-30T17:57:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k Cache` → exit 0 · Ran 23 tests in 4.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 2s; cpu 3.2 s) / OK [ran] [tree d966c87b6b91] [world c30dcdb9a4] (2026-11-30T19:00:00Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k Cache` → exit 0 · Ran 23 tests in 4.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 2s; cpu 3.2 s) / OK [ran] [tree d966c87b6b91] [world c30dcdb9a4] (2026-11-30T19:00:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k Cache` → exit 0 · Ran 23 tests in 4.2s (1 jobs, 16 at a time; slowest: DefectClassesCached 2s; cpu 3.2 s) / OK [ran] [tree d966c87b6b91] [world c30dcdb9a4] (2026-11-30T19:00:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f731d0d526)` → as recorded before the merge, after lane tip f731d0d526 [tree d966c87b6b91] (2026-11-30T19:00:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f731d0d526)` → as recorded before the merge, after lane tip f731d0d526 [tree d966c87b6b91] (2026-11-30T19:00:00Z)
## Log
- 2026-11-30T17:51:09Z created
- 2026-11-30T17:51:20Z lane: ~/.claude/foreman.lanes/T-8971 on foreman/T-8971
- 2026-11-30T18:59:34Z merged foreman/T-8971 in merge train
- 2026-11-30T19:00:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T19:00:22Z done
- 2026-11-30T19:00:22Z land: close commit pending
- 2026-11-30T19:00:39Z committed e9cbbde057 (1 file)
- 2026-11-30T19:00:41Z land: close committed
- 2026-11-30T19:00:42Z lane removed: ~/.claude/foreman.lanes/T-8971
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
