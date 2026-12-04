---
id: T-7145
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/agents/fm-reviewer.md, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/tests/test_audit_run.py]
depends_on: []
source: discovered
created: 2026-11-27T04:55:33Z
updated: 2026-12-03T05:49:44Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_lanepilot.py -q, python3 -I -m pytest plugin/tests/test_lanepilot_fix.py -q]
lane_branch: foreman/T-7145
base: c878a8926e3fdb7e4ae7511495564c1545b41161
base_tree: 1dc9486cbf3fff21d71847ddc4d75b2619142ac6
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-28T09:40:32Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/agents/fm-reviewer.md, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py]
base_note: Calibration: this plan states Choice 72% where PERFORMANCE M closes (179) held on the first finish 95% of the time: 23 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-7145
review_tree: 8b5ae485e82e
changes_asked: a32423a33f4c1073b
changes_asked_at: 2026-11-30T17:26:33Z
changes_asked_tree: f625a507d23a
resume_why: its builder stopped with nothing running in its lane for 47.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: c878a8926e3fdb7e4ae7511495564c1545b41161
parked_for: T-10118
builder: 2026-12-03T05:49:44Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Pilot's Haiku review of an M lane takes 255-469 s and 100k-150k output tokens per round (5 lenses): run the lenses concurrently and cap each lens's output, so an M accept review takes under 120 s
## Raw request
> Pilot's Haiku review of an M lane takes 255-469 s and 100k-150k output tokens per round (5 lenses): run the lenses concurrently and cap each lens's output, so an M accept review takes under 120 s
## Interpretation
Reading 1: the 5 lens reviewers of one M lane run concurrently inside the pilot review, each with an output cap and a wall-clock limit, so the review wall is about the slowest lens and under 120 s. Reading 2: only the output cap is added and the lenses stay serial; ruled out because five serial lenses at the current 255-469 s total cannot reach under 120 s with a cap alone. Reading 1 holds, since the brief's 120 s target only fits a concurrent run.
## Assumptions (confidence)
## Acceptance criteria
- [ ] An M lane's 5-lens pilot review runs its lens reviewers concurrently (wall about the slowest lens, not the sum) — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] Each lens reviewer has an output cap and a wall-clock limit; a lens past it is reported as unanswered, never retried at once at higher effort — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the lens reviewers through the existing auditrun path with a thread or async pool bounded by the load gate, and add a per-lens output cap and timeout there; fails if: the load gate serializes the lenses, so the wall stays near the sum. 2. do less: cap each lens's output tokens and keep the lenses serial; likely outcome: wall stays near 255-469 s because the lenses still run one after another. 3. give each lens its own process with its own timeout and gather results when all finish; fails if: the process start cost and the load gate together push the wall above 120 s. Choice 1 (72%): option 1 reuses the code path that already exists and the load gate that protects the machine, and it gives the concurrency the target needs. Option 2 cannot meet the 120 s target on its own, and option 3 adds process overhead to a path that is already in place.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, docs/map/ops-1.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py; past FIXes T-6239, T-6496, T-6570, T-6641, T-6836.
## Execution prompt
## Steps
1. [x] NUMBERS first: from ledger review_cost and pilot_review events, wall and output tokens per lens for the last 20 M reviews; say whether auditrun runs lenses one after another
2. [x] Test-first: a fake reviewer that sleeps 1 s per lens; 5 lenses finish in under 2 s
3. [x] auditrun / lanepilot.review: run the lenses concurrently (bounded by the load gate), add a per-lens output cap and timeout
4. [x] NUMBERS after: one real M lane's review wall and cost before and after
## Resume here
<!-- auto -->
- 2026-11-30T17:24:51Z step 3/4: auditrun / lanepilot.review: run the lenses concurrently (bounded by the load gate), add a per-lens output cap and timeout
- git: foreman/T-7145; 5 uncommitted: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot.py
## Docs impact
## Verification evidence
- (step 1) `python3 -I ~/.cache/claude-ops/t7145/walls.py ~/.claude/foreman/state/projects/foreman-4a056f/ledger.jsonl` → exit 0 · model=sonnet lenses=2 n=3 wall_s median=35 p90=35 max=98 out_tok median=6906 max=22165 / model=sonnet lenses=1 n=3 wall_s median=90 p90=90 max=97 out_tok median=12558 max=28879 [ran] [tree 1dc9486cbf3f] [world c30dcdb9a4] (2026-11-28T09:42:11Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 11.0s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 93 more green in the cache / OK [ran] [tree f625a507d23a] [world c30dcdb9a4] (2026-11-30T17:23:20Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 93 tests in 389.2s (92 jobs, 16 at a time; slowest: ConcurrentLenses.test_five_lenses_finish_in_about_one_lens_not_in_batches_of_three_then_two 4s, Replay.test_a_recorded_reply_through_a_whole_run_gives_its_verdict 3s, BareVerdict 3s; cpu 106.5 s; waited 370 s of 389 s wall for a slot (95%), 5391 s summed over jobs; left free slots to others: a priority run 17 s of 389 s wall) / OK [ran] [tree 8b5ae485e82e] [world c30dcdb9a4] (2026-11-30T17:34:32Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 494 tests in 1405.0s (386 jobs, 16 at a time; slowest: LocalReviewParity 14s, LastLineReaders 8s, Busy 7s; cpu 481.4 s; waited 1372 s of 1405 s wall for a slot (98%), 20373 s summed over jobs; left free slots to others: a priority run 94 s of 1405 s wall) / OK [ran] [tree 8b5ae485e82e] [world c30dcdb9a4] (2026-11-30T17:51:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8b5ae485e82e] (2026-12-02T00:35:40Z)
- (step 4) `python3 ~/.cache/claude-ops/t7145/walls.py ~/.claude/foreman/state/projects/foreman-4a056f/ledger.jsonl | head -3` → exit 0 · model=haiku lenses=5 n=1262 wall_s median=313 p90=511 max=911 out_tok median=126920 max=327507 / model=haiku lenses=3 n=759 wall_s median=64 p90=135 max=466 out_tok median=25039 max=135193 [ran] [tree 8b5ae485e82e] [world c30dcdb9a4] (2026-12-02T00:38:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 494 tests in 2126.8s (265 jobs, 14 at a time; slowest: LocalReviewParity 17s, LensDepth 16s, Round6 15s; cpu 484.9 s; waited 2106 s of 2127 s wall for a slot (99%), 28253 s summed over jobs; left free slots to others: a priority run 50 s of 2127 s wall) / OK [ran] [tree 8b5ae485e82e] [world c30dcdb9a4] (2026-12-02T01:33:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 17.4s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 494 more green in the cache / OK [ran] [tree 8b5ae485e82e] [world c30dcdb9a4] (2026-12-02T01:34:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 124 · not run class: test_lanepilot.ClearTOCTOU.test_unlink_tree_swapped_folder_between_listing_and_enter_deletes_nothing_outside / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:48:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 124 · not run class: test_lanepilot.ClearTOCTOU.test_unlink_tree_swapped_folder_between_listing_and_enter_deletes_nothing_outside / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:48:54Z)
## Log
- 2026-11-27T04:55:33Z created
- 2026-11-27T14:02:41Z planning pass: wrote interpretation, approach from one model call
- 2026-11-27T14:02:50Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/agents/fm-reviewer.md, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
- 2026-11-28T09:40:30Z lane: ~/.claude/foreman.lanes/T-7145 on foreman/T-7145
- 2026-11-28T09:40:32Z focused
- 2026-11-28T09:40:32Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-28T09:43:33Z scope widened: plugin/lib/sampo/auditrun.py and plugin/lib/sampo/ideas.py (the batch loop and run_children's env are where the lenses run; PARALLEL=3 batches are serial), plugin/tests/test_audit_run.py (the concurrency and output-cap tests). Reason: the concurrency and output cap cannot be made in lanepilot alone.
- 2026-11-28T09:43:35Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/agents/fm-reviewer.md', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/ideas.py', 'plugin/tests/test_audit_run.py']
- 2026-11-28T09:45:15Z blocked: tests blocked in this lane: PreToolUse hooks refuse python3 plugin/tests/run.py (TMPDIR/state guard: needs the user to approve moving the state folder) and refuse sampo check (worker rule: use run.py). Steps 1-3 code is written and py_compiles (auditrun PARALLEL 3->5, LENS_OUTPUT_TOKENS 8000 via CLAUDE_CODE_MAX_OUTPUT_TOKENS, ideas.run_children extra_env, lanepilot LENS_WALL_S 240, timed-out lenses not re-run or escalated in the round). Unverified: red/green runs of ConcurrentLenses and the wall-limit test; the plan_reviews cases in test_lanepilot.py at ~488/523/541/560 still plan ('edge','haiku'): ['timed out'] and expect an escalation to Sonnet, which the new rule forbids, so they will fail until updated; the review() docstring still says 'lists'; step 4 before/after wall and cost not measured.
- 2026-11-30T04:00:32Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T16:41:50Z focused
- 2026-12-02T17:10:16Z blocked: its builder stopped with nothing running in its lane for 47.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:33:44Z lane removed: ~/.claude/foreman.lanes/T-7145 (branch foreman/T-7145 kept: not merged)
- 2026-12-03T05:35:08Z unblocked
- 2026-12-03T05:49:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7145.builder.md
## Follow-ups captured
- [ ] FEATURE: MEASURE: the 8000-token lens output cap (auditrun LENS_OUTPUT_TOKENS) truncates Haiku replies on real M reviews: count cut replies, retries and escalations per round; and check PARALLEL 5's prompt-cache effect (cache_creation vs cache_read… (f-171665fa folded) — whole text: audits/T-7145.finding-171665fa.md
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6357 [FIX M, blocked, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a l…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/auditrun.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py; re-ground the plan against them before editing
