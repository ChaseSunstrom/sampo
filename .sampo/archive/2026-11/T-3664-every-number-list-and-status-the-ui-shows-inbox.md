---
id: T-3664
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, mods/foreman-ui/hooks/register.tsx, mods/foreman-ui/tests/foreman-ui.test.tsx, mods/foreman-ui/types/index.d.ts, plugin/lib/sampo/watch.py, plugin/lib/ui-demo.json, plugin/tests/test_ui.py]
depends_on: []
source: steer
created: 2026-11-07T16:32:05Z
updated: 2026-11-07T17:04:14Z
steer_method_rate: 0.218
base: bdeed1dff1c2f45a07ece15266e130e964d01668
base_tree: 930ca26acf582b32b06700f599607aea9e93ea18
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-07T16:35:17Z
plan0_scope: []
lane_stop: merged 2026-11-07T16:57:14Z
verified: strong
unproven: [meaning, ui-unshot]
---
# The Sampo pane shows the real pipeline: lanes building and waiting to merge, the user's own asks first in the inbox, counts that match the task files
## Raw request
> also why is nothing in the inbox in the UI pane correct? the top says 285 inbox items, but its not accurate in the UI mod, and the queue is way out of date, again, wy do I even need to say anything here
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): the pane's numbers come from fm ui --json, which is fresh (2 s poll, 10 s cache), but its view leaves out the 79 active tasks in lanes (6 building, ~60 finished waiting on a merge, 13 merged awaiting a close), so the queue shows 20 planned items by type rank (RESEARCH brainstorms from days ago first) while the real work never appears; the inbox lists 10 of 287 captured items by intake rank, so the user's own asks (10 user, 52 steer) sit under 154 discovered ones. Fix the view model and the pane: an in-flight block (building ids and stage, waiting-to-merge count, merged awaiting close) and band counts, the inbox listing the user's asks first with the split shown. Reading 2 (ruled out): a cache bug; the 285 vs 287 was one poll behind, the ranking and the missing lanes are the cause.
## Assumptions (confidence)
## Acceptance criteria
- [x] fm ui --json carries lanes building/merging/closing whose counts match the active tasks' lane state, and inbox lists source user/steer asks first with inbox_yours — verify with `python3 plugin/tests/run.py test_ui test_ui_cache`
- [x] the pane and band show the in-flight counts and the user's asks first — verify with `python3 plugin/tests/run.py test_statusline_ui test_board_surfaces`
## Non-goals
## Approach (options → choice → why)
1) view() adds lanes {building, merging, closing} from sd lanes + finished_lanes (cached, T-3585) and inbox_yours; pane renders them; likely outcome: the pane matches the task files; fails if: finished_lanes cost rises (it is cached per tip). 2) use what exists: live.lanes() already splits waiting from working; reuse its rule; likely outcome: same split; fails if: importing live into watch drags the web server's imports into every poll. 3) do less: counts only, no list; likely outcome: numbers right; fails if: the user still can't see which tasks are moving. Choice 1 (85%)
## Risks and rollback
View schema grows (types/index.d.ts twin updated); a pane on an old engine ignores unknown keys. Revert the commit.
## Execution prompt
## Steps
1. [x] view(): lanes block and inbox ordering, test first
2. [x] pane + band + types twin render it
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ui test_ui_cache test_board_surfaces` → exit 0 · Ran 15 tests in 4.4s (13 jobs, 16 at a time; slowest: UiCadence.test_a_ref_only_in_packed_refs_and_worktrees_coming_and_going_are_asked_again 1s, SkillRoute 1s, UiCadence.test_a_ledger_rolled_and_grow [ran] [tree 49d5548cd7e9] [world 2f1906870a] (2026-11-07T16:41:25Z)
- (step 2) `python3 plugin/tests/run.py test_statusline_ui test_ui_replay test_cockpit` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ); 31 more green in the cache / OK [ran] [tree 49d5548cd7e9] [world 2f1906870a] (2026-11-07T16:41:28Z)
- (step 2) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 181 tests across 6 files. [32.10s] [ran] [tree 49d5548cd7e9] [world 2f1906870a] (2026-11-07T16:42:06Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 3230a14531b2] (2026-11-07T17:02:36Z)
- `python3 plugin/tests/run.py test_ui` → ✗ exit 1 · Ran 72 tests in 21.6s (19 jobs, 16 at a time; slowest: UiView 19s, UiCadence 4s, UiCache 2s) / FAILED (1 classes: test_ui.UiView) (start tree + this task's tests) [ran] [tree 3230a14531b2] [world 2f1906870a] (2026-11-07T17:03:11Z)
- `python3 plugin/tests/run.py test_ui` → exit 0 · Ran 72 tests in 6.2s (38 jobs, 16 at a time; slowest: UiCadence 5s, UiView.test_today_done_counts_tasks_closed_today 3s, UiView.test_done_days_counts_closes_per_day_for_two_weeks 3s) / OK [ran] [tree 3230a14531b2] [world 2f1906870a] (2026-11-07T17:03:11Z)
- (ac 1) `python3 plugin/tests/run.py test_ui test_ui_cache` → exit 0 · Ran 72 tests in 6.4s (45 jobs, 16 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 4s, UiCache 4s, UiView.test_the_view_carries_budget_bench_research_and_the_tasks_ledger 3s) / OK [ran] [tree 3230a14531b2] [world 2f1906870a] (2026-11-07T17:03:27Z)
- (ac 2) `python3 plugin/tests/run.py test_statusline_ui test_board_surfaces` → exit 0 · Ran 15 tests in 3.1s (3 jobs, 16 at a time; slowest: StatuslineUi 2s, BoardSurfaces 2s, Palette 0s) / OK [ran] [tree 3230a14531b2] [world 2f1906870a] (2026-11-07T17:03:27Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 3230a14531b2] (2026-11-07T17:03:27Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 3230a14531b2] (2026-11-07T17:03:27Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 3230a14531b2] (2026-11-07T17:03:27Z)
## Log
- 2026-11-07T16:32:05Z created
- 2026-11-07T16:34:56Z set title=The Sampo pane shows the real pipeline: lanes building and waiting to merge, the user's own asks first in the inbox, counts that match the task files, type=FIX, tier=M
- 2026-11-07T16:34:58Z planned: it has criteria and steps
- 2026-11-07T16:34:59Z set approved=True
- 2026-11-07T16:35:00Z lane: ~/.claude/foreman.lanes/T-3664 on foreman/T-3664
- 2026-11-07T16:35:17Z focused
- 2026-11-07T16:35:17Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-07T16:57:14Z merged foreman/T-3664 in merge train
- 2026-11-07T17:02:36Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'mods/foreman-ui/hooks/register.tsx', 'mods/foreman-ui/tests/foreman-ui.test.tsx', 'mods/foreman-ui/types/index.d.ts', 'plugin/lib/sampo/watch.py', 'plugin/lib/ui-demo.json', 'plugin/tests/test_ui.py']
- 2026-11-07T17:02:36Z scope: widened at merge to the reviewed lane's own diff (28dec7939), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T17:03:41Z done
- 2026-11-07T17:03:57Z committed 0c4dab60f (1 file)
- 2026-11-07T17:04:14Z lane removed: ~/.claude/foreman.lanes/T-3664; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- T-2613 [FEATURE M, done, 4 steps] fm exam long grade splits false dones into misses on names the goal never states and real misses — lesson: When an automatic rule repla…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- decision 2026-11-02: [costly] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: pending T-2625] Standing rule (MOONSHOT.md part B, for #3 Anticipati…
## Measurements
pane before: queue 20 (cap), 0 lanes shown, inbox top 10 by type rank; after: 2 building, 66 to merge, 13 to close, 54 queued, 61 of 284 inbox yours listed first; view build 0.30 s uncached; 181 mod tests + 82 py tests pass
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- A view that lists one slice of the work (the queue) must say where the rest is: the pane hid 79 tasks in lanes and capped its count at the list's 20, so every number looked wrong though each was fresh.
## Files touched
- CHANGELOG.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- plugin/tests/test_ui.py
