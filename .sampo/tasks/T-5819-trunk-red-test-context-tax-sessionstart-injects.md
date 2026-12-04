---
id: T-5819
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T11:16:12Z
updated: 2026-11-22T19:10:27Z
asked: derived
builder_model: sonnet
base: b522e91d67e8397b16b0fc42ca5d9733626781d5
base_tree: 7c86cbe986dfcce436fc9aaa4803a4527edc3448
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T11:16:53Z
plan0_scope: []
builder_returned: 2026-11-22T11:24:25Z
pilot_for: 2026-11-22T11:24:25Z
reviewed_tip: 2e40b40a46bb63387f9a8d1d7af416818da99b9f
accepted_at: 1795346678.9
lane_stop: merged 2026-11-22T19:08:26Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Trunk red: test_context_tax: SessionStart injects 1048 bytes against its 1000-byte cap…
## Raw request
> Trunk red: test_context_tax: SessionStart injects 1048 bytes against its 1000-byte cap (every session pays it). Find which recent SessionStart addition grew it and cut it back under the cap without dropping a needed line
## Interpretation
Reading 1: a recent change grew the SessionStart context the test measures past 1000 bytes; find the growth (git log -S on the hook's SessionStart text, or a bisect over test_context_tax) and shorten or move that text so the cap holds. Reading 2: raise the cap. Chosen: Reading 1, because the cap is the cost guard on every session start; raising it is what the test exists to stop.
## Assumptions (confidence)
## Acceptance criteria
- [x] SessionStart's injected context is back under its cap — verify with `python3 plugin/tests/run.py test_context_tax`
## Non-goals
## Approach (options → choice → why)
1) bisect test_context_tax to the commit that crossed the cap and tighten that addition's wording or move it behind a condition. Outcome: under the cap, nothing lost. Fails if several small additions together crossed it (then trim the least useful line by measure). 2) raise the cap to 1100. Outcome: green. Fails: every session pays more and the guard drifts. 3) drop a whole section. Outcome: big saving. Fails if a needed line goes. Choice 1 (85%): smallest saving that keeps every needed line.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Find the commit or commits that crossed the 1000-byte cap
2. [x] Shorten or condition that text so SessionStart is under 1000 bytes with every needed fact kept
3. [x] Run test_context_tax and the hook tests that assert on that text
## Resume here
## Docs impact
none: the change is in macros.py and its comments; no doc names the start line's head or about cut
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_context_tax` → ✗ exit 1 · Ran 1 tests in 13.7s (1 jobs, 16 at a time; slowest: ContextTax 3s; cpu 7.1 s) / FAILED (1 classes: test_context_tax.ContextTax) [ran] [tree 3660f7f0d5fd] [world c30dcdb9a4] (2026-11-22T11:17:17Z)
- (step 1) `python3 plugin/tests/run.py test_context_tax` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 16 at a time; slowest: ContextTax 3s; cpu 3.7 s) / FAILED (1 classes: test_context_tax.ContextTax) [ran] [tree 7a1938b34345] [world c30dcdb9a4] (2026-11-22T11:19:45Z)
- (step 2) `python3 plugin/tests/run.py test_context_tax` → exit 0 · Ran 1 tests in 68.3s (1 jobs, 16 at a time; slowest: ContextTax 3s; cpu 47.7 s) / OK [ran] [tree f70680c1ad4c] [world c30dcdb9a4] (2026-11-22T11:21:05Z)
- (step 3) `python3 plugin/tests/run.py test_macros test_profile` → exit 0 · Ran 54 tests in 49.8s (30 jobs, 16 at a time; slowest: Stories 2s, Accept 2s, Capture 2s; cpu 39.9 s; waited 14 s of 50 s wall for a slot (29%), 82 s summed over jobs) / OK [ran] [tree f70680c1ad4c] [world c30dcdb9a4] (2026-11-22T11:22:01Z)
- `python3 plugin/tests/run.py test_context_tax` → ✗ exit 1 · Ran 1 tests in 35.5s (1 jobs, 16 at a time; slowest: ContextTax 2s; cpu 26.7 s) / FAILED (1 classes: test_context_tax.ContextTax) (start tree + this task's tests) [ran] [tree f70680c1ad4c] [world c30dcdb9a4] (2026-11-22T11:23:15Z)
- `python3 plugin/tests/run.py test_context_tax` → exit 0 · Ran 0 tests in 31.2s (0 jobs, 16 at a time; slowest: ; cpu 21.3 s); 1 more green in the cache / OK [ran] [tree f70680c1ad4c] [world c30dcdb9a4] (2026-11-22T11:23:15Z)
- (audit intent) `read the macros.py diff; prove red on start tree, green now` → pass: SessionStart back under its 1000-byte cap [tree f70680c1ad4c] (2026-11-22T11:24:37Z)
- (audit adversary) `checked what the shorter line drops` → pass: routine name, about, sampo do NAME and +N more all kept [tree f70680c1ad4c] (2026-11-22T11:24:37Z)
- (audit edge) `checked the tool menu's cut` → pass: unchanged at 60 chars; only the start line uses START_ABOUT 40 [tree f70680c1ad4c] (2026-11-22T11:24:37Z)
- (audit operator) `ran test_macros, test_profile, test_left_out, test_docs` → pass: 134 green [tree f70680c1ad4c] (2026-11-22T11:24:38Z)
- (audit maintainer) `read START_ABOUT` → pass: one named constant beside the existing cut [tree f70680c1ad4c] (2026-11-22T11:24:38Z)
- (ac 1) `python3 plugin/tests/run.py test_context_tax` → exit 0 · Ran 1 tests in 30.7s (1 jobs, 16 at a time; slowest: ContextTax 2s; cpu 23.6 s) / OK [ran] [tree 7c2ec041c8cc] [world c30dcdb9a4] (2026-11-22T19:10:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2e40b40a4)` → as recorded before the merge, after lane tip 2e40b40a4 [tree 7c2ec041c8cc] (2026-11-22T19:10:09Z)
## Log
- 2026-11-22T11:16:12Z created
- 2026-11-22T11:16:27Z set priority=urgent
- 2026-11-22T11:16:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5819.builder.md
- 2026-11-22T11:16:53Z focused
- 2026-11-22T11:16:53Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T11:24:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T19:08:26Z merged worktree-agent-a8afc6e9063cc306d in merge train
- 2026-11-22T19:10:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:10:15Z done
- 2026-11-22T19:10:15Z land: close commit pending
- 2026-11-22T19:10:26Z committed 8dc57de82 (1 file)
- 2026-11-22T19:10:27Z land: close committed
- 2026-11-22T19:10:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8afc6e9063cc306d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5611 [FEATURE M, planned, 2 steps] SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: SessionStart's one-call routines line is shorter (a shorter head and a 40-character about), so every session start stays under the 1000-byte context cap (T-5819).
TITLE: Trunk red: SessionStart's routines line fits its context cap (T-5819)
LESSON: A line every session pays for needs its byte budget checked when it is added, not only when the cap is first set.
NUMBERS: SessionStart injected bytes in test_context_tax: 1048 → under 1000 (the test's replay; a pass prints no exact count)
DOCS: none: the change is in macros.py and its comments; no doc names the start line's head or about cut
WHY-NOT-CAUGHT: none: the T-3923 lane changed macros.py and hooks.py, and no test it ran named the SessionStart byte cap; only the full gate runs test_context_tax
## Measurements
SessionStart injected bytes in test_context_tax: 1048 → under 1000 (the test's replay; a pass prints no exact count)
## Why not caught
none: the T-3923 lane changed macros.py and hooks.py, and no test it ran named the SessionStart byte cap; only the full gate runs test_context_tax
## Lessons
- A line every session pays for needs its byte budget checked when it is added, not only when the cap is first set.
## Plan gaps
- failed first: step 1 Find the commit or commits that crossed the 1000-byte cap
## Files touched
- plugin/tests/test_zprobe_ctx.py
- .fm-scratch/notes.txt
- plugin/lib/sampo/macros.py
