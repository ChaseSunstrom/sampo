---
id: T-7570
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/auditrun.py, plugin/lib/fmauditrun.py, plugin/tests/test_audit_run.py, plugin/lib/sampo/core.py]
depends_on: []
source: user
created: 2026-11-28T03:32:40Z
updated: 2026-12-03T16:46:35Z
asked: derived
base: 5512f1aacd9893bfc6c568cca3fd18e8f61ff8a2
base_tree: b25f1d0add472a1cdd2e6bcabd7ed06454846704
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-28T03:32:45Z
plan0_scope: []
review_tree: 9051f9fb7338
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
plan_verify: [python3 -I plugin/tests/test_audit_run.py, python3 -I plugin/tests/test_audit.py]
lane: ~/.claude/foreman.lanes/T-7570
lane_branch: foreman/T-7570
lane_started: 2026-11-29T10:52:06Z
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-7570
recoveries: [run_unfinished@2026-11-30T04:19:33Z, run_unfinished@2026-11-30T16:39:51Z]
resume_model: sonnet
predict_noted: 2026-11-30T17:39:28Z
paused_tree: c1d9df6662c5f28247b98e264087b73744e80fbe
parked_tip: 5512f1aacd9893bfc6c568cca3fd18e8f61ff8a2
parked_for: T-9764
pilot_for: tip:3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
pilot_tip: 3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
pilot_inputs: 41e8a43f3e7ce94fbf18f146f3aabfa64be1a031c3aa953007d5e91f41128cde
pilot_code: 689ba8f5e534
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T16:24:12Z
changes_asked_tree: bbdab18d0686
pilot_relayed: 2026-12-03T16:46:33Z
pilot_done_for: tip:3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
pilot_done_tip: 3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
pilot_done_at: 2026-12-03T16:46:35Z
pilot_exc_tip: 3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T16:46:35Z
dead_ask_said: 3b26b4704cd55c1eefc7c95bc017cb6dda1df5f2
---
# FIX: backstop drops a real HIGH finding that sits beside a 'no issues/problems' phrase (review of 524d6175c)
## Raw request
> FIX: backstop drops a real HIGH finding that sits beside a 'no issues/problems' phrase (review of 524d6175c)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A real HIGH beside a no-problems phrase still counts; 'No finding here is HIGH' stays ok — verify with `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` (this repo has no pytest or .venv; its runner is plugin/tests/run.py)`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Clause-scoped no-finding skip in finding_severity_anywhere
## Resume here
## Docs impact
## Verification evidence
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fc1fb28bc681] (2026-11-28T03:36:34Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → exit 0 · Ran 2 tests in 2.3s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s, AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s; cpu 2.1 s) / OK [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-29T10:56:04Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s, AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s; cpu 2.1 s) / OK [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-29T10:56:07Z)
- `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → ✗ exit 1 · Ran 2 tests in 8.9s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s, AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s; cpu 7.3 s) / FAILED (1 classes: test_audit_run.AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts) (start tree + this task's tests) [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-29T10:56:26Z)
- `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → exit 0 · Ran 2 tests in 2.7s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s, AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s; cpu 2.1 s) / OK [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-29T10:56:26Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → exit 0 · Ran 2 tests in 2.9s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s, AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s; cpu 2.1 s) / OK [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-29T10:57:05Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run test_audit` → exit 0 · Ran 29 tests in 112.2s (23 jobs, 16 at a time; slowest: AuditSurvives 2s, ImportCards.test_audit_prep_of_an_l_task_that_used_a_card_runs 2s, ReviewBeforeTrain 2s; cpu 43.6 s; waited 80 s of 112 s wall for a slot (71%), 598 s summed over jobs; left free slots to others: a priority run 11 s of 112 s wall); 243 more green in the cache / OK [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-30T17:36:11Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_audit_run.py -q` → exit 0 · ....................................................................    [100%] / 102 passed, 111 subtests passed in 71.71s (0:01:11) [ran] [tree c1d9df6662c5] [world c30dcdb9a4] (2026-11-30T17:39:06Z)
- (step 1) `python3 -I plugin/tests/run.py test_audit_run -k no_finding_or_real_finding` → exit 0 · Ran 2 tests in 6.2s (2 jobs, 16 at a time; slowest: AuditRun.test_no_finding_or_real_finding_a_located_high_beside_a_no_problems_phrase_counts 1s, AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity 1s; cpu 2.4 s) / OK [ran] [tree 9051f9fb7338] [world c30dcdb9a4] (2026-12-03T14:15:58Z)
- (step 1) `python3 -m pytest plugin/tests/test_audit_run.py -q -k no_finding_or_real_finding` → exit 0 · ..                                                                  [100%] / 2 passed, 104 deselected, 5 subtests passed in 1.79s [ran] [tree 9051f9fb7338] [world c30dcdb9a4] (2026-12-03T14:16:23Z)
## Log
- 2026-11-28T03:32:40Z created
- 2026-11-28T03:32:45Z focused
- 2026-11-28T03:32:45Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-28T03:32:54Z focused
- 2026-11-29T00:18:24Z lane removed: ~/.claude/foreman.lanes/T-6836
- 2026-11-29T10:51:59Z planning pass: scope plugin/lib/sampo/auditrun.py, plugin/lib/fmauditrun.py, plugin/tests/test_audit_run.py
- 2026-11-29T10:52:01Z lane: ~/.claude/foreman.lanes/T-7570 on foreman/T-7570
- 2026-11-29T10:52:02Z focused
- 2026-11-29T10:53:44Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/lib/fmauditrun.py', 'plugin/tests/test_audit_run.py', 'plugin/lib/sampo/core.py']
- 2026-11-29T10:53:44Z scope widened to core.py: finding_severity_anywhere (the step's function) lives there; its only other caller is auditrun.py
- 2026-11-29T10:57:26Z blocked: Fix done and proved: red before, green after; test_audit_run + test_audit 272 OK; self audit read. Close refused by an open capability miss: pytest is not installed here (no pip, no .venv), and the brief's verify command was .venv/bin/python -m pytest. The miss only clears on a passing pytest run of the T-6836 command it logged. Needs: install pytest or drop that miss, then sampo task finish T-7570 (changelog: 'Audit backstop: a located HIGH beside a no-issues phrase is no longer dropped'). Diff is uncommitted in this lane: plugin/lib/sampo/core.py, plugin/tests/test_audit_run.py.
- 2026-11-30T04:00:35Z reopened: plugin/lib/sampo/core.py changed since it was blocked
- 2026-11-30T16:42:03Z focused
- 2026-11-30T17:39:43Z blocked: Fix done and proved: red before, green after. Full test_audit_run + test_audit: 272 OK (exit 0). pytest on this lane's plugin/tests/test_audit_run.py: 102 passed (~/.local/bin/pytest). Evidence recorded for step 1 and criterion 1. Close refused only by the open pytest capability miss, logged against the removed T-6836 lane (its logged command's test path no longer exists, so it cannot pass). Needs a user decision on that stale miss (drop it or grant it), then: sampo task finish T-7570 --changelog 'Audit backstop: a located HIGH beside a no-issues phrase is no longer dropped' --audit 'self: intent and adversary read of the diff; test_audit_run + test_audit 272 OK; pytest 102 OK'. Uncommitted in this lane: plugin/lib/sampo/core.py, plugin/tests/test_audit_run.py.
- 2026-12-03T14:15:49Z scope: plugin/tests/test_context_tax.py arrives only through the trunk merge into the lane (T-8892), not edited by this task
- 2026-12-03T16:46:35Z lane pilot: changes needed: intent, adversary after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- playbook code-reviewer (fm playbooks show review/code-reviewer)
- decision 2026-11-28: T-6836: the No-finding-HIGH parse backstop (core.finding_severity_anywhere) stays captured as T-7554, not fixed here
- research T-1473-review: Verdict: changes needed.** I found one regression: a command the old code refused and the new code lets through. I read the code and did not run …
- T-6342 [PERFORMANCE M, active, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extra…
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/auditrun.py, plugin/lib/sampo/core.py, plugin/tests/test_audit_run.py; re-ground the plan against them before editing
