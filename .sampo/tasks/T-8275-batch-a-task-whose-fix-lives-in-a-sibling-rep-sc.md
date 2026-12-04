---
id: T-8275
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/edit.py, plugin/lib/sampo/core.py, plugin/tests/test_scope_roots.py, plugin/tests/test_scope_map.py, plugin/tests/test_core.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:02Z
updated: 2026-11-30T03:59:54Z
asked: derived
batch: [T-3763, T-7602]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run]
lane_branch: foreman/T-8275
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T02:54:28Z
plan0_scope: [plugin/lib/sampo/map.py]
builder_model: haiku
review_tree: a46d862019f2
changes_asked: aa33812794f2d2eef
changes_asked_at: 2026-11-30T03:12:36Z
changes_asked_tree: 8f1e0e7c1da2
ptier: normal
ptier_why: claimed M; 5 files; 212 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/edit.py
verified: strong
unproven: [meaning]
pilot_for: tip:6e063209837bf797b451948d06ea56ca4e727396
builder_returned: 2026-11-30T03:44:28Z
returned_tip: 8a21c9693d82cb90a8048008ad4b77d2550527e0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:6e063209837bf797b451948d06ea56ca4e727396
pilot_done_tip: 6e063209837bf797b451948d06ea56ca4e727396
pilot_done_at: 2026-11-30T03:46:51Z
pilot_exc_tip: 6e063209837bf797b451948d06ea56ca4e727396
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:46:51Z
deferred_to: T-8553
deferred_tree: a46d862019f2
reviewed_tip: 9aeb229dd13ac644fb9f5c05a28314b6bd677b3c
accepted_tip: 9aeb229dd13ac644fb9f5c05a28314b6bd677b3c
accepted_at: 1796010617.3
---
# Batch: A task whose fix lives in a sibling rep…; Scope map freshness: _map_links compare…
## Raw request
> T-3763: FIX: a task whose fix lives in a sibling repo the project vendors can't use sampo edit there. yeerr's T-0018 (self-healing yt-dlp) needs app.py changes in /home/…/projects/music-fndr, which yeerr copies in with scripts/vendor-music.sh; sampo edit --file refused '../music-fndr/app.py: outside the project' (2026-11-07 23:19), and sampo edit without a focused task refused first. Let a task name an extra root in its scope (scope += ../music-fndr, recorded with why), so edit, sub --apply and the guard treat that repo's files as the task's; the finish commits each repo's own files in its own repo; or route the edit to that repo's own Sampo project when it has one
> T-7602: FIX: scope map freshness: _map_links compares the map's recorded root HEAD, not the caller's worktree HEAD; lanes share the project dir, so a lane can use another worktree's map (T-6341 review)
## Interpretation
Reading 1: do T-3763, T-7602 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8275. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3763: A task whose fix lives in a sibling repo the project vendors can't use sampo edit there.… works — verify with `python3 plugin/tests/run.py test_scope_roots -k extra_root`
- [x] T-7602: Scope map freshness: _map_links compares the map's recorded root HEAD, not the caller's… works — verify with `python3 plugin/tests/run.py test_scope_map -k worktree_head`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the task's scope takes an extra root (scope += ../music-fndr, recorded with why), and edit, sub --apply and the guard read it; fails if: the guard resolves roots from the project path only and ignores the recorded extra root. 2. route to the sibling's own Sampo project: likely outcome: works only where music-fndr has its own project, which yeerr's vendored copy may lack, so it is a fallback. 3. do less: keep the refusal and make the sibling edit a manual step; likely outcome: T-3763 stays unfixed and yeerr's T-0018 stays blocked. Choice 1 (60%): the brief names it first, it covers edit, sub and the guard, and the per-repo finish keeps each repo's files in its own history; route 2 stays as fallback. T-7602 is independent of the root choice: key the map check to the caller's worktree HEAD; fails if: lanes share the project dir and the check still reads the recorded root HEAD.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_affected_changelog.py, docs/map/ops-1.md, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/test_affected_symbols.py; past FIXes T-6689.
## Execution prompt
## Steps
1. [x] T-3763: A task whose fix lives in a sibling repo the project vendors can't use sampo edit there.…
2. [x] T-7602: Scope map freshness: _map_links compares the map's recorded root HEAD, not the caller's…
## Resume here
<!-- auto -->
- 2026-11-30T03:11:36Z steps 2/2 done
- git: foreman/T-8275; 5 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/edit.py, plugin/tests/test_core.py, plugin/tests/test_scope_map.py, plugin/tests/test_scope_roots.py
- touched since last checkpoint: plugin/tests/test_scope_roots.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/core.py, plugin/tests/test_core.py, plugin/tests/test_scope_map.py
- failures met: core.py
## Docs impact
none: no doc states the sibling refusal; edit.py's module docstring now says a scope may name a sibling file by its ../ path (T-3763)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 2.0 s) / OK [ran] [tree df94f95287c1] [world c30dcdb9a4] (2026-11-30T03:01:05Z)
- (step 2) `python3 plugin/tests/run.py test_scope_map -k worktree_head` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: ScopeMap 0s; cpu 1.2 s) / OK [ran] [tree df94f95287c1] [world c30dcdb9a4] (2026-11-30T03:01:07Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_scope_roots -k extra_root 2>&1 | tail -40` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 1.4 s) / OK [ran] [tree 89e1033824f5] [world c30dcdb9a4] (2026-11-30T03:07:32Z)
- (step 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 2.0 s) / OK [ran] [tree 8f1e0e7c1da2] [world c30dcdb9a4] (2026-11-30T03:09:21Z)
- (step 2) `python3 plugin/tests/run.py test_scope_map -k worktree_head` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ScopeMap 0s; cpu 1.3 s) / OK [ran] [tree 8f1e0e7c1da2] [world c30dcdb9a4] (2026-11-30T03:09:25Z)
- (audit intent) `fm-reviewer pass (audit prep brief)` → Round 1 gap: finish per-repo commit and the sibling why record are not in this diff; decided and captured as T-8536, criteria unchanged. Scope widened and logged. [tree f3cab677bc8d] (2026-11-30T03:16:47Z)
- (audit adversary) `fm-reviewer pass (audit prep brief)` → HIGH fixed: builder confine now passed to the guard (red test none needed: hooks rule). MEDIUM fixed: scope naming a sibling .git path is refused (test_a_scope_naming_a_sibling_git_folder_writes_nothing_there). Scope '..' and wildcard repo parts name no repo (test_a_scope_glob_above_the_project_names_no_sibling_file_by_wildcard, red before the fix). [tree f3cab677bc8d] (2026-11-30T03:16:47Z)
- (audit edge) `fm-reviewer pass (audit prep brief)` → Edge findings: os.getcwd OSError already caught in _map_links (refuted, no change). Docstring names the caller's worktree HEAD (fixed). Real-cwd worktree test added (test_a_real_cwd_in_a_worktree_at_another_head_reads_no_map_links, passes). [tree f3cab677bc8d] (2026-11-30T03:16:47Z)
- (step 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → ✗ exit 1 · Ran 2 tests in 5.7s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 4.9 s) / FAILED (1 classes: test_scope_roots.ScopeRoots) (start tree + this task's tests) [ran] [tree f3cab677bc8d] [world c30dcdb9a4] (2026-11-30T03:17:00Z)
- (step 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 1.7 s) / OK [ran] [tree f3cab677bc8d] [world c30dcdb9a4] (2026-11-30T03:17:00Z)
- (ac 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T03:17:00Z [ran] [tree f3cab677bc8d] [world c30dcdb9a4] (2026-11-30T03:17:18Z)
- (ac 2) `python3 plugin/tests/run.py test_scope_map -k worktree_head` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: ScopeMap 0s; cpu 0.9 s) / OK [ran] [tree f3cab677bc8d] [world c30dcdb9a4] (2026-11-30T03:17:18Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the audit-prep brief; HIGH confine and .git scope fixed with tests; edge finding on os.getcwd refuted (already guarded)` → real-cwd worktree test and the docstring fix; the OSError path is already caught in _map_links [tree f3cab677bc8d] (2026-11-30T03:17:18Z)
- (ac 1) `python3 plugin/tests/run.py test_scope_roots -k extra_root` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: ScopeRoots 1s; cpu 2.1 s) / OK [ran] [tree b7cc6707dfd36d5ea4b2e4934e7a9b3d04bddbd1] [world c30dcdb9a4] (2026-11-30T03:44:40Z)
- (ac 2) `python3 plugin/tests/run.py test_scope_map -k worktree_head` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: ScopeMap 0s; cpu 1.3 s) / OK [ran] [tree b7cc6707dfd36d5ea4b2e4934e7a9b3d04bddbd1] [world c30dcdb9a4] (2026-11-30T03:44:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b7cc6707dfd3] (2026-11-30T03:46:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b7cc6707dfd3] (2026-11-30T03:47:22Z)
- (audit intent) `fm audit run (findings deferred to T-8553)` → ok [tree a46d862019f2] (2026-11-30T03:50:14Z)
- (audit adversary) `fm audit run (findings deferred to T-8553)` → ok [tree a46d862019f2] (2026-11-30T03:50:14Z)
- (audit edge) `fm audit run (findings deferred to T-8553)` → ok [tree a46d862019f2] (2026-11-30T03:50:15Z)
## Log
- 2026-11-29T23:25:02Z created
- 2026-11-30T02:53:49Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:54:23Z planning pass: scope plugin/lib/sampo/map.py
- 2026-11-30T02:54:26Z lane: ~/.claude/foreman.lanes/T-8275 on foreman/T-8275
- 2026-11-30T02:54:28Z focused
- 2026-11-30T02:54:28Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T02:56:06Z set scope=['plugin/lib/sampo/edit.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_scope_roots.py', 'plugin/tests/test_scope_map.py']
- 2026-11-30T02:56:07Z scope widened: edit.py (sibling-root write), core.py (_map_links caller worktree HEAD), two new test modules
- 2026-11-30T03:08:24Z set scope=['plugin/lib/sampo/edit.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_scope_roots.py', 'plugin/tests/test_scope_map.py', 'plugin/tests/test_core.py']
- 2026-11-30T03:08:24Z scope widened: test_core.py (ScopeCoversOwnTests and MapLinksBounded stand their caller via core._caller_dir, T-7602)
- 2026-11-30T03:17:32Z done
- 2026-11-30T03:17:43Z committed 6e06320983 (6 files)
- 2026-11-30T03:44:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:46:51Z lane pilot: tip moved during review (lane was at 6e063209837b, now 8a21c9693d82); nothing accepted, rerun the pilot
- 2026-11-30T03:59:54Z lane removed: ~/.claude/foreman.lanes/T-8275 (branch foreman/T-8275 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_changelog.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_subprocess.py, plugin/tests/test_affected_symbols.py, …
## Why not caught
The T-3763 tests only named a concrete sibling file and an unnamed one; no test put .. or ../*/app.py in scope, so the subtree rule stayed invisible.
## Lessons
- A bare .. scope entry matched every ../ path: glob_match treats a bare path as a subtree. A ../ scope entry names a sibling only with a concrete repo part.
## Files touched
- plugin/tests/test_scope_roots.py
- plugin/tests/test_scope_map.py
- plugin/lib/sampo/edit.py
- plugin/lib/sampo/core.py
- plugin/tests/test_core.py
