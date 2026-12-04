---
id: T-3670
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T16:59:41Z
updated: 2026-11-14T03:36:47Z
base: a7ac301f5a210f9b7339f051510577746820d51a
base_tree: c8e1ff26b9ceede1087f9ed6441002251c66001b
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T17:00:00Z
plan0_scope: []
builder_returned: 2026-11-07T17:04:36Z
lane_stop: refused 2026-11-07T17:43:47Z
postmerge_red: test_firewall.OutlineFirst
postmerge_sha: 888c3d75d7786696ff9048f08195db5bfa62c418
verified: strong
---
# Big-file Read outline is short and honors allow_large: the refusal printed a 40-row outline as a red error in the terminal (user, 2026-11-07: 'why is it spilling into the terminal like this') and refused even an explicit allow_large read; 21 of 34 refusals in 4 days were followed by a whole read anyway
## Raw request
> Big-file Read outline is short and honors allow_large: the refusal printed a 40-row outline as a red error in the terminal (user, 2026-11-07: 'why is it spilling into the terminal like this') and refused even an explicit allow_large read; 21 of 34 refusals in 4 days were followed by a whole read anyway
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an outline refusal is at most 8 lines with top-level names packed per line, and a Read with allow_large true goes ahead — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: allow_large and the line cap
2. [x] compact outline, allow_large passes
## Resume here
## Docs impact
none: behaviour described in the hook's own message
## Verification evidence
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_outline_first.py` → exit 0 · Ran 2 tests in 0.196s / OK [ran] [tree 42f4074b185d] [world 2f1906870a] (2026-11-07T17:01:43Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_code_reason test_core test_doctor test_fast_equiv test_hooks test_left_out test_models test_outline_first test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [62.89s] [ran] [tree 42f4074b185d] [world 2f1906870a] (2026-11-07T17:04:32Z)
- `python3 plugin/tests/run.py test_outline_first test_firewall` → ✗ exit 1 · Ran 6 tests in 17.4s (2 jobs, 16 at a time; slowest: OutlineFirst 1s, OutlineFirst 0s); 1 more green in the cache / FAILED (2 classes: test_firewall.OutlineFirst, test_outline_first.OutlineFirst) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:56:53Z)
- `python3 plugin/tests/run.py test_outline_first test_firewall` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 7 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:56:53Z)
- (step 2) `python3 plugin/tests/run.py test_outline_first test_firewall` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.1 s); 7 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:57:01Z)
- (audit self) `Read lane commit 36d74e603 as landed (original merge 888c3d75d was auto-reverted by 7605abbf1 for test_firewall.OutlineFirst, then re-landed by 12229cf87 with T-3679's test_firewall fix): hooks._outline_first skips allow_large True, packs top-level names into at most OUTLINE_ROWS=6 lines of <=140 chars plus a header and an '... N more' line; test_outline_first covers the 8-line cap and allow_large; sampo-fast MIRRORS hash updated; current hooks.py carries the change` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:02Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 159 tests in 38.3s (143 jobs, 8 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 6s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together 5s; cpu 84.8 s; waited 22 s of 38 s wall for a slot (58%), 43 s summed over jobs); 185 more green in the cache / OK [ran] [tree f4af39f636bc] [world c30dcdb9a4] (2026-11-14T03:35:44Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree f4af39f636bc] [world c30dcdb9a4] (2026-11-14T03:35:44Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 36d74e603)` → as recorded before the merge, after lane tip 36d74e603 [tree f4af39f636bc] (2026-11-14T03:35:44Z)
## Log
- 2026-11-07T16:59:41Z created
- 2026-11-07T17:00:00Z focused
- 2026-11-07T17:00:00Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T17:01:42Z set approved=True
- 2026-11-07T17:22:04Z merged worktree-agent-a21de17d14f601ee6 in merge train
- 2026-11-07T17:43:47Z red after merge: test_firewall.OutlineFirst; 888c3d75d reverted (reached by: plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_outline_first.py)
- 2026-11-08T17:57:02Z close-prep: merge was auto-reverted then re-landed (12229cf87); recorded step 2 evidence, self audit, red-green proof
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T03:36:19Z done
- 2026-11-14T03:36:32Z committed dbf090089 (1 file)
- 2026-11-14T03:36:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a21de17d14f601ee6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0724 [PERFORMANCE M, done, 3 steps] Outline-first reads (T-0717: 925 Read results over 5k tokens = 8.6M tokens/30 days): a ful — lesson: Measure where tokens go before…
- T-2756 [FIX S, done, 1 steps] fm doctor's steer-check hint says 'fm decide … --check CMD --revisited WORDS', but a row… — lesson: Key a dedupe on the stable identifier (…
- T-1608 [FEATURE S, done, 1 steps] Dangerous-command dojo for people: a short interactive drill of commands the guard refuses
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (sixth): the frame may grow, never shrink] [check: pending T-2188] Standing rule from gen 2 on: the Genesis fram…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: The big-file Read outline is short (no def prefix, capped rows) and an explicit allow_large read is let through instead of refused (T-3670).
TITLE: Big-file Read outline is short and honors allow_large (T-3670)
LESSON: A refusal's text is shown as a red error in the user's terminal, so its length is a user-facing cost, and a refusal that most callers answer with the refused action anyway is not guarding anything.
NUMBERS: refusals followed by a whole read anyway: 21 of 34 in 4 days before; outline rows 40 → compact (test_outline_first); after-figure in live use not measured
DOCS: none: behaviour described in the hook's own message
WHY-NOT-CAUGHT: The first landing was auto-reverted because the train's affected-tests gate (15 modules) did not pick test_firewall, which pinned the old outline text; fixed forward by T-3679 and re-landed together.
## Measurements
refusals followed by a whole read anyway: 21 of 34 in 4 days before; outline rows 40 → compact (test_outline_first); after-figure in live use not measured
## Why not caught
The first landing was auto-reverted because the train's affected-tests gate (15 modules) did not pick test_firewall, which pinned the old outline text; fixed forward by T-3679 and re-landed together.
## Lessons
- A refusal's text is shown as a red error in the user's terminal, so its length is a user-facing cost, and a refusal that most callers answer with the refused action anyway is not guarding anything.
## Files touched
- plugin/tests/test_outline_first.py
- plugin/lib/sampo/hooks.py
- plugin/native/crates/sampo-fast/src/main.rs
