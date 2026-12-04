---
id: T-5951
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-5948]
source: discovered
created: 2026-11-22T19:36:21Z
updated: 2026-11-22T20:19:39Z
asked: derived
builder_model: sonnet
base: 496cb051d09fce71ba45e6ad6a65675f8adb9ff4
base_tree: 5c09be40e4216a6a3472c4c3bfcf108a90e7247e
predict_minutes: 31
predict_attempts: 1
plan0_at: 2026-11-22T19:41:43Z
plan0_scope: []
pilot_for: 2026-11-22T20:03:59Z
review_tree: da4c6a869075
changes_asked: ad015de5707b9b5a7
changes_asked_at: 2026-11-22T20:00:39Z
changes_asked_tree: da4c6a869075
builder_returned: 2026-11-22T20:03:59Z
reviewed_tip: 77b294dab39b0b01088ec2786c62ddf69932fae1
ptier: risky
ptier_why: sensitive: sha1(
accepted_at: 1795377867.4
lane_stop: merged 2026-11-22T20:14:04Z
verified: strong
unproven: [docs, perf-typed]
---
# sampo tidy --report: every Sampo-owned path's size, age and owner in every project and machine-wide
## Raw request
> sampo tidy --report: every Sampo-owned path's size, age and owner in every project and machine-wide
## Interpretation
Part A of T-5948 (the user: 'improving how much space everything related to sampo takes up, in every project, and here'). Measured 2026-11-22: state 55G (cargo-lanes 47G), worktrees 18G in 110, caches 9.2G; no verb shows the whole footprint or what each cap would free. Reading 1 (chosen): one report, sizes by kind (cargo lane folders, lane worktrees, run cache, logs, outputs, snapshots, ward index, lib sources, plugin caches) per project and in total, with newest use, owner, and what each existing or proposed cap frees. Reading 2: du in docs; ruled out because the next session can't act on it.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo tidy --report lists per project and in total each Sampo-owned kind's size, count, newest use and what its cap would free, within a time budget naming anything it could not size — verify with `python3 plugin/tests/run.py test_tidy -k Footprint`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo tidy already walks snapshots, reverted work, exam leftovers and lanes; add --report (and --json) that sizes each kind with a time budget, reusing prune_cargo_cache(dry=True) for what the cargo cap frees. fails if: sizing 70G takes minutes (bounded by a budget, the rest named). 2) A new sampo footprint verb. fails if: it duplicates tidy's walkers. 3) Do less: print du of state/. fails if: owners and caps are missing. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first over a temp state tree with each kind and two projects; then implement --report and --json in tidy
## Resume here
<!-- auto -->
- 2026-11-22T19:51:33Z step 1/1: test-first over a temp state tree with each kind and two projects; then implement --report and --json in tidy
- git: worktree-agent-af1166788002721da; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/tidy.py, plugin/tests/test_tidy.py
- touched since last checkpoint: plugin/lib/sampo/tidy.py, plugin/lib/sampo/cli.py
## Docs impact
plugin/skills/tidy/SKILL.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → ✗ exit 1 · Ran 7 tests in 6.4s (1 jobs, 16 at a time; slowest: Footprint 1s; cpu 5.7 s) / FAILED (1 classes: test_tidy.Footprint) [ran] [tree fd0c99835c55] [world c30dcdb9a4] (2026-11-22T19:52:35Z)
- (ac 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: Footprint 2s; cpu 2.4 s) / OK [ran] [tree a5e264d1ec06] [world c30dcdb9a4] (2026-11-22T19:52:49Z)
- (step 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: Footprint 2s; cpu 2.4 s) / OK [ran] [tree a5e264d1ec06] [world c30dcdb9a4] (2026-11-22T19:52:49Z)
- (step 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → ✗ exit 1 · Ran 8 tests in 10.2s (1 jobs, 16 at a time; slowest: Footprint 4s; cpu 2.7 s) / FAILED (1 classes: test_tidy.Footprint) [ran] [tree 95d8d4afde35] [world c30dcdb9a4] (2026-11-22T19:53:07Z)
- (step 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 8 tests in 3.1s (1 jobs, 16 at a time; slowest: Footprint 2s; cpu 2.5 s) / OK [ran] [tree 65d38125df18] [world c30dcdb9a4] (2026-11-22T19:53:16Z)
- (ac 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 12 tests in 5.8s (1 jobs, 16 at a time; slowest: Footprint 4s; cpu 3.2 s) / OK [ran] [tree 5c1ffba890ba] [world c30dcdb9a4] (2026-11-22T20:03:04Z)
- (step 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 12 tests in 5.3s (1 jobs, 16 at a time; slowest: Footprint 4s; cpu 3.2 s) / OK [ran] [tree 5c1ffba890ba] [world c30dcdb9a4] (2026-11-22T20:03:12Z)
- (audit intent) `fm-reviewer (haiku) review plus round 2 at 77b294dab` → fixed: per-path top 5 with +K more in text, every item in JSON; caps total sums capped rows only [tree 5c1ffba890ba] (2026-11-22T20:04:23Z)
- (audit edge) `fm-reviewer edge: midway deadline, huge listings` → fixed test-first: a row reads incomplete whenever the deadline passed; scandir with clock checks; 12 Footprint tests green [tree 5c1ffba890ba] (2026-11-22T20:04:23Z)
- (audit adversary) `fm-reviewer adversary: dry run never reaches _drop_lane_folder, links never followed` → clean [tree 5c1ffba890ba] (2026-11-22T20:04:24Z)
- (audit operator) `fm-reviewer operator: on-demand only, no hook path` → clean; briefs now read once per project [tree 5c1ffba890ba] (2026-11-22T20:04:24Z)
- (audit maintainer) `fm-reviewer maintainer LOWs` → fixed: _tree uses lanes.dir_bytes(detail=True), lanes.human imported, no-op removed, type hints [tree 5c1ffba890ba] (2026-11-22T20:04:25Z)
- (ac 1) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 12 tests in 3.8s (1 jobs, 16 at a time; slowest: Footprint 3s; cpu 2.7 s) / OK [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:14:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 77b294dab)` → as recorded before the merge, after lane tip 77b294dab [tree 588705f86700] (2026-11-22T20:14:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 77b294dab)` → as recorded before the merge, after lane tip 77b294dab [tree 588705f86700] (2026-11-22T20:14:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 77b294dab)` → as recorded before the merge, after lane tip 77b294dab [tree 588705f86700] (2026-11-22T20:14:58Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 77b294dab)` → as recorded before the merge, after lane tip 77b294dab [tree 588705f86700] (2026-11-22T20:14:58Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 77b294dab)` → as recorded before the merge, after lane tip 77b294dab [tree 588705f86700] (2026-11-22T20:14:58Z)
## Log
- 2026-11-22T19:36:21Z created
- 2026-11-22T19:37:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5951.builder.md
- 2026-11-22T19:41:43Z focused
- 2026-11-22T19:41:43Z predicted from its closes: 31 min, 1 attempt(s)
- 2026-11-22T19:54:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T20:03:59Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:14:04Z merged worktree-agent-af1166788002721da in merge train
- 2026-11-22T20:15:06Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:15:09Z done
- 2026-11-22T20:15:09Z land: close commit pending
- 2026-11-22T20:19:38Z committed 6e31f693b (1 file)
- 2026-11-22T20:19:39Z land: close committed
- 2026-11-22T20:19:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af1166788002721da
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5948 [PERFORMANCE L, planned, 3 steps] Disk: shrink what Sampo takes up in every project and here, with caps that keep the land fast
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-4543 [FEATURE M, done, 2 steps] FEATURE: disk pressure is invisible until it breaks work: on 2026-11-12 free space fell… — lesson: A test base must pin every machine r…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: sampo tidy --report (and --json) lists, per project and in total, each Sampo-owned kind's size, count, newest use, owner and what its cap would free, within a time budget that names anything it could not size (T-5951)
TITLE: sampo tidy --report: a read-only footprint of every Sampo-owned path (T-5951)
LESSON: A report that sizes disk must share its one walk with the cap logic it predicts (a sized= hand-off), or it walks the biggest tree twice and drifts from what the cap does.
NUMBERS: none: a new read-only report, no measured before
DOCS: plugin/skills/tidy/SKILL.md
LENSES: cost: one bounded walk per kind, 60 s cap by default x 1 call x ~100 agents, only when asked; error: a unit that fails is named in `unsized` and the rest still prints, bad flags exit 2; races: files changing mid-walk give a slightly stale size, nothing is written; test: `test_tidy.Footprint.test_a_size_walk_cut_off_midway_marks_the_row_a_lower_bound`; input: paths come from state and git, links are never followed, and `--budget` is clamped to 0 to 3600 s.
## Measurements
none: a new read-only report, no measured before
## Lessons
- A report that sizes disk must share its one walk with the cap logic it predicts (a sized= hand-off), or it walks the biggest tree twice and drifts from what the cap does.
## Files touched
- plugin/tests/test_tidy.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/cli.py
- plugin/skills/tidy/SKILL.md
