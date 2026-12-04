---
id: T-6064
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-30T07:13:01Z
asked: verbatim
builder_model: sonnet
base: 9268f11eb58e420bb29abd238154808972716b8c
base_tree: 82e56e8f00c3e25e94d30444e40902f99f427e33
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-23T00:55:48Z
plan0_scope: []
pilot_for: 2026-11-23T01:59:30Z
review_tree: 0453e34473ad
pilot_tip: 16958fc8adef38a5b42dc467e28d52bed65dc00e
pilot_done_for: 2026-11-23T01:59:30Z
pilot_done_tip: 7dc67a06adb6409d3fba2251d88ec92f617cb462
pilot_outcome: exception
reviewed_tip: 7dc67a06adb6409d3fba2251d88ec92f617cb462
ptier: risky
ptier_why: sensitive: sha1(
accepted_tip: 7dc67a06adb6409d3fba2251d88ec92f617cb462
accepted_at: 1795399179.3
lane_stop: merged 2026-11-23T02:11:00Z
lane_stop_tip: 16958fc8adef38a5b42dc467e28d52bed65dc00e
builder_returned: 2026-11-23T01:59:30Z
verified: strong
unproven: [docs, perf-typed]
---
# Read dedupe for subagents: within one builder or reviewer session a repeated Read of…
## Raw request
> PERF: Read dedupe for subagents: within one builder or reviewer session a repeated Read of unchanged content returns a short "unchanged since turn N" note (or only the changed hunks) instead of the whole file; never in a session that compacted
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: repeated-read bytes per builder session are measured before and after; a repeated unchanged Read returns the note; a changed file returns its changed hunks; a compacted session gets full reads
## Interpretation
Subagents re-read the same unchanged files many times per session, and each repeat costs the whole file again on every later turn. Reading 1 (chosen): a PreToolUse Read hook keeps, per session and agent, the hash of each file range read; a repeat Read of unchanged content returns a short note ('unchanged since your read at call N') instead of the content, a changed file returns only its changed hunks when they are small, and a second ask for the same range right after a note always passes (so a model whose earlier result was cleared is never stuck); a session that compacted or cleared starts fresh; the same rule applies in Sampo's own headless/local tool loop. Repeated-read bytes are counted before and after. Reading 2: tell the model not to re-read; ruled out, advice in prompts did not change it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a repeat Read of an unchanged range in the same session and agent gets the unchanged note instead of the content; a changed file gets its changed hunks when small, else the full read; a second ask right after a note passes; a compacted session and a different agent get full reads; the headless tool loop applies the same rule — verify with `python3 plugin/tests/run.py test_hooks -k ReadDedupe`
- [x] repeated-read bytes per session are counted and shown in sampo cost, before and after — verify with `python3 plugin/tests/run.py test_cost -k RepeatReads`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: hooks.py's PreToolUse Read path (_big_read_note, _first_time session keys, _read_call), the SessionStart compact source and PostCompact hook to reset, and the headless tool loop for parity; the store is a small per-session file keyed by session and agent id. fails if: the harness clears old tool results mid-session without a compact event: the second-ask pass covers it, and the counter shows how often it fires. 2) Cache file contents and serve them. fails if: still costs the bytes. 3) Do less: count repeats only. fails if: saves nothing. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ReadDedupe (unchanged note, changed hunks, second-ask pass, compact reset, agent isolation, headless parity) and RepeatReads, red on trunk
2. [x] the Read hook store and note; the reset on compact; the headless loop hook; the counter in cost
## Resume here
<!-- auto -->
- 2026-11-23T01:24:33Z steps 2/2 done
- git: worktree-agent-a115d265f452c951d; 8 uncommitted: docs/map/guide-1.md, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py, plugin/tests/run.py, plugin/tests/test_cost.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/run.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, docs/map/guide-1.md
## Docs impact
docs/map/guide-1.md (the Read hook), docs/map/ops-2.md (cost --repeat-reads)
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_cost -k RepeatReads 2>&1 | tail -30` → exit 0 · Ran 2 tests in 9.1s (1 jobs, 16 at a time; slowest: RepeatReads 0s; cpu 5.3 s) / OK [ran] [tree 5a697d03ba21] [world c30dcdb9a4] (2026-11-23T01:02:29Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k RepeatReads 2>&1 | tail -30` → exit 0 · Ran 2 tests in 9.1s (1 jobs, 16 at a time; slowest: RepeatReads 0s; cpu 5.3 s) / OK [ran] [tree 5a697d03ba21] [world c30dcdb9a4] (2026-11-23T01:02:29Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe 2>&1 | tail -60` → ✗ exit 1 · Ran 10 tests in 7.8s (1 jobs, 16 at a time; slowest: ReadDedupe 2s; cpu 2.3 s) / FAILED (1 classes: test_hooks.ReadDedupe) [ran] [tree 5a697d03ba21] [world c30dcdb9a4] (2026-11-23T01:02:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe 2>&1 | tail -30` → ✗ exit 1 · Ran 10 tests in 4.4s (1 jobs, 16 at a time; slowest: ReadDedupe 2s; cpu 2.3 s) / FAILED (1 classes: test_hooks.ReadDedupe) [ran] [tree a3e96826e0a4] [world c30dcdb9a4] (2026-11-23T01:02:55Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe 2>&1 | tail -20` → exit 0 · Ran 10 tests in 3.0s (1 jobs, 16 at a time; slowest: ReadDedupe 2s; cpu 2.5 s) / OK [ran] [tree 29262e0bad8a] [world c30dcdb9a4] (2026-11-23T01:03:07Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ReadDedupe 2>&1 | tail -20` → exit 0 · Ran 10 tests in 3.0s (1 jobs, 16 at a time; slowest: ReadDedupe 2s; cpu 2.5 s) / OK [ran] [tree 29262e0bad8a] [world c30dcdb9a4] (2026-11-23T01:03:07Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 10 tests in 17.9s (1 jobs, 16 at a time; slowest: ReadDedupe 2s; cpu 2.6 s; waited 14 s of 18 s wall for a slot (80%), 14 s summed over jobs) / OK [ran] [tree 29262e0bad8a] [world c30dcdb9a4] (2026-11-23T01:06:20Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k RepeatReads` → exit 0 · Ran 2 tests in 17.6s (1 jobs, 16 at a time; slowest: RepeatReads 0s; cpu 1.4 s; waited 16 s of 18 s wall for a slot (89%), 16 s summed over jobs) / OK [ran] [tree 29262e0bad8a] [world c30dcdb9a4] (2026-11-23T01:06:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 7.5s (1 jobs, 16 at a time; slowest: ReadDedupe 6s; cpu 4.6 s) / OK [ran] [tree 72399a14a4d1] [world c30dcdb9a4] (2026-11-23T01:22:13Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k RepeatReads` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: RepeatReads 0s; cpu 1.3 s) / OK [ran] [tree e1724a879903] [world c30dcdb9a4] (2026-11-23T01:24:28Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe 2>&1 | tail -4` → exit 0 · Ran 21 tests in 5.8s (1 jobs, 16 at a time; slowest: ReadDedupe 4s; cpu 4.2 s) / OK [ran] [tree 0397b0ac8ab5] [world c30dcdb9a4] (2026-11-23T01:26:49Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 4.4s (1 jobs, 16 at a time; slowest: ReadDedupe 3s; cpu 3.7 s) / OK [ran] [tree 0453e34473ad] [world c30dcdb9a4] (2026-11-23T01:29:48Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k RepeatReads` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: RepeatReads 0s; cpu 0.9 s) / OK [ran] [tree 0453e34473ad] [world c30dcdb9a4] (2026-11-23T01:29:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0453e34473ad] (2026-11-23T01:33:03Z)
- (audit intent) `pilot 5-lens review, one fix round: private 0600 store, Post-only record, off switch` → ok [tree 0453e34473ad] (2026-11-23T01:34:20Z)
- (audit edge) `unchanged, changed twice, failed read never kept, compaction reset, lock busy fails open to a whole read; 21 ReadDedupe tests` → ok [tree 0453e34473ad] (2026-11-23T01:34:20Z)
- (audit maintainer) `_read_range/_read_dedupe/_read_record, docs guide-1 and ops-2, operator switch listed` → ok [tree 0453e34473ad] (2026-11-23T01:34:20Z)
- (audit adversary) `sha1 is change detection only: a collision needs attacker-made content matching a range the same agent already read, and its effect is a stale-note read inside that session, no privilege; stored text excludes credential and secret-named files, store 0600 in a 0700 folder re-chmodded if loose, write failure or busy lock fails open to a whole read; paths realpath-keyed` → held [tree 0453e34473ad] (2026-11-23T01:34:21Z)
- (audit intent) `pilot 5-lens review, one fix round, then a merge plus a fix for the fast-path equivalence the land caught` → ok [tree ec2de738cde7] (2026-11-23T01:59:38Z)
- (audit edge) `first Read leaves no state on either path; a store makes sampo-fast hand Reads to Python, ranged or not, other agent's store ignored; test_fast_equiv 65, test_hooks 612, ReadDedupe and RepeatReads green` → ok [tree ec2de738cde7] (2026-11-23T01:59:38Z)
- (audit maintainer) `MIRRORS hash re-recorded by the test's printer, no hand-edited fixtures, tree() normalizes the lock holder line` → ok [tree ec2de738cde7] (2026-11-23T01:59:38Z)
- (audit adversary) `sha1 is change detection only, a collision gives a stale note within the same agent's session; stored text excludes credential and secret-named files; store 0600 in 0700; the Rust gate validates session and agent ids before touching the store path; a busy lock fails open to a whole read` → held [tree ec2de738cde7] (2026-11-23T01:59:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReadDedupe` → exit 0 · Ran 21 tests in 7.6s (1 jobs, 16 at a time; slowest: ReadDedupe 5s; cpu 4.5 s) / OK [ran] [tree e0c418a4c1e6] [world c30dcdb9a4] (2026-11-23T02:11:33Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k RepeatReads` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: RepeatReads 1s; cpu 1.4 s) / OK [ran] [tree e0c418a4c1e6] [world c30dcdb9a4] (2026-11-23T02:11:33Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc67a06a)` → as recorded before the merge, after lane tip 7dc67a06a [tree e0c418a4c1e6] (2026-11-23T02:11:33Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc67a06a)` → as recorded before the merge, after lane tip 7dc67a06a [tree e0c418a4c1e6] (2026-11-23T02:11:33Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc67a06a)` → as recorded before the merge, after lane tip 7dc67a06a [tree e0c418a4c1e6] (2026-11-23T02:11:33Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7dc67a06a)` → as recorded before the merge, after lane tip 7dc67a06a [tree e0c418a4c1e6] (2026-11-23T02:11:33Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:55:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6064.builder.md
- 2026-11-23T00:55:48Z focused
- 2026-11-23T00:55:48Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T01:10:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:29:57Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:47:54Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Installer, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded)
- 2026-11-23T01:49:48Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Installer, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded)
- 2026-11-23T01:59:30Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T02:11:00Z merged worktree-agent-a115d265f452c951d in merge train
- 2026-11-23T02:11:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:12:08Z done
- 2026-11-23T02:12:08Z land: close commit pending
- 2026-11-23T02:29:15Z committed 063fa7303 (1 file)
- 2026-11-23T02:29:15Z land: close committed
- 2026-11-23T02:29:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a115d265f452c951d
- 2026-11-30T07:13:01Z measured effect (brainstorm T-8623 round 3): large identical Read repeats in transcripts were 37-42% of Read results before 2026-11-23 and 0-3% a day since; Grep repeats 0%, Bash 0-2%; it covers Read only and no Grep variant is needed today
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6062 [PERFORMANCE M, planned, 2 steps] Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note…
- T-6065 [CLEAN M, planned, 2 steps] Fold follow-ups into the unlanded parent lane: a review finding or follow-up on a lane…
- T-6060 [FEATURE M, active, 3 steps] Cost meter against native: dollars per landed lane across all roles (lead, builders,…
- decision 2026-11-13: T-4547: the 30-runs-without-a-prompt clause of its criterion is dropped; the fallback with a seen stamp now compares whole seconds and counts the se…
## Close fields
CHANGELOG: A repeat Read of a range the same session and agent already read gets a short note (or only the changed hunks) instead of the text again, in Claude Code and in the headless loop, and sampo cost --repeat-reads counts repeated-read characters per session (T-6064).
TITLE: Read dedupe for subagents: unchanged-range note, changed hunks, repeat-read counter (T-6064)
LESSON: Dedupe a repeated read only where the model is known to hold the earlier result: reset on compaction, key by agent, and let the ask right after a note through.
NUMBERS: none: measured by sampo cost --repeat-reads on real transcripts after the plugin ships (no before/after figure yet)
DOCS: docs/map/guide-1.md (the Read hook), docs/map/ops-2.md (cost --repeat-reads)
LENSES: cost: one store read and write per Read of 800+ bytes, up to 2 MB scanned, x ~100 agents, no model calls; error: any hook failure is logged and the read goes ahead, so it fails open; races: parallel reads by one agent last-write-wins, worst case a full read; test: ReadDedupe.test_an_unchanged_repeat_gets_the_note_and_the_second_ask_goes_through; input: file path realpath'd, session and agent ids regex-checked before use as a filename, store text capped at 40k and decompression bounded.
## Measurements
none: measured by sampo cost --repeat-reads on real transcripts after the plugin ships (no before/after figure yet)
## Lessons
- Dedupe a repeated read only where the model is known to hold the earlier result: reset on compaction, key by agent, and let the ask right after a note through.
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_hooks.py
- plugin/tests/test_cost.py
- docs/map/guide-1.md
- docs/map/ops-2.md
- plugin/tests/run.py
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/ops-1.md
- docs/map/ops-5.md
- plugin/data/model-prices.json
- plugin/data/native-reference.json
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/gatemap.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/selfgate.py
