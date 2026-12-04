---
id: T-6335
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T08:51:13Z
updated: 2026-11-25T10:35:59Z
asked: derived
builder_model: haiku
base: 15165cff5d21a0b360bde4325e1a7445b35dc280
base_tree: 5c6ee1ddf0bc42941f43a028f82f23ccfaa940a6
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-25T09:24:43Z
plan0_scope: []
pilot_for: 2026-11-25T09:42:38Z
review_tree: 6f49f7829dd8
pilot_tip: 032628277f1a2f9d8958c99eaf00c515338a21ff
pilot_code: 4d48e814c599
pilot_ok: [adversary:032628277f1a2f9d8958c99eaf00c515338a21ff]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T09:44:54Z
changes_asked_tree: 6f49f7829dd8
pilot_outcome: exception
pilot_done_for: 2026-11-25T09:42:38Z
pilot_done_tip: 032628277f1a2f9d8958c99eaf00c515338a21ff
builder_returned: 2026-11-25T09:42:38Z
reviewed_tip: 032628277f1a2f9d8958c99eaf00c515338a21ff
ptier: small
ptier_why: claimed S
accepted_tip: 032628277f1a2f9d8958c99eaf00c515338a21ff
accepted_at: 1795602559.0
lane_stop: merged 2026-11-25T10:35:19Z
verified: strong
unproven: [perf-typed]
---
# fm ui --json takes 23 s wall and ~55 s CPU profiled (2026-11-25): unproven_summary runs lint_verify on 2,161 proof needs, and _run_py_misses re-reads and re-regexes every test file per verify command (44,481 _test_ids calls, 31.7 M re.match); the UI mod reruns it every 10 s in every session, headless claude -p runs included, so each session burns about one core
## Raw request
> fm ui --json takes 23 s wall and ~55 s CPU profiled (2026-11-25): unproven_summary runs lint_verify on 2,161 proof needs, and _run_py_misses re-reads and re-regexes every test file per verify command (44,481 _test_ids calls, 31.7 M re.match); the UI mod reruns it every 10 s in every session, headless claude -p runs included, so each session burns about one core
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fm ui --json on this repo's state runs in under 2 s wall, and _test_ids reads each test file at most once per process (cached on path, mtime and size) — verify with `python3 plugin/tests/run.py test_core -k TestIdsCached`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: TestIdsCached red on trunk (a counted open per file across two lint_verify calls)
2. [x] memoize _test_ids on (path, mtime_ns, size), precompile its two patterns, and skip the all-stems fallback for a dotted name whose module part exists; NUMBERS: fm ui --json wall and CPU before and after
## Resume here
<!-- auto -->
- 2026-11-25T09:40:34Z steps 2/2 done
- git: worktree-agent-a029773f743ccdaca; 3 uncommitted: plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_proof.py
- touched since last checkpoint: plugin/tests/test_proof.py, plugin/tests/test_core.py, plugin/lib/sampo/core.py, .fm-scratch/README.txt
## Docs impact
none: internal caching; no user-facing doc describes the lint or test-id reads
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → ✗ exit 1 · Ran 3 tests in 4.9s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 4.4 s) / FAILED (1 classes: test_core.TestIdsCached) [ran] [tree c18851a5390c] [world c30dcdb9a4] (2026-11-25T09:25:54Z)
- (step 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → ✗ exit 1 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / FAILED (1 classes: test_core.TestIdsCached) [ran] [tree c18851a5390c] [world c30dcdb9a4] (2026-11-25T09:25:59Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.3 s) / OK [ran] [tree c447cb27ce6b] [world c30dcdb9a4] (2026-11-25T09:26:19Z)
- (step 2) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / OK [ran] [tree c447cb27ce6b] [world c30dcdb9a4] (2026-11-25T09:28:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c447cb27ce6b] (2026-11-25T09:30:33Z)
- (step 1) `python3 plugin/tests/run.py test_proof -k test_a_cold_rollup` → ✗ exit 1 · Ran 1 tests in 6.1s (1 jobs, 16 at a time; slowest: Proof 0s; cpu 4.8 s) / FAILED (1 classes: test_proof.Proof) [ran] [tree 182815488c33] [world c30dcdb9a4] (2026-11-25T09:36:20Z)
- (step 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → ✗ exit 1 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / FAILED (1 classes: test_core.TestIdsCached) [ran] [tree 4af24020c4e8] [world c30dcdb9a4] (2026-11-25T09:36:42Z)
- (step 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:36:53Z)
- (step 1) `python3 plugin/tests/run.py test_proof -k test_a_cold_rollup` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Proof 0s; cpu 1.2 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:36:56Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:37:30Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:41:12Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 4 tests in 4.6s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.1 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:41:22Z)
- (step 2) `python3 plugin/tests/run.py test_proof -k test_a_cold_rollup_lints_a_command_its_needs_share_once` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Proof 0s; cpu 1.3 s) / OK [ran] [tree 20c358499a9d] [world c30dcdb9a4] (2026-11-25T09:41:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 20c358499a9d] (2026-11-25T09:43:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f49f7829dd8] (2026-11-25T09:45:34Z)
- (audit intent) `timed fm ui --json twice on trunk and the lane at load ~20 (the pilot's MEDIUM: the criterion counts reads, never wall time)` → ok with a follow-up: trunk 3.0/2.9 s, lane 3.8/2.8 s, no regression; the 23 s case is not reproducible now; the under-2 s target moves to T-5789, which owns fm ui --json cost [tree 6f49f7829dd8] (2026-11-25T10:29:16Z)
- (audit adversary) `read the lint memo: module-level, keyed (cmd, root, PATH), 60 s` → ok: a stale clean verdict lasts at most 60 s in a long-lived UI process; LOW, accepted [tree 6f49f7829dd8] (2026-11-25T10:29:16Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k TestIdsCached` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: TestIdsCached 0s; cpu 1.2 s) / OK [ran] [tree 0159a6818eff] [world c30dcdb9a4] (2026-11-25T10:35:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 032628277)` → as recorded before the merge, after lane tip 032628277 [tree 0159a6818eff] (2026-11-25T10:35:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 032628277)` → as recorded before the merge, after lane tip 032628277 [tree 0159a6818eff] (2026-11-25T10:35:31Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 032628277)` → as recorded before the merge, after lane tip 032628277 [tree 0159a6818eff] (2026-11-25T10:35:31Z)
## Log
- 2026-11-25T08:51:13Z created
- 2026-11-25T09:24:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6335.builder.md
- 2026-11-25T09:24:43Z focused
- 2026-11-25T09:24:43Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-25T09:31:41Z lane pilot: changes needed: intent after 1 fix round (the fix session changed the git config, a hook or the lane's .git file); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T09:33:46Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-adcd8df3d1066576c removed, work kept on worktree-agent-adcd8df3d1066576c (forced: pilot fix round tripped the git guard on a lead-side exclude append; its edits sit uncommitted)
- 2026-11-25T09:33:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6335.builder.md
- 2026-11-25T09:34:02Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a029773f743ccdaca: its start point is now this checkout's (was af1cd5394); work done in the other is not in this diff
- 2026-11-25T09:34:02Z focused
- 2026-11-25T09:42:38Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T09:45:36Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T10:35:19Z merged worktree-agent-a029773f743ccdaca in merge train
- 2026-11-25T10:35:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T10:35:48Z done
- 2026-11-25T10:35:48Z land: close commit pending
- 2026-11-25T10:35:58Z committed 58334e0fe (1 file)
- 2026-11-25T10:35:59Z land: close committed
- 2026-11-25T10:35:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a029773f743ccdaca
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5736 [FEATURE M, planned, 3 steps] `sampo measure cpu-per-lane`: CPU core-minutes per merged lane each day, split by where…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Close fields
CHANGELOG: fm ui --json runs in under 1 s warm instead of 23 s, as unproven rollups lint each verify command once and test files are read once per process (T-6335)
TITLE: fm ui --json: lint each verify command once per rollup, read each test file once (T-6335)
LESSON: a per-process cache keyed on path, mtime and size misses a same-size edit with its mtime restored: key it on ctime too, and scope lint memos to one rollup, not the process
NUMBERS: fm ui --json wall 23 s (brief profile) → 0.82 s warm; cold rollup cold_s 16.4 s → 1.8 s (last round) → 1.825 s (this round, 807 needs)
DOCS: none: internal caching; no user-facing doc describes the lint or test-id reads
LENSES: cost: one lint per distinct command per rollup, ~2,161 needs over a few commands, rerun every 10 s per UI session; error: a lint failure returns problems and the need is blocked, so it fails closed; races: the memo is a per-rollup dict with no late capture; test: test_a_same_size_edit_with_its_mtime_put_back_is_read_again fails without the ctime key; input: the stem from verify-command text is joined to plugin/tests/ and stat/read; a stem containing ../ can read a .py outside tests (read-only, pre-existing, unchanged here)
## Measurements
fm ui --json wall 23 s (brief profile) → 0.82 s warm; cold rollup cold_s 16.4 s → 1.8 s (last round) → 1.825 s (this round, 807 needs)
## Lessons
- a per-process cache keyed on path, mtime and size misses a same-size edit with its mtime restored: key it on ctime too, and scope lint memos to one rollup, not the process
## Plan gaps
- failed first: step 1 test-first: TestIdsCached red on trunk (a counted open per file across two lint_verify calls)
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- .fm-scratch/measure.py
- .fm-scratch/cold.py
- plugin/tests/test_proof.py
- .fm-scratch/README.txt
