---
id: T-5913
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T17:56:05Z
updated: 2026-11-22T20:31:07Z
asked: derived
builder_model: sonnet
base: 958df7b4f3c6c9941f831bd9e111a658b84cf9cf
base_tree: 1c4c1833b9565b0f522a4fe2c7fc4e6a2b595406
predict_minutes: 59
predict_attempts: 1
plan0_at: 2026-11-22T18:06:59Z
plan0_scope: []
pilot_for: 2026-11-22T18:28:53Z
review_tree: a9841bdde6b3
changes_asked: a919f8a8c26182601
changes_asked_at: 2026-11-22T18:21:21Z
changes_asked_tree: 448cf61babdb
builder_returned: 2026-11-22T18:28:53Z
lane_stop: merged 2026-11-22T18:37:20Z
ptier: normal
ptier_why: claimed M; 5 files; 107 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py
verified: strong
---
# A reviewer's reply records its audits itself in the usual cases: bind by the review brief path or the agent's first bound task, not by every task id the report mentions, and accept a delta round on the moved lane
## Raw request
> A reviewer's reply records its audits itself in the usual cases: bind by the review brief path or the agent's first bound task, not by every task id the report mentions, and accept a delta round on the moved lane
## Interpretation
1) Make the existing auto-audit (T-5516) bind in the real cases (chosen). 2) A new audit card the lead calls (ruled out: still a lead turn per review).
## Assumptions (confidence)
## Acceptance criteria
- [x] a reviewer whose prompt reads audits/T-X.review.md binds to T-X even when its report names other task ids (today 6 of 8 replies went unbound: 'prompt names T-5884; report names T-5899') — verify with `python3 plugin/tests/run.py test_hooks -k ReviewerBind`
- [x] a resumed reviewer (SendMessage delta round) binds to the task its first reply bound to, and a lane that moved since the brief is accepted when the delta prompt names the new head commit; its verdict's audits are recorded — verify with `python3 plugin/tests/run.py test_hooks -k ReviewerBind`
- [x] an approve verdict after a changes-needed round records the lenses as pass with the round count, so the lead types no audit lines — verify with `python3 plugin/tests/run.py test_hooks -k ReviewerBind`
## Non-goals
## Approach (options → choice → why)
1) Brief-path and agent-id binding plus the delta-round rule. fails if: a reviewer reviews two tasks in one reply (keep refusing then). 2) Use what exists: require the lead to put 'Task: T-X' first in every prompt. fails if: the lead forgets, as today. 3) Do less: drop the report-ids check. fails if: a wrong bind records audits on the wrong task. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read hooks._reviewer_task and the unbound reasons; bind by the brief path first, then the agent's bound task, then the old rules
2. [x] Accept the moved-lane case for a delta round naming the head; record pass audits per lens from an approve verdict; tests from today's ledger reasons
## Resume here
<!-- auto -->
- 2026-11-22T18:15:52Z steps 2/2 done
- git: worktree-agent-a04120ebda974f5f5; 2 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/tests/test_hooks_subagent.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
none: the auto-audit has no doc text beyond the code docstrings, which were updated
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 12.0s (1 jobs, 16 at a time; slowest: ReviewerBind 6s; cpu 9.1 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:10:09Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 12.0s (1 jobs, 16 at a time; slowest: ReviewerBind 6s; cpu 9.1 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:10:09Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 12.0s (1 jobs, 16 at a time; slowest: ReviewerBind 6s; cpu 9.1 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:10:09Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 12.0s (1 jobs, 16 at a time; slowest: ReviewerBind 6s; cpu 9.1 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:10:09Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 10 tests in 15.8s (1 jobs, 16 at a time; slowest: ReviewerBind 6s; cpu 9.1 s) / FAILED (1 classes: test_hooks.ReviewerBind) (start tree + this task's tests) [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:11:08Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 6.6s (1 jobs, 16 at a time; slowest: ReviewerBind 5s; cpu 5.4 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:11:08Z)
- (step 1) `python3 plugin/tests/run.py test_hooks_subagent` → exit 0 · Ran 0 tests in 10.2s (0 jobs, 16 at a time; slowest: ; cpu 9.4 s); 38 more green in the cache / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:11:20Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 10 tests in 6.0s (1 jobs, 16 at a time; slowest: ReviewerBind 5s; cpu 5.1 s) / OK [ran] [tree a9841bdde6b3] [world c30dcdb9a4] (2026-11-22T18:11:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · (no output) [ran] [tree 4ebaa43c9536] [world c30dcdb9a4] (2026-11-22T18:14:20Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · (no output) [ran] [tree 4ebaa43c9536] [world c30dcdb9a4] (2026-11-22T18:14:20Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · (no output) [ran] [tree 4ebaa43c9536] [world c30dcdb9a4] (2026-11-22T18:14:20Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 20 tests in 25.3s (1 jobs, 16 at a time; slowest: ReviewerBind 10s; cpu 13.4 s) / FAILED (1 classes: test_hooks.ReviewerBind) (start tree + this task's tests) [ran] [tree 448cf61babdb] [world c30dcdb9a4] (2026-11-22T18:18:35Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 20 tests in 11.2s (1 jobs, 16 at a time; slowest: ReviewerBind 10s; cpu 9.5 s) / OK [ran] [tree 448cf61babdb] [world c30dcdb9a4] (2026-11-22T18:18:35Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 23 tests in 26.3s (1 jobs, 16 at a time; slowest: ReviewerBind 13s; cpu 11.2 s) / FAILED (1 classes: test_hooks.ReviewerBind) [ran] [tree e8f0ebc6d6ef] [world c30dcdb9a4] (2026-11-22T18:25:23Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 23 tests in 26.3s (1 jobs, 16 at a time; slowest: ReviewerBind 13s; cpu 11.2 s) / FAILED (1 classes: test_hooks.ReviewerBind) [ran] [tree e8f0ebc6d6ef] [world c30dcdb9a4] (2026-11-22T18:25:23Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 23 tests in 26.3s (1 jobs, 16 at a time; slowest: ReviewerBind 13s; cpu 11.2 s) / FAILED (1 classes: test_hooks.ReviewerBind) [ran] [tree e8f0ebc6d6ef] [world c30dcdb9a4] (2026-11-22T18:25:23Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → ✗ exit 1 · Ran 23 tests in 17.1s (1 jobs, 16 at a time; slowest: ReviewerBind 12s; cpu 14.6 s) / FAILED (1 classes: test_hooks.ReviewerBind) (start tree + this task's tests) [ran] [tree 99c0f339de51] [world c30dcdb9a4] (2026-11-22T18:28:46Z)
- `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 23 tests in 13.1s (1 jobs, 16 at a time; slowest: ReviewerBind 12s; cpu 11.0 s) / OK [ran] [tree 99c0f339de51] [world c30dcdb9a4] (2026-11-22T18:28:46Z)
- (audit adversary) `fm-reviewer, 3 rounds: full review then deltas 413335efc..941b0ff44 and 0505af586` → approve: the bare-approve credit, prose-path binding, dirty-tree rebind (mirror filter shared with worktree_tree via core.mirror_excludes, --no-renames) and rebind race are all closed [tree 99c0f339de51] (2026-11-22T18:29:26Z)
- (audit intent) `fm-reviewer, rounds 1-3 against the 3 criteria` → met: binds by its review brief path or first bound task; delta round on a clean moved lane; approve credits only the lenses it writes [tree 99c0f339de51] (2026-11-22T18:29:26Z)
- (audit operator) `fm-reviewer round 3` → LOW, optional: _names_head runs a tree build and a diff on every resumed approve even when the lane hasn't moved; bounded to one each, async, outside the lock [tree 99c0f339de51] (2026-11-22T18:29:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 23 tests in 2.7s (23 jobs, 16 at a time; slowest: ReviewerBind.test_a_rebound_tree_carries_no_earlier_lens_unless_the_reply_restates_it 1s, ReviewerBind.test_a_short_approve_after_changes_records_no_lens_it_did_not_write 1s, ReviewerBind.test_a_prompt_naming_two_review_briefs_binds_nothing 1s; cpu 13.9 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:49Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 23 tests in 2.7s (23 jobs, 16 at a time; slowest: ReviewerBind.test_a_rebound_tree_carries_no_earlier_lens_unless_the_reply_restates_it 1s, ReviewerBind.test_a_short_approve_after_changes_records_no_lens_it_did_not_write 1s, ReviewerBind.test_a_prompt_naming_two_review_briefs_binds_nothing 1s; cpu 13.9 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:49Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks -k ReviewerBind` → exit 0 · Ran 23 tests in 2.7s (23 jobs, 16 at a time; slowest: ReviewerBind.test_a_rebound_tree_carries_no_earlier_lens_unless_the_reply_restates_it 1s, ReviewerBind.test_a_short_approve_after_changes_records_no_lens_it_did_not_write 1s, ReviewerBind.test_a_prompt_naming_two_review_briefs_binds_nothing 1s; cpu 13.9 s) / OK [ran] [tree 68409d29cc54] [world c30dcdb9a4] (2026-11-22T19:59:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0505af586)` → as recorded before the merge, after lane tip 0505af586 [tree 68409d29cc54] (2026-11-22T19:59:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0505af586)` → as recorded before the merge, after lane tip 0505af586 [tree 68409d29cc54] (2026-11-22T19:59:49Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0505af586)` → as recorded before the merge, after lane tip 0505af586 [tree 68409d29cc54] (2026-11-22T19:59:49Z)
## Log
- 2026-11-22T17:56:05Z created
- 2026-11-22T18:06:40Z set priority=urgent
- 2026-11-22T18:06:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5913.builder.md
- 2026-11-22T18:06:59Z focused
- 2026-11-22T18:06:59Z predicted from its closes: 59 min, 1 attempt(s)
- 2026-11-22T18:12:18Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T18:18:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T18:28:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T18:30:56Z merged worktree-agent-a04120ebda974f5f5 in merge train
- 2026-11-22T18:37:20Z merged worktree-agent-a04120ebda974f5f5 in merge train
- 2026-11-22T19:59:54Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:59:58Z done
- 2026-11-22T19:59:58Z land: close commit pending
- 2026-11-22T20:31:06Z committed 58b7404c4 (1 file)
- 2026-11-22T20:31:07Z land: close committed
- 2026-11-22T20:31:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a04120ebda974f5f5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5706 [FEATURE M, active, 5 steps] Lane pilot: headless review of a returned lane, record clean lenses, accept
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- T-5516 [FEATURE M, done, 4 steps] FEATURE: automate the chores that cost agent turns, measured from one session's turns… — lesson: A chore that repeats per item should b…
- decision 2026-10-30: [revisited: every capability genesis builds must be called] [cites: the user's steer 2026-10-30 (third): fm find unused by sessions] [check: python3…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: A reviewer's reply now records its audits itself in the usual cases: the review brief its prompt reads (or the task its agent was first bound to) decides the task, not every task id the report names, a delta round naming the lane's new head is accepted on the moved lane, and an approve after a changes-needed round records the lenses as pass with the round count (T-5913).
TITLE: Reviewer replies bind by brief path or agent, accept delta rounds (T-5913)
LESSON: An automatic bind needs one authoritative source (the brief the reviewer was handed), checked first; requiring every weaker source to agree turns each incidental mention into a refusal and the automation silently unused.
NUMBERS: reviewer replies left unbound: 6 of 8 → 0 of the ledger's shapes (ReviewerBind tests built from today's reviewer_unbound reasons)
DOCS: none: the auto-audit has no doc text beyond the code docstrings, which were updated
WHY-NOT-CAUGHT: none: T-5516's tests pinned the strict all-sources-agree rule as intended; the real replies (prompt names one task, report mentions others, delta rounds) were only seen in the ledger afterwards
LENSES: cost: one ledger scan by indexed kind plus a bounded 512KB transcript tail per reviewer stop x ~100 agents, async hook; error: fails closed, an unreadable transcript or git binds nothing or refuses the moved lane and is bookkeeping-wrapped; races: lock held around the brief edit as before, the reviewer_bound row is logged before the verdict is recorded so a concurrent stop of one agent id cannot bind it elsewhere; test: test_hooks.ReviewerBind.test_the_review_brief_in_the_prompt_binds_though_the_report_names_other_tasks; input: transcript text and report text are data, hex words only compared by prefix to the lane head, lens names allowlisted against AUDIT_LENSES, task ids only from the audits/T-N.review.md pattern
## Measurements
reviewer replies left unbound: 6 of 8 → 0 of the ledger's shapes (ReviewerBind tests built from today's reviewer_unbound reasons)
## Why not caught
none: T-5516's tests pinned the strict all-sources-agree rule as intended; the real replies (prompt names one task, report mentions others, delta rounds) were only seen in the ledger afterwards
## Lessons
- An automatic bind needs one authoritative source (the brief the reviewer was handed), checked first; requiring every weaker source to agree turns each incidental mention into a refusal and the automation silently unused.
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_hooks.py
- plugin/tests/test_hooks_subagent.py
- plugin/lib/sampo/core.py
