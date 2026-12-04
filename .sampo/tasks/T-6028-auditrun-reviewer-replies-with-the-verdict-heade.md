---
id: T-6028
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py]
depends_on: []
source: user
created: 2026-11-22T23:52:33Z
updated: 2026-11-23T00:22:21Z
asked: derived
builder_model: sonnet
base: 3b117b65bfcea407ce55c8543cb9bd403797771a
base_tree: 4fd247fbc68b4dc11441ab3a4b57e09d07351064
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-22T23:52:59Z
plan0_scope: [plugin/lib/sampo/auditrun.py, plugin/tests/test_audit_run.py]
builder_returned: 2026-11-22T23:56:49Z
pilot_for: 2026-11-22T23:56:49Z
review_tree: 62cbc50350f2
reviewed_tip: e55e64332e6ebab8e2f4e20f19d6967f4c23a9e9
ptier: small
ptier_why: claimed S
accepted_tip: e55e64332e6ebab8e2f4e20f19d6967f4c23a9e9
accepted_at: 1795391884.3
pilot_done_for: 2026-11-22T23:56:49Z
pilot_done_tip: e55e64332e6ebab8e2f4e20f19d6967f4c23a9e9
pilot_outcome: exception
lane_stop: merged 2026-11-23T00:10:23Z
verified: strong
---
# auditrun: reviewer replies with the verdict header twice get no verdict — T-6011's CLOSING ('must end with the section ## lens: …') contradicts _REVIEW_OUT (header first, findings under it, then ## Not checked), so replies carry two headers and parse's len(heads)!=1 drops them; 3 pilot/audit runs today lost lenses (T-6024 self, T-6023 self, T-6023 intent)
## Raw request
> auditrun: reviewer replies with the verdict header twice get no verdict — T-6011's CLOSING ('must end with the section ## lens: …') contradicts _REVIEW_OUT (header first, findings under it, then ## Not checked), so replies carry two headers and parse's len(heads)!=1 drops them; 3 pilot/audit runs today lost lenses (T-6024 self, T-6023 self, T-6023 intent)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a reply with several valid '## <lens>: ok|changes needed' headers (not the echoed format line) gets the most severe verdict (any changes needed wins, all ok = ok) and its findings; CLOSING asks for the one header in the same place _REVIEW_OUT does (once, above its findings), shown by a test that the composed prompt never asks for the header in two places — verify with `python3 plugin/tests/run.py test_audit_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a two-header reply (ok then changes needed; changes needed twice) and a prompt test; red on trunk
2. [x] parse: most severe of several valid headers; CLOSING reworded to match _REVIEW_OUT
## Resume here
## Docs impact
none: internal prompt wording and parser; no doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 35 tests in 51.9s (1 jobs, 16 at a time; slowest: AuditRun 35s; cpu 35.7 s) / OK [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:54:52Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 35 tests in 51.9s (1 jobs, 16 at a time; slowest: AuditRun 35s; cpu 35.7 s) / OK [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:54:52Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run -k several_verdict -k one_place` → exit 0 · Ran 2 tests in 6.1s (2 jobs, 16 at a time; slowest: AuditRun.test_the_prompt_asks_for_the_verdict_header_in_one_place 1s, AuditRun.test_several_verdict_headers_give_the_most_severe_verdict 1s; cpu 2.5 s) / OK [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:55:00Z)
- (step 2) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 9.9s (0 jobs, 16 at a time; slowest: ; cpu 6.5 s); 35 more green in the cache / OK [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:55:14Z)
- `python3 plugin/tests/run.py test_audit_run -k several_verdict -k one_place` → ✗ exit 1 · Ran 2 tests in 12.4s (2 jobs, 16 at a time; slowest: AuditRun.test_the_prompt_asks_for_the_verdict_header_in_one_place 1s, AuditRun.test_several_verdict_headers_give_the_most_severe_verdict 1s; cpu 7.2 s) / FAILED (2 classes: test_audit_run.AuditRun.test_the_prompt_asks_for_the_verdict_header_in_one_place, test_audit_run.AuditRun.test_several_verdict_headers_give_the_most_severe_verdict) (start tree + this task's tests) [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:55:32Z)
- `python3 plugin/tests/run.py test_audit_run -k several_verdict -k one_place` → exit 0 · Ran 2 tests in 3.6s (2 jobs, 16 at a time; slowest: AuditRun.test_the_prompt_asks_for_the_verdict_header_in_one_place 1s, AuditRun.test_several_verdict_headers_give_the_most_severe_verdict 1s; cpu 2.4 s) / OK [ran] [tree 62cbc50350f2] [world c30dcdb9a4] (2026-11-22T23:55:32Z)
- (audit intent) `lead diagnosed the cause (CLOSING vs _REVIEW_OUT, 3 lost lenses) + builder tests (test_audit_run 35, prove red->green)` → several headers -> most severe; CLOSING asks once where the format does; prompt test [tree 62cbc50350f2] (2026-11-22T23:58:03Z)
- (audit adversary) `lead diagnosed the cause (CLOSING vs _REVIEW_OUT, 3 lost lenses) + builder tests (test_audit_run 35, prove red->green)` → fails closed: any changes needed wins, MEDIUM+ finding still overrides ok, no header still no verdict; lens name re.escape'd [tree 62cbc50350f2] (2026-11-22T23:58:03Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 35 tests in 22.8s (35 jobs, 16 at a time; slowest: AuditRun.test_a_spilled_briefs_context_and_checklists_are_in_each_reviewers_prompt 3s, AuditRun.test_depth_map_an_explicit_lens_or_model_wins 2s, AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 2s; cpu 39.7 s; waited 6 s of 23 s wall for a slot (24%), 51 s summed over jobs; left free slots to others: fair share 3 s of 23 s wall) / OK [ran] [tree e3e08150aac9] [world c30dcdb9a4] (2026-11-23T00:11:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e55e64332)` → as recorded before the merge, after lane tip e55e64332 [tree e3e08150aac9] (2026-11-23T00:11:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e55e64332)` → as recorded before the merge, after lane tip e55e64332 [tree e3e08150aac9] (2026-11-23T00:11:12Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e55e64332)` → as recorded before the merge, after lane tip e55e64332 [tree e3e08150aac9] (2026-11-23T00:11:12Z)
## Log
- 2026-11-22T23:52:33Z created
- 2026-11-22T23:52:39Z set priority=urgent
- 2026-11-22T23:52:40Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/tests/test_audit_run.py']
- 2026-11-22T23:52:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6028.builder.md
- 2026-11-22T23:52:59Z focused
- 2026-11-22T23:52:59Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-22T23:56:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T23:58:16Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ...1`) was read, but I did not check how the brief's copy of it renders in a real prep run. ## self: ok))
- 2026-11-23T00:10:23Z merged worktree-agent-a555e6560f2539851 in merge train
- 2026-11-23T00:11:19Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:11:25Z done
- 2026-11-23T00:11:25Z land: close commit pending
- 2026-11-23T00:22:19Z committed 468200de4 (1 file)
- 2026-11-23T00:22:20Z land: close committed
- 2026-11-23T00:22:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a555e6560f2539851
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6011 [FIX M, done, 4 steps] Lane pilot answers are lost: lanepilot prints {lanes:[…]} as indented JSON, pilotsig reads the last line as {tid,outcome} → every accept/ch…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- T-5569 [FEATURE L, planned, 1 steps] Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: An audit reviewer reply carrying its verdict header more than once now gets the most severe verdict instead of none, and the closing prompt line asks for the header once, where the format puts it, not again at the end (T-6028).
TITLE: Audit run: duplicate verdict headers resolve to the most severe verdict (T-6028)
LESSON: Two prompt lines that each say where the answer goes make a reply with two answers; ask for the output shape in one place and make the parser tolerant of the repeat.
NUMBERS: none: a parse and prompt-wording fix; 3 lenses lost to it in one day
DOCS: none: internal prompt wording and parser; no doc names it
WHY-NOT-CAUGHT: none: T-6011 added CLOSING with a test of its own wording, and no test composed the whole prompt and counted where the header is asked for; now one does
LENSES: cost: no new calls, a prompt line reworded x ~100 agents; error: no header still gives no verdict, so it fails closed, and a MEDIUM+ finding still turns ok into changes needed; races: none; test: test_several_verdict_headers_give_the_most_severe_verdict (fails without the change); input: reviewer reply text is read by regex with markup stripped, the lens name is re.escape'd
## Measurements
none: a parse and prompt-wording fix; 3 lenses lost to it in one day
## Why not caught
none: T-6011 added CLOSING with a test of its own wording, and no test composed the whole prompt and counted where the header is asked for; now one does
## Lessons
- Two prompt lines that each say where the answer goes make a reply with two answers; ask for the output shape in one place and make the parser tolerant of the repeat.
## Files touched
- plugin/tests/test_audit_run.py
- plugin/lib/sampo/auditrun.py
