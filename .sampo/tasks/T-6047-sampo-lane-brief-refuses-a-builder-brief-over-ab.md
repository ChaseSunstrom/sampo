---
id: T-6047
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T02:30:10Z
asked: verbatim
builder_model: sonnet
base: 00fbea7ff7decd61505c280972d13bf992ddcb19
base_tree: 44ebb9f60a336e7e55d17cdd48c54d4f790c8305
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-23T00:45:13Z
plan0_scope: []
pilot_for: 2026-11-23T01:03:48Z
review_tree: 5d3958fecda2
pilot_tip: d0d126b315e66fd840dc75085d31138a8a28ce0f
pilot_done_for: 2026-11-23T01:03:48Z
pilot_done_tip: d0d126b315e66fd840dc75085d31138a8a28ce0f
pilot_outcome: changes
builder_returned: 2026-11-23T01:03:48Z
reviewed_tip: d0d126b315e66fd840dc75085d31138a8a28ce0f
ptier: normal
ptier_why: claimed M; 256 changed lines; no linked test for plugin/lib/sampo/cli.py
accepted_tip: d0d126b315e66fd840dc75085d31138a8a28ce0f
accepted_at: 1795396196.3
lane_stop: merged 2026-11-23T01:20:25Z
verified: strong
unproven: [perf-typed]
---
# Sampo lane brief refuses a builder brief over about 8k chars at plan time and prints how…
## Raw request
> PERF: sampo lane brief refuses a builder brief over about 8k chars at plan time and prints how to split it (by criteria into chained lanes); today lanes.py:5372 only warns, and briefs over 16k land first time 48% vs 93% at 8k or less
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: a plan whose rendered builder brief exceeds the cap is refused with the split printed; under the cap is unchanged
## Interpretation
Builder briefs over 16k chars land first time 48% vs 93% at 8k or less, yet lanes.py (~5372) only warns 'split it' and writes the brief anyway. Reading 1 (chosen): sampo lane brief refuses a rendered builder brief over a cap (~8k chars of the task's own text, excluding the fixed builder preamble) and prints a split plan: the criteria grouped into chained lanes (task new ... with depends_on), each under the cap; --why can override with a logged reason. Reading 2: trim the brief automatically; ruled out, trimming drops context the builder needs.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane brief refuses a builder brief whose task-owned text exceeds the cap and prints a split of its criteria into chained lanes each under the cap; an override with a reason is logged; a brief under the cap renders unchanged — verify with `python3 plugin/tests/run.py test_lane_brief -k SizeCap`
- [x] the refusal states the measured reason (first-time landing 93% at 8k or less vs 48% over 16k) so the split is justified to the reader — verify with `python3 plugin/tests/run.py test_lane_brief -k SizeCap`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: lanes.py's size buckets (OWN_MAX, the ~5372 warning) and depends_on; turn the warning into a refusal with a printed split by criteria; keep the override flag that exists for other brief refusals (--why) with a ledger reason. fails if: the fixed preamble alone nears the cap: measure the task's own part only. 2) Split automatically into child tasks. fails if: a mechanical split cuts one criterion's context in two. 3) Do less: a louder warning. fails if: briefs are still written (today). Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: over-cap refused with split printed, override logged, under-cap unchanged; red on trunk
2. [x] lanes brief: measure the task-owned part, refuse over the cap, print the split by criteria
## Resume here
<!-- auto -->
- 2026-11-23T00:59:13Z steps 2/2 done
- git: worktree-agent-ac505b73acac31897; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_brief.py
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lane_brief.py
## Docs impact
none: the lane --why help text names the cap
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 6.0s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 5.2 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree 5c2d4256c00d] [world c30dcdb9a4] (2026-11-23T00:46:31Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap 2>&1 | tail -30` → ✗ exit 1 · Ran 4 tests in 6.0s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 5.2 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree 5c2d4256c00d] [world c30dcdb9a4] (2026-11-23T00:46:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|AttributeError)|Ran "` → ✗ exit 1 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 1.7 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree e71c2cbf3a66] [world c30dcdb9a4] (2026-11-23T00:46:38Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|AttributeError)|Ran "` → ✗ exit 1 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 1.7 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree e71c2cbf3a66] [world c30dcdb9a4] (2026-11-23T00:46:38Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 1.6 s) / OK [ran] [tree 3c7f576ca95e] [world c30dcdb9a4] (2026-11-23T00:48:10Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 1.7 s) / OK [ran] [tree 3c7f576ca95e] [world c30dcdb9a4] (2026-11-23T00:48:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → ✗ exit 1 · Ran 9 tests in 4.5s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 2.3 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree f85e402dd6e1] [world c30dcdb9a4] (2026-11-23T01:00:11Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → ✗ exit 1 · Ran 9 tests in 4.5s (1 jobs, 16 at a time; slowest: SizeCap 1s; cpu 2.3 s) / FAILED (1 classes: test_lane_brief.SizeCap) [ran] [tree f85e402dd6e1] [world c30dcdb9a4] (2026-11-23T01:00:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 9 tests in 4.3s (1 jobs, 16 at a time; slowest: SizeCap 3s; cpu 3.0 s) / OK [ran] [tree 5d3958fecda2] [world c30dcdb9a4] (2026-11-23T01:00:20Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 9 tests in 4.3s (1 jobs, 16 at a time; slowest: SizeCap 3s; cpu 3.0 s) / OK [ran] [tree 5d3958fecda2] [world c30dcdb9a4] (2026-11-23T01:00:20Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 9 tests in 4.6s (1 jobs, 16 at a time; slowest: SizeCap 3s; cpu 2.8 s) / OK [ran] [tree 5d3958fecda2] [world c30dcdb9a4] (2026-11-23T01:03:34Z)
- (audit intent) `round 2: split follows section sizes, not exactly by criteria` → ok with follow-up: T-6072 [tree 5d3958fecda2] (2026-11-23T01:09:54Z)
- (audit adversary) `round 2: Non-goals and Race sections uncounted by the cap` → ok with follow-up: a size gate, not a security boundary; T-6072 [tree 5d3958fecda2] (2026-11-23T01:09:54Z)
- (audit edge) `round 2: resume/recover of an oversize branchless lane refused after teardown` → ok with follow-up: --oversize passes it; T-6072 [tree 5d3958fecda2] (2026-11-23T01:09:54Z)
- (audit operator) `round 2: batch callers at 2472/2302/4415` → ok with follow-up: T-6072 [tree 5d3958fecda2] (2026-11-23T01:09:55Z)
- (audit maintainer) `round 2: split estimate vs own_chars disagree` → ok with follow-up: T-6072 [tree 5d3958fecda2] (2026-11-23T01:09:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 9 tests in 4.1s (1 jobs, 16 at a time; slowest: SizeCap 3s; cpu 2.7 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:23:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k SizeCap` → exit 0 · Ran 9 tests in 4.1s (1 jobs, 16 at a time; slowest: SizeCap 3s; cpu 2.7 s) / OK [ran] [tree 18d3b07c2cef] [world c30dcdb9a4] (2026-11-23T01:23:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0d126b31)` → as recorded before the merge, after lane tip d0d126b31 [tree 18d3b07c2cef] (2026-11-23T01:23:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0d126b31)` → as recorded before the merge, after lane tip d0d126b31 [tree 18d3b07c2cef] (2026-11-23T01:23:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0d126b31)` → as recorded before the merge, after lane tip d0d126b31 [tree 18d3b07c2cef] (2026-11-23T01:23:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0d126b31)` → as recorded before the merge, after lane tip d0d126b31 [tree 18d3b07c2cef] (2026-11-23T01:23:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d0d126b31)` → as recorded before the merge, after lane tip d0d126b31 [tree 18d3b07c2cef] (2026-11-23T01:23:54Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:42:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6047.builder.md
- 2026-11-23T00:45:13Z focused
- 2026-11-23T00:45:13Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-23T00:48:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:03:48Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:20:25Z merged worktree-agent-ac505b73acac31897 in merge train
- 2026-11-23T01:24:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:24:12Z done
- 2026-11-23T01:24:12Z land: close commit pending
- 2026-11-23T02:30:09Z committed ccdbc824e (1 file)
- 2026-11-23T02:30:10Z land: close committed
- 2026-11-23T02:30:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac505b73acac31897
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6049 [FEATURE M, planned, 2 steps] Gate evidence: join every plan-gate and close-gate refusal and every review finding to…
- T-6042 [FIX M, active, 2 steps] A reviewer reply with no parsed verdict is an exception ("reply unparsed", counted),…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
## Close fields
CHANGELOG: sampo lane brief now refuses a builder brief whose own sections pass 8000 chars, printing the measured reason (93% first-time landing at 8k or less against 48% over 16k) and a split of its criteria into chained lanes, and --why REASON briefs it anyway with the reason logged (T-6047).
TITLE: Lane brief refuses an over-cap builder brief and prints the split (T-6047)
LESSON: a size advice that still writes the artifact changes nothing: put the measured cap at the door, print the way through, and keep an override that logs a reason.
NUMBERS: none: the cap enforces a measured 93% vs 48% first-time landing (T-6036); no run measured after the change yet
DOCS: none: the lane --why help text names the cap
LENSES: cost: one len sum per brief x briefs x ~100 agents, negligible; error: refuses with a PolicyError before any write or claim, fails closed; races: none, the refusal runs before the preclaim and the ledger event is written after the brief; test: SizeCap.test_over_the_cap_is_refused_with_the_split_and_the_measured_reason; input: task text is only measured and echoed through c.fit, the `--why` reason is capped at 300 chars and redacted by the ledger
## Measurements
none: the cap enforces a measured 93% vs 48% first-time landing (T-6036); no run measured after the change yet
## Lessons
- a size advice that still writes the artifact changes nothing: put the measured cap at the door, print the way through, and keep an override that logs a reason.
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
