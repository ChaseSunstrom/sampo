---
id: T-5027
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:02Z
updated: 2026-11-25T08:45:19Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:02:03Z
plan0_scope: []
reviewed_tip: 76911fb8b380397c442edd2010a630cd4402e9bf
lane_stop: merged 2026-11-21T21:03:00Z
verified: strong
unproven: [docs]
---
# Board part bigs: the big-task tree in the live snapshot (slice of T-4328)
## Raw request
> Board part bigs: the big-task tree in the live snapshot (slice of T-4328)
## Interpretation
Reading 1 (chosen): add a bigs part to the Board collector so the snapshot carries the big-task tree (T-4223) for the live page. Reading 2 (ruled out): new endpoint, because the snapshot already carries board parts and the page streams it.
## Assumptions (confidence)
## Acceptance criteria
- [x] snapshot board.bigs lists every big task of the project with done/total, wave, children, bounded, never raising — verify with `python3 plugin/tests/run.py test_board`
## Non-goals
## Approach (options → choice → why)
1) use what exists: bigview._tree/_tops/_ctx wrapped by board.part_bigs, PARTS entry, SLOW 5s; likely outcome: ~50 lines, passes. 2) do less: shell out to sampo big status --all --json; fails if: slow and spawns a process per snapshot. 3) new snapshot collector in live.py; fails if: duplicates the board parts cache. Choice 1 (90%): reuses tested code and the cache.
## Risks and rollback
## Execution prompt
## Steps
1. [x] bigview.tree_rows(p) returns the _tree rows; board.part_bigs wraps it capped at 12 trees and 40 children; add to PARTS and SLOW
## Resume here
## Docs impact
docs/board.md (a note on the bigs part and its bounds)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 396679d50e5f] [world c30dcdb9a4] (2026-11-18T21:10:50Z)
- (step 1) `python3 plugin/tests/run.py test_board` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 396679d50e5f] [world c30dcdb9a4] (2026-11-18T21:10:50Z)
- (step 1) `python3 plugin/tests/run.py test_board -k Bigs` → exit 0 · Ran 4 tests in 12.9s (4 jobs, 8 at a time; slowest: Bigs.test_bigs_keeps_twelve_trees_open_ones_first_and_forty_children_saying_how_many_more 8s, Bigs.test_bigs_is_a_snapshot_part_listing_each_big_task_with_done_total_wave_and_children 1s, Bigs.test_bigs_never_raises_it_reads_none_in_the_snapshot_when_the_tree_read_breaks 1s; cpu 4.1 s; waited 9 s of 13 s wall for a slot (73%), 20 s summed over jobs) / OK [ran] [tree 48165bac29e4] [world c30dcdb9a4] (2026-11-18T21:21:44Z)
- (ac 1) `python3 plugin/tests/run.py test_board test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 552 s [ran] [tree 48165bac29e4] [world c30dcdb9a4] (2026-11-18T21:31:50Z)
- (step 1) `python3 plugin/tests/run.py -k bigs test_board` → exit 0 · Ran 5 tests in 9.7s (5 jobs, 8 at a time; slowest: Bigs.test_bigs_keeps_twelve_trees_open_ones_first_and_forty_children_saying_how_many_more 4s, Bigs.test_bigs_with_fourteen_open_keeps_the_newest_twelve_builds_only_those_trees_and_counts_the_cut 1s, Bigs.test_bigs_is_a_snapshot_part_listing_each_big_task_with_done_total_wave_and_children 1s; cpu 4.7 s; waited 7 s of 10 s wall for a slot (69%), 21 s summed over jobs) / OK [ran] [tree 4196a27c9852] [world c30dcdb9a4] (2026-11-18T22:16:39Z)
- (audit intent) `Read diff, bigview.py, board.py collect and live.py; checked criterion against part_bigs and tests; checked cap order` → Initial: 12-tree cap dropped newest open bigs and omitted trees uncounted. Fixed: open-first newest-first order plus bigs_more count; test added. Rest met. [tree 5594a56bf914] (2026-11-18T22:16:59Z)
- (audit adversary) `Followed titles and brief fields to the snapshot JSON; titles pass _t (plain, redact, fit); checked other copied fields` → ok: no path, shell or prompt sink added; id/tier/status/type raw but JSON-escaped, low nit; failures read as None, not fail-open [tree 5594a56bf914] (2026-11-18T22:17:00Z)
- (audit edge) `Walked empty state, unexpanded big, corrupt briefs, missing cost cache, raise inside part_bigs, 5 s cache` → ok: all covered or return None/empty; cap behaviour fixed [tree 5594a56bf914] (2026-11-18T22:17:00Z)
- (audit operator) `Multiplied trees x children x brief pool for forecast_task plus ledger tail per 5 s refresh; checked docs and watch.py` → Initial: forecast ran for every tree before cut. Fixed: tree_rows only= builds trees for the 12 kept tops only; docs accurate [tree 5594a56bf914] (2026-11-18T22:17:00Z)
- (audit maintainer) `Compared tree_rows with task_status --all path, naming, tests vs behaviours` → ok: tree_rows shared, no duplicated helper; tests assert behaviour; 14-open-bigs test added [tree 5594a56bf914] (2026-11-18T22:17:01Z)
- (audit intent) `fm-reviewer 2026-11-19: I checked the HIGH finding against board.PARTS (board.py:652-656) and the test PARTS set (test_board.py:23), and read the two assertEqual(set(...), PARTS) sites at lines 58 and 76.` → The HIGH is fixed: PARTS now holds bigs_more, so both full-key assertions agree with collect and snapshot. Those two existing tests fail without the fix because the board carries an extra key. The two LOWs are handled: SLOW and docs/board.md now name bigs_more, and a comment covers the enums. [tree 640903df572e] (2026-11-19T15:31:47Z)
- (audit edge) `fm-reviewer 2026-11-19: I traced collect (board.py:659-668) for the new SLOW entry, and read part_bigs_more and part_bigs for the cap arithmetic.` → bigs_more is cached under its own key for 5 s, parallel to bigs, so the two can differ by up to 5 s at a boundary; this is harmless for a count. The cap arithmetic (len(tops) - BIGS_MAX, floored at 0) matches the slice at line 210. The new SLOW test only asserts the dict key, not that collect caches [tree 640903df572e] (2026-11-19T15:31:48Z)
- (audit adversary) `fm-reviewer 2026-11-19: I read the fields part_bigs copies into the snapshot (board.py:215-221) and what bigs_more returns.` → Titles go through _t, which redacts and caps them. id, tier, status and type are copied raw; the comment at line 213 calls them brief enums, but nothing in the diff shows they are validated. The values are JSON-escaped and no panel draws them yet. bigs_more is an int, so it leaks nothing. No guard, [tree 640903df572e] (2026-11-19T15:31:48Z)
- (audit operator) `fm-reviewer 2026-11-19: I multiplied out the cost: each snapshot call runs bigs_more at most once per 5 s per project, on top of the cached briefs.` → The added cost is one len() over cached briefs plus a sort-free _tops scan, so it is negligible even with many live pages. Caching it at 5 s removes the per-snapshot recount, which was the point of the SLOW fix. [tree 640903df572e] (2026-11-19T15:31:48Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief, the diff, the merged board.py and test_board.py in the lane, and traced board.collect against the test PARTS set.` → board.bigs lists every big task with done/total, wave, children, bounded and None on failure, and the Bigs tests are present, but the merged test_board PARTS omits bigs_more, which board.PARTS emits, so test_every_part_is_there and test_the_snapshot_carries_the_board fail and the criterion's `run.py [tree b4b62774dfc1] (2026-11-19T16:52:54Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed brief titles and fields into the snapshot JSON and checked for new path, shell, prompt or guard sinks.` → Titles pass through _t (plain, redact, fit); id, tier, status and type are copied raw but are JSON data, with no guard, hook, shell or secret surface touched. [tree b4b62774dfc1] (2026-11-19T16:52:54Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked an empty project, a big with no children, 14 open bigs, 45 children, a raising tree read, and the 5 s cache through part_bigs and tree_r` → Caps, sort order and the empty and unexpanded cases are handled and tested, and collect turns a raise into None; only the test-set mismatch is wrong. [tree b4b62774dfc1] (2026-11-19T16:52:54Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied the per-refresh cost: briefs from the live cache, one _ctx (cost cache read and a bounded ledger tail) and at most 12 trees with` → Bounded at about one tree build per 5 s per project and the cut-before-build fix keeps it flat with many bigs; bigs_more is a cheap scan of cached briefs, though it is outside SLOW. [tree b4b62774dfc1] (2026-11-19T16:52:55Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared tree_rows with the task_status --all path, naming against neighbouring parts, and the four tests against the behaviours they ass` → ok with nits: tree_rows is shared with big status --all, so there is no duplicated helper, and the naming matches. Tests assert behaviour (counts, waves, redaction, caps, None on failure). The gaps are the missing open-cap test and the mocked brief trees. test_board.py maps to no plan step; it is th [tree b4b62774dfc1] (2026-11-19T16:52:55Z)
- (ac 1) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 101 tests in 17.7s (26 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 7s, BoardExport 7s; cpu 52.6 s) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:15:19Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:15:19Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 60a053108ad8] [world c30dcdb9a4] (2026-11-22T02:06:35Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76911fb8b)` → as recorded before the merge, after lane tip 76911fb8b [tree 60a053108ad8] (2026-11-22T02:06:35Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76911fb8b)` → as recorded before the merge, after lane tip 76911fb8b [tree 60a053108ad8] (2026-11-22T02:06:35Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76911fb8b)` → as recorded before the merge, after lane tip 76911fb8b [tree 60a053108ad8] (2026-11-22T02:06:35Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76911fb8b)` → as recorded before the merge, after lane tip 76911fb8b [tree 60a053108ad8] (2026-11-22T02:06:35Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76911fb8b)` → as recorded before the merge, after lane tip 76911fb8b [tree 60a053108ad8] (2026-11-22T02:06:35Z)
## Log
- 2026-11-18T21:00:02Z created
- 2026-11-18T21:00:26Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_board`
- 2026-11-18T21:01:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5027.builder.md
- 2026-11-18T21:02:03Z focused
- 2026-11-18T21:02:03Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:43:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T15:31:47Z review nit (LOW) wf_e53d8952-56e-6/plugin/lib/sampo/board.py:213: The new comment says id, tier, status and type are brief enums, but nothing in the code enforces that. The comment also pushes the line past the file's usual width. If the brief frontmatter is free text, those values reach the snapshot unredacted. Fix: Pass tier and status through a small allow-list or _t(..., 20), or shorten the comment and cite where the enum is validated.
- 2026-11-19T15:31:47Z review nit (LOW) wf_e53d8952-56e-6/plugin/tests/test_board.py:501: The test for bigs_more only checks the key is in SLOW. It does not check that bigs_more equals the cut count, or that collect serves it from the cache. Only the existing test at line 534 covers the count. Fix: Optionally call board.collect twice and assert part_bigs_more runs once, to prove the cache.
- 2026-11-19T16:52:56Z check started on 76911fb8b (pid 1014107, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5027.log)
- 2026-11-19T16:52:56Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T18:55:39Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:00Z merged worktree-wf_e53d8952-56e-6 in merge train
- 2026-11-21T21:15:19Z land: close refused: T-5027 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ 3ffa702627be 76911fb8b 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:06:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:06:45Z done
- 2026-11-22T02:06:52Z committed 031879adc (1 file)
- 2026-11-22T02:06:56Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_e53d8952-56e-6
- 2026-11-25T08:45:19Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_suite_hygiene.SuiteHygiene already fail on 1bcaa150a's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5029 [FEATURE M, planned, 1 steps] Board panel Big tasks: the tree drawn from board.bigs on the live Board (slice of T-4328)
- research T-3811-review: Verdict: changes needed.** The fixes are small, but several cached collectors miss an input, and some now run on a longer TTL than before. [stale…
- T-3731 [FEATURE M, active, 4 steps] Live Board: five new picture panels on real data: SESSIONS (every live session orbiting the machine, context ring gauges), ASKS (the …
- decision 2026-11-02: [revisited: steer-expansion exam. From a user's raw words] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: python3 plugin/tes…
## Close fields
CHANGELOG: The live snapshot's Board now carries a `bigs` part: each big task's done/total, wave, spend and children (12 trees, 40 children each), read from the same tree `sampo big status --all` shows (T-5027).
TITLE: Board part bigs: the big-task tree in the live snapshot (T-5027)
LESSON: When a verb's rows are wanted by a second reader, lift the loop into one shared function that takes the caller's already-loaded inputs, so the second reader neither reloads nor forks the code.
NUMBERS: none: a new snapshot part, no metric moved
DOCS: docs/board.md (a note on the bigs part and its bounds)
## Measurements
none: a new snapshot part, no metric moved
## Lessons
- When a verb's rows are wanted by a second reader, lift the loop into one shared function that takes the caller's already-loaded inputs, so the second reader neither reloads nor forks the code.
## Files touched
- plugin/tests/test_board.py
- plugin/lib/sampo/bigview.py
- plugin/lib/sampo/board.py
- docs/board.md
