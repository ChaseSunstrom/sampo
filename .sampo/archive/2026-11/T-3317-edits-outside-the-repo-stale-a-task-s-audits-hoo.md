---
id: T-3317
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py]
depends_on: []
source: discovered
created: 2026-11-06T04:23:07Z
updated: 2026-11-09T09:50:09Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:52:14Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py]
builder_returned: 2026-11-06T06:31:19Z
lane_stop: merged 2026-11-08T09:05:56Z
lane_verified: 37fc1977ffc3d3412a155b3148df1185d919bd86
verified: ok
unproven: [typed]
---
# Edits outside the repo don't stale a task's audits
## Raw request
> Edits outside the repo stale a task's audits: hooks.py:3129 attributes every Write/Edit to the active task, scratchpad and memory files included, and core.last_change (core.py:3424) counts them, so T-3297's five audits read 'predate the last change' after I wrote a diagram in the scratchpad and a memory note; no repo file had changed. last_change should count only files under p.root (the diff reviewers saw); test: an out-of-repo touched event leaves audits fresh
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] core.last_change ignores touched files outside p.root (scratchpad, memory), so an audit recorded before such an edit stays fresh, while a repo file edited after the audit still stales it; the out-of-repo touched events are still logged — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test: an out-of-repo touched event after an audit leaves it fresh; a repo one stales it (red)
2. [x] filter last_change by p.root
## Resume here
## Docs impact
none: the diff changed only core.py and its test.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core.Ledger.test_last_change_ignores_files_outside_the_repo` → ✗ exit 1 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: Ledger 1s) / FAILED (1 classes: test_core.Ledger) (ran] (tree 0f69b9fabbbc] (world 2f1906870a] (2026-11-06T05:52:51Z)
- (step 2) `python3 plugin/tests/run.py test_core test_ledger_chain` → exit 0 · Ran 182 tests in 315.6s (56 jobs, 16 at a time; slowest: Migrate 13s, Chain 10s, ConfidenceRoutes.test_an_assumption_under_the_bar_is_refused_until_a_verified_check_a_cold_reader_agrees_with 4s) / OK (ran] (tree f15f9c92538c] (world 2f1906870a] (2026-11-06T06:12:34Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_core test_doctor test_left_out test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 363 tests in 283.6s (112 jobs, 16 at a time; slowest: RenameScan 7s, ViewsRepair 5s, Migrate 3s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 79b43a1ab36e] (world 2f1906870a] (2026-11-06T06:28:19Z)
- (audit self) `read git diff 37fc1977f^1 37fc1977f (core.py _counts_as_change + last_change filter, test_core +25); relative/missing/non-str paths count, absolute must be under p.root as logged or realpath'd` → clean: relative paths still count (no under-staling), only absolute outside-root touches ignored; symlink case covered by realpath; cache key unchanged [tree 2e10ced241f2] (2026-11-08T15:35:19Z)
- (audit self) `Read merge 37fc1977: core.py _counts_as_change + last_change filter, two new test_core tests. Checked: relative/missing path counts, absolute path must sit under p.root (trailing slash blocks sibling-prefix), realpath handles symlinked repo, non-str file fails open, touch still logged` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:03Z)
- `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 162 tests in 251.6s (33 jobs, 16 at a time; slowest: Migrate 3s, ConfidenceRoutes 3s, RoundFirst 3s; cpu 22.0 s) / FAILED (1 classes: test_core.Ledger) (start tree + this task's tests) [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:42:30Z)
- `python3 plugin/tests/run.py test_core` → exit 0 · Ran 28 tests in 99.2s (12 jobs, 16 at a time; slowest: WritesAndLocks 2s, PreToolUse 1s, AffectedHubs 1s; cpu 8.4 s); 148 more green in the cache / OK [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:42:30Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 49 tests in 46.1s (11 jobs, 16 at a time; slowest: ConfidenceRoutes 5s, Migrate 4s, BriefIndex 2s; cpu 15.9 s); 155 more green in the cache / OK [ran] [tree 0769777e2bdb] [world 3c28630d6b] (2026-11-09T09:49:33Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b0b96060)` → as recorded before the merge, after lane tip 3b0b96060 [tree 0769777e2bdb] (2026-11-09T09:49:33Z)
## Log
- 2026-11-06T04:23:07Z created
- 2026-11-06T05:51:42Z planned from capture
- 2026-11-06T05:52:13Z focused
- 2026-11-06T05:52:14Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-08T09:05:56Z merged worktree-agent-a55d20cd9c2a47474 in merge train
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 37fc1977f
- 2026-11-08T17:59:01Z close-prep: self audit recorded
- 2026-11-08T20:20:02Z land: close refused: T-3317 not finished, nothing ran:; no red→green proof: sampo task prove T-3317 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3317 --run "<test cmd>", both times), or say why there is none (sampo task set T-3317 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 3512be2a91f8 3b0b96060
- 2026-11-09T02:56:41Z land: close refused: T-3317 not finished, nothing ran:; no red→green proof: sampo task prove T-3317 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3317 --run "<test cmd>", both times), or say why there is none (sampo task set T-3317 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 3512be2a91f8 3b0b96060
- 2026-11-09T09:11:39Z land: close refused: T-3317 not finished, nothing ran:; no red→green proof: sampo task prove T-3317 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3317 --run "<test cmd>", both times), or say why there is none (sampo task set T-3317 --section "Regression test" --text "none: <why>"); its lane is kept @ 3512be2a91f8 3b0b96060
- 2026-11-09T09:49:54Z done
- 2026-11-09T09:50:02Z committed e03d9fe06 (1 file)
- 2026-11-09T09:50:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a55d20cd9c2a47474 (branch foreman/T-3317 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2784 [FIX M, done, 3 steps] fm task finish answers only for the task's own changes when other lanes merge while it is focused: files a merge commit of another task's l…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/core.py, plugin/tests/test_core.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Edits to files outside the repo (scratchpad, memory) no longer make a task's recorded audits stale; editing a repo file after the audit still does. (T-3317)
TITLE: Edits outside the repo don't stale a task's audits (T-3317)
DOCS: none: the diff changed only core.py and its test.
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
