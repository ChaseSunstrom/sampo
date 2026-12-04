---
id: T-5769
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T08:17:47Z
updated: 2026-11-22T19:16:53Z
builder_model: sonnet
base: 8bbc2c773aaad5bc92b7c65a7b1d3967c86ba4cf
base_tree: ec2cae67d8698d37c0e9d01f30cd887a3224aed4
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T08:29:26Z
plan0_scope: []
pilot_for: 2026-11-22T09:34:03Z
review_tree: b6ac43322f37
pilot_kind: resolve
resolves: [uncommitted@2026-11-22T18:07:43Z, uncommitted@2026-11-22T18:08:16Z]
resolve_reported: cap
recoveries: [uncommitted@2026-11-22T18:58:29Z]
ptier: risky
ptier_why: sensitive: plugin/tests/test_sessions.py, exec(, sha1(
verified: strong
unproven: [docs, perf-typed]
---
# Context keeper for the lead. When the lead session sits idle at a task boundary with…
## Raw request
> PERF: Context keeper for the lead. When the lead session sits idle at a task boundary with context above 60%, `/compact` plus a one-line focus taken from `sampo resume` is typed into its tmux pane (the session_refresh watcher pattern, at most once per 30 min, never with text in the input box). Without tmux, the Stop hook prints the same compact line for the session to run. Measure cache-read tokens per lead turn before and after.
> CONTEXT: the user 2026-11-22 02:15: "I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons". At 02:20: "I genuinely want to be shocked and surprised when I wake up with how much better everything is". Brainstorm research/brainstorm-20261122-005149 (T-5719, 259 ideas). The strongest clusters are: take the lead out of the chore loop; risk-scaled ceremony; one spawn chokepoint; a compact lead context; local models first; a no-lead drill. Measured: the lead's turns cap throughput near 125 lanes a day, and each lane costs ~256 core-minutes.
## Interpretation
Reading 1: the lead's context is compacted at idle task boundaries once it passes 60%, with a focus line from `sampo resume`, so every later turn re-reads far fewer cached tokens. In tmux this happens automatically; elsewhere the Stop hook gives the line. Reading 2: only a reminder to compact. Chosen: Reading 1, because a reminder costs a turn and is easy to skip, and the cost is in every turn.
## Assumptions (confidence)
## Acceptance criteria
- [x] An idle pane over 60% at a task boundary gets one /compact with the resume focus, none while text is typed or a dialog is open, and none within 30 minutes — verify with `python3 plugin/tests/run.py test_sessions -k keeper`
- [x] Without tmux the Stop hook prints the compact line over 60% — verify with `python3 plugin/tests/run.py test_hooks -k compact_line`
- [x] Context keeper for the lead: an idle lead at a task boundary with context above 60% gets one /compact plus a sampo resume focus line, at most once per 30 min and never with text in the input box; without tmux the Stop hook prints the same line — verify with `python3 plugin/tests/run.py test_keeper -k compact`
- [x] Measure cache-read tokens per lead turn before and after: sampo cost --lead shows the per-turn cache-read median for the 24 h before and after the keeper's first compact — verify with `python3 plugin/tests/run.py test_cost -k lead_cache_read`
## Non-goals
## Approach (options → choice → why)
1) use what exists: Claude Code's own auto-compact near the window limit. Outcome: no code. Fails because it fires only near the limit, so every turn before it pays the full re-read. 2) do less: a Stop-hook line suggesting /compact over 60%. Outcome: cheap. Fails because it needs a lead turn, and in tmux nothing types it. 3) a session keeper in `sampo sessions refresh` (the session_refresh watcher pattern) that runs from the land's or pilot's timer. When a lead pane is idle with an empty input box at a task boundary and its status line shows context above 60%, it types `/compact <focus>`, with the focus from `sampo resume --line`. At most once per 30 minutes per pane, and never while a dialog is open. Without tmux, the Stop hook prints the same line. Cache-read tokens per turn are logged before and after. Outcome: lower cost per turn all night. Fails if the context percentage isn't readable from the pane; then it reads it from the session transcript size (tested). Choice 3 (80%): automatic in tmux, a one-line fallback elsewhere, measured.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-1.md; past FIXes T-3707, T-5470, T-5472.
## Execution prompt
## Steps
1. [x] Write red tests with a fake tmux for the pane states and the 30-minute limit
2. [x] Add the keeper to sampo sessions refresh, plus sampo resume --line
3. [x] Add the Stop-hook fallback, cache-read logging, docs/map and MASTER.md
## Resume here
<!-- auto -->
- 2026-11-22T09:05:27Z steps 3/3 done
- git: worktree-agent-a3643f2b33bea9796; 10 uncommitted: plugin/lib/sampo/bus.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/keeper.py, plugin/lib/sampo/modelup.py, plugin/tests/test_cost.py, plugin/tests/test_hooks.py, plugin/tests/test_keeper.py, plugin/lib/sampo/tmuxpane.py
- touched since last checkpoint: plugin/lib/sampo/tmuxpane.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/modelup.py, plugin/tests/test_cost.py, plugin/lib/sampo/cost.py, plugin/tests/test_hooks.py, plugin/lib/sampo/keeper.py
## Docs impact
MASTER.md fmkeeper bullet, docs/map/files-lib-4.md fmkeeper line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_keeper -k compact` → exit 0 · Ran 14 tests in 5.9s (1 jobs, 16 at a time; slowest: KeeperCompact 4s; cpu 3.3 s) / OK [ran] [tree f8bfd0083535] [world c30dcdb9a4] (2026-11-22T08:44:45Z)
- (step 2) `python3 plugin/tests/run.py test_sessions -k keeper` → exit 0 · Ran 3 tests in 4.0s (1 jobs, 16 at a time; slowest: KeeperPaneStates 1s; cpu 1.7 s) / OK [ran] [tree f8bfd0083535] [world c30dcdb9a4] (2026-11-22T08:44:51Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k compact_line` → exit 0 · Ran 6 tests in 10.8s (1 jobs, 16 at a time; slowest: CompactLine 3s; cpu 2.3 s; waited 6 s of 11 s wall for a slot (55%), 6 s summed over jobs) / OK [ran] [tree f8bfd0083535] [world c30dcdb9a4] (2026-11-22T08:45:07Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k lead_cache_read` → exit 0 · Ran 3 tests in 11.4s (1 jobs, 16 at a time; slowest: LeadCacheRead 1s; cpu 1.3 s; waited 8 s of 11 s wall for a slot (71%), 8 s summed over jobs) / OK [ran] [tree f8bfd0083535] [world c30dcdb9a4] (2026-11-22T08:45:26Z)
- (step 1) `python3 plugin/tests/run.py test_keeper` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 31 more green in the cache / OK [ran] [tree d57d02f06c74] [world c30dcdb9a4] (2026-11-22T09:18:29Z)
- (ac 1) `python3 plugin/tests/run.py test_sessions -k keeper` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: KeeperPaneStates 1s; cpu 1.7 s) / OK [ran] [tree d57d02f06c74] [world c30dcdb9a4] (2026-11-22T09:18:36Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k compact_line` → exit 0 · Ran 9 tests in 5.3s (1 jobs, 16 at a time; slowest: CompactLine 4s; cpu 2.8 s) / OK [ran] [tree d57d02f06c74] [world c30dcdb9a4] (2026-11-22T09:18:42Z)
- (ac 3) `python3 plugin/tests/run.py test_keeper -k compact` → exit 0 · Ran 22 tests in 8.7s (2 jobs, 16 at a time; slowest: KeeperSafety 5s, KeeperCompact 5s; cpu 4.6 s) / OK [ran] [tree d57d02f06c74] [world c30dcdb9a4] (2026-11-22T09:18:52Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k lead_cache_read` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: LeadCacheRead 1s; cpu 1.3 s) / OK [ran] [tree d57d02f06c74] [world c30dcdb9a4] (2026-11-22T09:18:55Z)
- (audit intent) `lead close read of 20c90e4dd against the four criteria and six review items` → pass: keeper types /compact only after claude_here + strict state; one neutral decide() with a reader/sink per harness (CC statusline, sampo code journal row, headless ledger row); cost --lead reports cache creation [tree c0c26a482e1b] (2026-11-22T09:34:29Z)
- (audit adversary) `lead security close read of plugin/lib/sampo/tmuxpane.py: claude_here, state(strict), plain, send` → pass: pane id must be %N; pane command must be claude/node/version; the snapshot pid must be alive with its recorded start time and the pane pid in its ancestor chain; text is plain words ≤300 chars, send refuses control chars and a leading dash and types with -l; bash pane, pid mismatch, reused pid and bare prompt tests send nothing [tree c0c26a482e1b] (2026-11-22T09:34:29Z)
- (audit edge) `lead read: busy pane, lock held >2 s, no ~/.claude/projects, no compact in sampo code` → pass: a detached delayed keeper waits out a busy pane, a held lock returns a locked row, cost --lead no longer raises, sampo code records its own sight/trim [tree c0c26a482e1b] (2026-11-22T09:34:29Z)
- (audit operator) `lead read of the rows and the Stop wiring` → pass: one detached keeper per session after Stop; each decision leaves a keeper_compact row or journal row the operator can read [tree c0c26a482e1b] (2026-11-22T09:34:30Z)
- (audit maintainer) `lead read: tmuxpane shared by bus.wake, modelup and the keeper; c.headless() replaces two copies; shim + MASTER + map lines` → pass with a note: bus.wake and modelup keep the non-strict check (captured as follow-up), smith.phase wiring is try/except-wrapped and only code_tick is tested directly [tree c0c26a482e1b] (2026-11-22T09:34:30Z)
- (ac 1) `python3 plugin/tests/run.py test_sessions -k keeper` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: KeeperPaneStates 1s; cpu 1.6 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:08:20Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k compact_line` → exit 0 · Ran 9 tests in 2.8s (1 jobs, 16 at a time; slowest: CompactLine 2s; cpu 2.4 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:08:20Z)
- (ac 3) `python3 plugin/tests/run.py test_keeper -k compact` → exit 0 · Ran 22 tests in 4.0s (2 jobs, 16 at a time; slowest: KeeperSafety 3s, KeeperCompact 2s; cpu 3.6 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:08:20Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k lead_cache_read` → exit 0 · Ran 4 tests in 1.1s (1 jobs, 16 at a time; slowest: LeadCacheRead 0s; cpu 0.9 s) / OK [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T19:08:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 7c86cbe986df] (2026-11-22T19:08:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 7c86cbe986df] (2026-11-22T19:08:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 7c86cbe986df] (2026-11-22T19:08:20Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 7c86cbe986df] (2026-11-22T19:08:20Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 7c86cbe986df] (2026-11-22T19:08:20Z)
## Log
- 2026-11-22T08:17:47Z created
- 2026-11-22T08:19:35Z steer (the user 2026-11-22 02:30): "everything shouldn't be specific to Claude code but all of sampo". The keeper covers sampo code sessions (its own compaction at 60% at task boundaries), headless sampo run (a fresh context per task from a handoff line) and Claude Code (tmux /compact, or the Stop-hook line).
- 2026-11-22T08:28:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5769.builder.md
- 2026-11-22T08:29:26Z focused
- 2026-11-22T08:29:26Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T08:49:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T09:34:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T18:07:48Z focused
- 2026-11-22T18:08:21Z focused
- 2026-11-22T18:08:53Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries: the lane waits for a person
- 2026-11-22T18:58:29Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a3643f2b33bea9796 removed, work kept on worktree-agent-a3643f2b33bea9796 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-22T19:08:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:08:37Z done
- 2026-11-22T19:08:37Z land: close commit pending
- 2026-11-22T19:16:50Z committed e22492f92 (1 file)
- 2026-11-22T19:16:53Z land: close committed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5768 [PERFORMANCE L, planned, 3 steps] One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- T-5771 [FEATURE M, active, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: The lead's context is kept down: an idle lead over 60% at a task boundary is typed /compact and a one-line focus from sampo resume (tmux, once per 30 minutes, never over typed text or a dialog), or shown the line by the Stop hook without tmux; sampo cost --lead measures cache-read tokens per turn (T-5769).
TITLE: Context keeper for the lead (T-5769)
LESSON: Act on a terminal session only after reading its pane, and let a state file's last-send mark, not the clock alone, bound a repeat.
NUMBERS: none: cache-read tokens per lead turn are logged by sampo cost --lead; the before/after needs real compacts to accrue
DOCS: MASTER.md fmkeeper bullet, docs/map/files-lib-4.md fmkeeper line
## Measurements
none: cache-read tokens per lead turn are logged by sampo cost --lead; the before/after needs real compacts to accrue
## Lessons
- Act on a terminal session only after reading its pane, and let a state file's last-send mark, not the clock alone, bound a repeat.
## Files touched
- plugin/tests/test_keeper.py
- plugin/tests/test_sessions.py
- plugin/tests/test_hooks.py
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmkeeper.py
- plugin/lib/sampo/keeper.py
- plugin/lib/sampo/hooks.py
- MASTER.md
- docs/map/files-lib-4.md
- plugin/lib/sampo/tmuxpane.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/modelup.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/smith.py
- plugin/lib/fmtmuxpane.py
