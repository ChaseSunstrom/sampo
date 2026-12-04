---
id: T-8158
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T18:47:55Z
updated: 2026-11-29T21:25:18Z
asked: derived
builder_model: haiku
base: 0a8cac705e288f5d3570bc500899fab2eaa10a2d
base_tree: 9aaf4d0dd4325433541712456670081f967b8fb6
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T18:54:13Z
plan0_scope: []
builder_returned: 2026-11-29T19:06:11Z
returned_tip: f1c44e91fd9838452d3afa3cb3a45712d455aadc
pilot_for: 2026-11-29T19:06:11Z
reviewed_tip: 176d645ae59b28fba3afc460e0791e38fcf64fbe
ptier: normal
ptier_why: claimed M; 87 changed lines
accepted_tip: 176d645ae59b28fba3afc460e0791e38fcf64fbe
accepted_at: 1795979541.1
review_tree: 7e0e8a8cae2b
deferred_to: T-8185
deferred_tree: 7e0e8a8cae2b
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T19:06:11Z
pilot_done_tip: 03f46528d7c1f8d880b6389464a017d8db1b2b7a
pilot_done_at: 2026-11-29T19:12:22Z
lane_stop: merged 2026-11-29T21:24:34Z
verified: strong
---
# Builder briefs carry whole files: lanes.speed_brief(files) is passed _scope_files'…
## Raw request
> FIX: builder briefs carry whole files: lanes.speed_brief(files) is passed _scope_files' (path, lines, defs) tuples, so hot_path_files str()s each tuple and the Speed section dumps every hot-path scope file into one line (T-8155 brief 949 KB, T-7964 3 MB, 15 briefs over 500 KB in 3 days); pass the paths, and cap any brief line and the brief size hard (lanes.py ~5372 only warns)
## Interpretation
Reading 1 (chosen): lanes.speed_brief(files) (lanes.py ~4237) is called at ~7631 with _scope_files' output, a list of (path, lines, defs) tuples, so hot_path_files str()s each whole tuple and the '## Speed (T-6168)' line carries every hot-path scope file's full text (T-8155's brief: one 929,292-character line; T-7964's brief 2.97 MB; 15 briefs over 500 KB since 2026-11-26). The builder reads megabytes of noise or a truncated brief. Reading 2 (ruled out): the brief should paste the hot files on purpose; ruled out because speed_brief's docstring says it names the hot path, and code_context already pastes the named functions.
## Assumptions (confidence)
## Acceptance criteria
- [x] speed_brief given _scope_files-shaped (path, lines, defs) tuples names only the paths: its output is under 1,000 characters for a 10,000-line hot file; given plain paths it is unchanged — verify with `python3 plugin/tests/run.py test_lanes -k SpeedBrief`
- [x] a builder brief with a section line over 4,000 characters is cut with a note, and one over the size cap is refused with each section's size, not only warned — verify with `python3 plugin/tests/run.py test_lanes -k BriefSize`
## Non-goals
## Approach (options → choice → why)
1) Pass paths: speed_brief accepts either paths or (path, ...) tuples and names only the path strings; likely outcome: the Speed line names files, briefs drop to tens of KB. 2) Change the call site only (speed_brief([f[0] for f in files])); fails if: another caller passes tuples again later. 3) A hard backstop in the brief writer: any single brief line over 4,000 characters is cut with a note naming the section, and a brief over the existing size cap (lanes.py ~5372, which only warns) is refused with the section sizes, as cli.py ~9735 already refuses; likely outcome: no future section can balloon unseen. 4) do less: only the call site; fails if: the next tuple-or-blob bug ships the same way. 5) use what exists: hot_path_files and the existing brief size cap; likely outcome: about 20 new lines in lanes.py, no new module. Choice 1+3+5 (85%): fix the shape at the function, keep the call site, add the backstop that already exists in cli.py.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py; past FIXes T-5386, T-5471, T-5906, T-6332, T-6548.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_lanes.py: speed_brief with tuple input (SpeedBrief) and the brief line and size backstop (BriefSize)
2. [x] lanes.speed_brief and hot_path_files take paths or tuples; the brief writer cuts over-long lines and refuses an oversize brief; run test_lanes -k Speed and -k Brief, then python3 plugin/tests/run.py test_lanes
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedBrief [ran] [world c30dcdb9a4] (2026-11-29T18:49:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefSize; did you mean -k test_lane_stats_rates_landing_by_brief_size? [ran] [world c30dcdb9a4] (2026-11-29T18:49:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → ✗ exit 1 · Ran 2 tests in 6.3s (1 jobs, 16 at a time; slowest: SpeedBrief 0s; cpu 5.5 s) / FAILED (1 classes: test_lanes.SpeedBrief) [ran] [tree e48286d3ff46] [world c30dcdb9a4] (2026-11-29T18:54:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: SpeedBrief 0s; cpu 1.5 s) / OK [ran] [tree cc3d9da59311] [world c30dcdb9a4] (2026-11-29T18:54:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: SpeedBrief 0s; cpu 1.5 s) / OK [ran] [tree cc3d9da59311] [world c30dcdb9a4] (2026-11-29T18:54:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → ✗ exit 1 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: BriefSize 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.BriefSize) [ran] [tree cc3d9da59311] [world c30dcdb9a4] (2026-11-29T18:54:57Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: BriefSize 0s; cpu 1.5 s) / OK [ran] [tree b79040e4fe85] [world c30dcdb9a4] (2026-11-29T18:55:03Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: BriefSize 0s; cpu 1.5 s) / OK [ran] [tree b79040e4fe85] [world c30dcdb9a4] (2026-11-29T18:55:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: SpeedBrief 0s; cpu 1.4 s) / OK [ran] [tree b79040e4fe8535213fa08429141dcab2ff539357] [world c30dcdb9a4] (2026-11-29T19:06:20Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: BriefSize 0s; cpu 1.4 s) / OK [ran] [tree b79040e4fe8535213fa08429141dcab2ff539357] [world c30dcdb9a4] (2026-11-29T19:06:20Z)
- (audit intent) `read the diff 20d40050e8..03f46528d7: hot_path_files names only the path of a (path, lines, defs) tuple; brief_line_cut and brief_size_check run after redact, before the brief file is written` → the speed line names paths, briefs bounded [tree b79040e4fe85] (2026-11-29T19:06:48Z)
- (audit edge) `replayed the line cut over all 1,447 existing builder briefs in audits/: before, max 1,528,688 chars (T-6357); after, max 39,127, p99 27,096, median 9,392; none over the 150,000 cap, so the refusal blocks no brief seen so far (3.8x headroom)` → no existing brief refused; empty tuple and plain path handled [tree b79040e4fe85] (2026-11-29T19:06:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b79040e4fe85] (2026-11-29T19:10:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7e0e8a8cae2b] (2026-11-29T19:12:14Z)
- (audit intent) `fm audit run (findings deferred to T-8185)` → ok [tree 7e0e8a8cae2b] (2026-11-29T19:12:15Z)
- (audit adversary) `fm audit run (findings deferred to T-8185)` → ok [tree 7e0e8a8cae2b] (2026-11-29T19:12:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedBrief` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: SpeedBrief 0s; cpu 1.3 s) / OK [ran] [tree 90d395d2c030] [world c30dcdb9a4] (2026-11-29T21:24:59Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BriefSize` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: BriefSize 0s; cpu 1.2 s) / OK [ran] [tree 90d395d2c030] [world c30dcdb9a4] (2026-11-29T21:24:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 176d645ae5)` → as recorded before the merge, after lane tip 176d645ae5 [tree 90d395d2c030] (2026-11-29T21:24:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 176d645ae5)` → as recorded before the merge, after lane tip 176d645ae5 [tree 90d395d2c030] (2026-11-29T21:24:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 176d645ae5)` → as recorded before the merge, after lane tip 176d645ae5 [tree 90d395d2c030] (2026-11-29T21:24:59Z)
## Log
- 2026-11-29T18:47:55Z created
- 2026-11-29T18:49:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8158.builder.md
- 2026-11-29T18:54:13Z focused
- 2026-11-29T18:54:13Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T18:54:27Z focused
- 2026-11-29T21:24:34Z merged worktree-agent-a7094f15a3588d28b in merge train
- 2026-11-29T21:25:04Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T21:25:07Z done
- 2026-11-29T21:25:07Z land: close commit pending
- 2026-11-29T21:25:17Z committed bb7eb764be (1 file)
- 2026-11-29T21:25:18Z land: close committed
- 2026-11-29T21:25:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7094f15a3588d28b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-5604 [FEATURE M, blocked, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its…
- T-5682 [PERFORMANCE M, done, 4 steps] Code-start card in the builder contract and brief: the brief carries the outline of each… — lesson: Cap a brief section by bytes an…
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
