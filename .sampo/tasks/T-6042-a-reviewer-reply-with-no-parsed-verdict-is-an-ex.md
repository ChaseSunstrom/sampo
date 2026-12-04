---
id: T-6042
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T02:30:18Z
asked: verbatim
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 55
predict_attempts: 1
plan0_at: 2026-11-23T00:45:08Z
plan0_scope: []
pilot_for: 2026-11-23T00:59:33Z
review_tree: 410f7bdbae73
pilot_tip: 320f8d93bc13167de846cf881844f3853c6f7734
pilot_done_for: 2026-11-23T00:59:33Z
pilot_done_tip: 320f8d93bc13167de846cf881844f3853c6f7734
pilot_outcome: changes
builder_returned: 2026-11-23T00:59:33Z
reviewed_tip: 320f8d93bc13167de846cf881844f3853c6f7734
ptier: normal
ptier_why: claimed M; 6 files; 225 changed lines; no linked test for plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/selfcheck.py
accepted_tip: 320f8d93bc13167de846cf881844f3853c6f7734
accepted_at: 1795396194.0
lane_stop: merged 2026-11-23T01:20:25Z
verified: strong
---
# A reviewer reply with no parsed verdict is an exception ("reply unparsed", counted),…
## Raw request
> FIX: A reviewer reply with no parsed verdict is an exception ("reply unparsed", counted), never "changes needed" (lanepilot.py:154 today); selfcheck gains a verdict_rate check (pilot runs whose verdicts came back empty over a window → files a task) and the unshipped check files a task instead of only telling the lead
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: a pilot run whose reviewers return unparseable text ends as exception "reply unparsed"; selfcheck files a task when N pilot runs in a window parsed no verdict, and when nothing shipped for SHIP_H hours
## Interpretation
Today every pilot verdict was lost for hours (auditrun.parse vs cli._REVIEW_OUT drift) and nobody but the lead noticed, because lanepilot treats a reviewer with no parsed verdict as 'changes needed' (lanepilot.py ~154) and selfcheck has no verdict-rate check; the 2-day no-push only told the lead. Reading 1 (chosen): an unparsed reviewer reply makes the pilot outcome an exception 'reply unparsed' (counted in the ledger, never changes_asked), selfcheck gains a verdict_rate check over pilot ledger events that files a task when N runs in a window parsed no verdict, and the unshipped check files a task through selfcheck.act instead of only notifying. Reading 2: make the parser more lenient; ruled out, that hides the next drift instead of surfacing it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a pilot run whose reviewers return text that parses to no verdict ends with outcome exception and why 'reply unparsed: <lenses>', never changes needed; a timed-out reviewer keeps its own reason — verify with `python3 plugin/tests/run.py test_lanepilot -k Unparsed`
- [x] selfcheck files a task when 3+ pilot runs in its window parsed no verdict, and when nothing shipped for SHIP_H hours, through act's backoff and daily cap; a window with parsed verdicts files nothing — verify with `python3 plugin/tests/run.py test_selfcheck -k VerdictRate`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: selfcheck.CHECKS/act (level-triggered, backoff, daily cap) and the pilot's ledger events (pilot_done/pilot_changes data.lenses/verdicts); add verdict_rate (window e.g. 2 h, threshold e.g. 3 runs with zero parsed verdicts), make unshipped file via act; in lanepilot, a lens whose reply parsed to None is 'unparsed' and the outcome is exception with why naming the lenses. fails if: a reviewer that legitimately timed out reads as unparsed: keep timeout/no-reply as its own reason, distinct from unparsed text. 2) An alarm in the land log only. fails if: nobody reads it (today's case). 3) Do less: only the lanepilot outcome change. fails if: the next silent stage still needs the lead to notice. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: Unparsed (lanepilot) and VerdictRate + UnshippedFiles (selfcheck) cases, red on trunk
2. [x] lanepilot: unparsed → exception outcome with the lenses named and a counted ledger field; selfcheck: verdict_rate check and unshipped filing via act
## Resume here
## Docs impact
none: selfcheck checks and pilot reasons are not described in docs
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k Unparsed` → exit 0 · Ran 4 tests in 3.4s (1 jobs, 16 at a time; slowest: Unparsed 3s; cpu 2.8 s) / OK [ran] [tree e515846bf768] [world c30dcdb9a4] (2026-11-23T00:49:03Z)
- (step 2) `python3 plugin/tests/run.py test_selfcheck -k VerdictRate` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 16 at a time; slowest: VerdictRate 0s; cpu 1.2 s) / OK [ran] [tree e515846bf768] [world c30dcdb9a4] (2026-11-23T00:49:06Z)
- `python3 plugin/tests/run.py test_lanepilot -k Unparsed` → ✗ exit 1 · Ran 4 tests in 8.2s (1 jobs, 16 at a time; slowest: Unparsed 3s; cpu 7.3 s) / FAILED (1 classes: test_lanepilot.Unparsed) (start tree + this task's tests) [ran] [tree e515846bf768] [world c30dcdb9a4] (2026-11-23T00:49:20Z)
- `python3 plugin/tests/run.py test_lanepilot -k Unparsed` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 16 at a time; slowest: Unparsed 3s; cpu 3.2 s) / OK [ran] [tree e515846bf768] [world c30dcdb9a4] (2026-11-23T00:49:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e515846bf768] (2026-11-23T00:51:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 410f7bdbae73] (2026-11-23T01:01:33Z)
- (audit intent) `round 2: AC2 covers half the request` → ok with follow-up: UnshippedFiles covers the other half; leftovers in T-6072 [tree 410f7bdbae73] (2026-11-23T01:09:52Z)
- (audit edge) `round 2: unguarded lock+log can crash after a paid review; deferred/blocked refile` → ok with follow-up: T-6072 [tree 410f7bdbae73] (2026-11-23T01:09:52Z)
- (audit operator) `round 2: unshipped check and lanepilot 150-152 items` → ok with follow-up: T-6072 [tree 410f7bdbae73] (2026-11-23T01:09:52Z)
- (audit maintainer) `round 2: unparsed classification untested in test_audit_run` → ok with follow-up: T-6072 [tree 410f7bdbae73] (2026-11-23T01:09:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k Unparsed` → exit 0 · Ran 6 tests in 9.9s (1 jobs, 16 at a time; slowest: Unparsed 8s; cpu 4.2 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:26:32Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck -k VerdictRate` → exit 0 · Ran 6 tests in 2.4s (1 jobs, 16 at a time; slowest: VerdictRate 0s; cpu 1.4 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:26:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320f8d93b)` → as recorded before the merge, after lane tip 320f8d93b [tree 18d3b07c2cef] (2026-11-23T01:26:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320f8d93b)` → as recorded before the merge, after lane tip 320f8d93b [tree 18d3b07c2cef] (2026-11-23T01:26:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320f8d93b)` → as recorded before the merge, after lane tip 320f8d93b [tree 18d3b07c2cef] (2026-11-23T01:26:32Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320f8d93b)` → as recorded before the merge, after lane tip 320f8d93b [tree 18d3b07c2cef] (2026-11-23T01:26:32Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320f8d93b)` → as recorded before the merge, after lane tip 320f8d93b [tree 18d3b07c2cef] (2026-11-23T01:26:32Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:42:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6042.builder.md
- 2026-11-23T00:45:08Z focused
- 2026-11-23T00:45:08Z predicted from its closes: 55 min, 1 attempt(s)
- 2026-11-23T00:49:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T00:59:33Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-23T01:20:25Z merged worktree-agent-ac72d5dde068a7a1a in merge train
- 2026-11-23T01:26:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:26:45Z done
- 2026-11-23T01:26:45Z land: close commit pending
- 2026-11-23T02:30:16Z committed dd89655a2 (1 file)
- 2026-11-23T02:30:17Z land: close committed
- 2026-11-23T02:30:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac72d5dde068a7a1a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6043 [FEATURE M, planned, 2 steps] Typed reviewer replies: one schema {lens, verdict, findings[{severity, file, line,…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: A pilot reviewer reply that parses to no verdict now ends the run as the exception "reply unparsed" (counted, never changes needed), and selfcheck files a task when 3 runs in 2 h parsed no verdict or when landed work sits unshipped (T-6042).
TITLE: Unparsed reviewer replies are counted exceptions; selfcheck files on lost verdicts and unshipped work (T-6042)
LESSON: A silent stage needs a counted event and a level-triggered check that files, or only the lead ever notices the drift.
NUMBERS: none: behaviour change, no measured metric
DOCS: none: selfcheck checks and pilot reasons are not described in docs
WHY-NOT-CAUGHT: no selfcheck counted pilot verdicts, and lanepilot read a missing verdict as changes needed; the Unparsed and VerdictRate tests now cover both
LENSES: cost: one ledger scan per selfcheck sweep (cached 300 s) x ~100 agents, trivial; error: a failed capture spawn falls to act's tell and an unreadable ledger yields no hit; races: pilot_unparsed is written under the project lock before the outcome returns; test: test_lanepilot.Unparsed.test_text_with_no_verdict_is_an_exception_naming_the_lenses_and_never_changes; input: reviewer reply text reaches only the existing bounded, defanged reason and the lens names
## Measurements
none: behaviour change, no measured metric
## Why not caught
no selfcheck counted pilot verdicts, and lanepilot read a missing verdict as changes needed; the Unparsed and VerdictRate tests now cover both
## Lessons
- A silent stage needs a counted event and a level-triggered check that files, or only the lead ever notices the drift.
## Files touched
- plugin/tests/test_audit_run.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_selfcheck.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/selfcheck.py
