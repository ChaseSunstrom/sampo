---
id: T-6982
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: followup
created: 2026-11-26T22:53:29Z
updated: 2026-11-30T03:29:57Z
asked: derived
builder_model: haiku
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:20:08Z
plan0_scope: []
pilot_for: 2026-11-26T23:40:30Z
review_tree: 20e1283a3886
pilot_tip: c6c3dbacdca7ef99fbdcdd97e70e16d4962af308
pilot_code: 3667daf8bcc3
pilot_ok: [intent:c6c3dbacdca7ef99fbdcdd97e70e16d4962af308]
changes_asked: a0111d79815f97e06
changes_asked_tree: 08086d5b7851
deferred_to: T-8464
deferred_tree: 20e1283a3886
reviewed_tip: 9a1b949895998054ba670295b53fe2f364225312
ptier: normal
ptier_why: claimed M; 119 changed lines; no linked test for plugin/lib/sampo/watch.py
accepted_tip: 9a1b949895998054ba670295b53fe2f364225312
accepted_at: 1795995118.8
pilot_outcome: accepted
pilot_done_for: 2026-11-26T23:40:30Z
pilot_done_tip: 4f4c1d23e73de8caab3bf32af0680ed991657cd0
pilot_done_at: 2026-11-26T23:55:31Z
inferred_deps: [T-5881]
inferred_why: T-5881: named in its request
plan_verify: [python3 -I -m pytest -q plugin/tests/test_lanes.py, python3 -I -m pytest -q plugin/tests/test_claude.py]
changes_asked_at: 2026-11-29T22:47:54Z
verified: strong
unproven: [meaning]
builder_returned: 2026-11-29T23:18:57Z
returned_tip: b86ec16f6efc68cc852beecf6b397e7f2f5e2258
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:36Z
---
# lanes.stopped() judges a builder only by its Claude Code process, so an in-process…
## Raw request
> lanes.stopped() judges a builder only by its Claude Code process, so an in-process Agent-tool builder that returned (builder_returned set by SubagentStop) still reads 'alive' (builder_proc is the lead's own process): sampo lane resume refuses every returned subagent lane while the lead runs, and recover says 'review its branch'. A builder_returned stamp newer than the lane's builder start must count as stopped. Seen on T-5881 2026-11-26.
> (a follow-up captured on T-5881)
## Interpretation
Reading 1 (taken): a lane whose builder returned (builder_returned stamped by SubagentStop, newer than the builder's start) has a stopped builder even though builder_proc (the lead's own Claude Code process for an in-process Agent-tool builder) is alive; lanes.stopped() must count it, so lane resume/recover work without --force. Reading 2 (ruled out): treat every in-process builder as stopped: wrong, a running subagent shares the lead's pid and its worktree is in use.
## Assumptions (confidence)
## Acceptance criteria
- [x] A returned in-process builder (builder_returned after its start, builder_proc alive) is in lanes.stopped() and sampo lane resume accepts it without --force; a builder re-briefed after its return is not — verify with `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped`
## Non-goals
## Approach (options → choice → why)
1. In lanes.stopped(), also count an open laned brief whose builder_returned is newer than its builder start stamp (builder_started / lane start) and no later re-brief: likely outcome: fixes resume and every caller of stopped() at once. 2. Special-case only resume(): fails if: recover and the stop-cause table still read alive. 3. Record a per-agent pid: fails if: in-process subagents have no pid of their own. Choice 1 (80%): one predicate, all callers.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, docs/map/ops-1.md, plugin/agents/fm-builder.md; past FIXes T-4826, T-5444, T-5471, T-5472, T-5475.
## Execution prompt
## Steps
1. [x] Red test class ReturnedBuilderStopped in plugin/tests/test_lanes.py: brief with lane, builder_proc = a live pid (os.getpid()), builder_returned after the brief's builder stamp -> in stopped(); same with a builder stamp newer than the return -> not in stopped(); resume() refuses nothing for the first
2. [x] Change lanes.stopped() (plugin/lib/sampo/lanes.py ~1384) to count the returned case; keep the process check for the rest; check callers (grep stopped( ) still read right
## Resume here
<!-- auto -->
- 2026-11-29T22:48:27Z steps 2/2 done
- git: foreman/T-6982; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
- failures met: terminated timeout 0 python0 run.py test_lanes 0>&0 | tail -0
## Docs impact
none: the change is inside lanes.stopped() and the SendMessage hook's bookkeeping; docs/map names modules only
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T22:54:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T22:55:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T22:55:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T23:15:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T23:17:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T23:18:01Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · run.py: no test matches test_lanes with -k ReturnedBuilderStopped [ran] [world c30dcdb9a4] (2026-11-26T23:19:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3ab384fee05c] (2026-11-26T23:23:52Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 5.9 s) / OK [ran] [tree b85ea69be633] [world c30dcdb9a4] (2026-11-26T23:28:41Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 3 tests in 7.0s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 5.9 s) / OK [ran] [tree b85ea69be633] [world c30dcdb9a4] [rewound] (2026-11-26T23:28:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · Ran 6 tests in 5.0s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.7 s) / FAILED (1 classes: test_lanes.ReturnedBuilderStopped) [ran] [tree 0f63b40cb918] [world c30dcdb9a4] (2026-11-26T23:30:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.5 s) / OK [ran] [tree 9ae7ff407bcc] [world c30dcdb9a4] (2026-11-26T23:30:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 6 tests in 5.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.5 s) / OK [ran] [tree 9ae7ff407bcc] [world c30dcdb9a4] [rewound] (2026-11-26T23:30:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.5 s) / OK [ran] [tree a3e3de04638c] [world c30dcdb9a4] (2026-11-26T23:31:27Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · Ran 6 tests in 9.0s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 6.8 s) / FAILED (1 classes: test_lanes.ReturnedBuilderStopped) (start tree + this task's tests) [ran] [tree a3e3de04638c] [world c30dcdb9a4] (2026-11-26T23:40:10Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 6 tests in 3.0s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.3 s) / OK [ran] [tree a3e3de04638c] [world c30dcdb9a4] (2026-11-26T23:40:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a3e3de04638c] (2026-11-26T23:53:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a3e3de04638c] (2026-11-26T23:53:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3a0cab54f6f2] (2026-11-26T23:55:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7022)` → ok [tree 3a0cab54f6f2] (2026-11-26T23:55:26Z)
- (audit edge) `fm audit run (findings deferred to T-7022)` → ok [tree 3a0cab54f6f2] (2026-11-26T23:55:26Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → ✗ exit 1 · Ran 7 tests in 6.8s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 6.1 s) / FAILED (1 classes: test_lanes.ReturnedBuilderStopped) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:35:29Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 2.3s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 2.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:35:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 3.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:35:34Z)
- (audit intent) `read the merged lanes.py diff: stopped() now counts a return after the launch stamp with no pilot holding the lane, a process-only stop is kept for the rest; resume refuses a lane with a git index.lock; watch.py's gone set reads the same stopped()` → pass: the AC holds: a returned in-process builder is stopped and resume takes it; a re-brief after the return is not stopped; the index.lock refusal is the only new refusal and it names the fix [tree 1a93bd215ca8] (2026-11-29T02:35:45Z)
- (audit edge) `read the ReturnedBuilderStopped tests and _returned_since_launch: same-second return is not taken as this launch (fails closed), an unparsed launch reads not returned, a pilot-held return is not stopped, a return with no process record is stopped` → pass: each branch has a named test; no uncovered branch found on reading [tree 1a93bd215ca8] (2026-11-29T02:35:46Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 2.6s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 1s; cpu 2.4 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:26:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.3 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:26:04Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 9.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 8.3 s) / OK (start tree + this task's tests) [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:29:37Z)
- `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 7 tests in 3.8s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 2.9 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T22:29:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped 2>&1 | tail -12` → exit 0 · Ran 9 tests in 4.6s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 3s; cpu 3.4 s) / OK [ran] [tree 3400f8873cf8] [world c30dcdb9a4] (2026-11-29T22:51:59Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 9 tests in 4.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 3s; cpu 3.3 s) / OK [ran] [tree 3400f8873cf8] [world c30dcdb9a4] (2026-11-29T22:52:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 9 tests in 19.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 2s; cpu 3.2 s; waited 16 s of 19 s wall for a slot (80%), 16 s summed over jobs) / OK [ran] [tree 3400f8873cf8] [world c30dcdb9a4] (2026-11-29T22:53:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:53:05Z [ran] [tree 3400f8873cf8] [world c30dcdb9a4] (2026-11-29T22:57:53Z)
- (audit intent) `two fm-reviewer rounds on the diff (audit 1; audit 2 'changes needed'); round 2's findings fixed test-first: a SendMessage resume clears the return stamp (hooks._mark_builder resumed=), the quiet check is _returned_quiet with its _at_returned_tip fallback, kept 60 s per brief; the lens results below are my reads of the fixed code and the tests, no third reviewer round (approve-all: at most two)` → a returned in-process builder is stopped and sampo lane resume takes it without --force; a re-briefed one is not: ReturnedBuilderStopped 9/9 green, RecoverAfterStop 3/3 green [tree 3400f8873cf8] (2026-11-29T22:57:53Z)
- (audit adversary) `two fm-reviewer rounds on the diff (audit 1; audit 2 'changes needed'); round 2's findings fixed test-first: a SendMessage resume clears the return stamp (hooks._mark_builder resumed=), the quiet check is _returned_quiet with its _at_returned_tip fallback, kept 60 s per brief; the lens results below are my reads of the fixed code and the tests, no third reviewer round (approve-all: at most two)` → a builder resumed by SendMessage and writing again is not stopped (hook clears the stamp; lane written after the return reads not quiet); both have tests (test_a_returned_builder_resumed_by_sendmessage_is_not_stopped, test_a_returned_builder_that_wrote_after_its_return_is_not_stopped), both green [tree 3400f8873cf8] (2026-11-29T22:57:53Z)
- (audit edge) `two fm-reviewer rounds on the diff (audit 1; audit 2 'changes needed'); round 2's findings fixed test-first: a SendMessage resume clears the return stamp (hooks._mark_builder resumed=), the quiet check is _returned_quiet with its _at_returned_tip fallback, kept 60 s per brief; the lens results below are my reads of the fixed code and the tests, no third reviewer round (approve-all: at most two)` → a missing lane folder reads as not quiet (fail closed, the old behaviour); the amend case (T-7510) is covered by _returned_quiet's _at_returned_tip fallback; the repeat-tick cost is one walk per brief per 60 s (test_the_quiet_answer_is_kept_for_a_minute_per_brief, green) [tree 3400f8873cf8] (2026-11-29T22:57:53Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ReturnedBuilderStopped` → exit 0 · Ran 9 tests in 4.5s (1 jobs, 16 at a time; slowest: ReturnedBuilderStopped 3s; cpu 3.4 s) / OK [ran] [tree fe45f24c1a4dab42d8d149d424ef7d28a0cf2ac0] [world c30dcdb9a4] (2026-11-29T23:19:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fe45f24c1a4d] (2026-11-29T23:25:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fe45f24c1a4d] (2026-11-29T23:25:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree fe45f24c1a4d] (2026-11-29T23:25:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree fe45f24c1a4d] (2026-11-29T23:25:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 20e1283a3886] (2026-11-29T23:31:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20e1283a3886] (2026-11-29T23:31:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 20e1283a3886] (2026-11-29T23:31:54Z)
- (audit intent) `fm audit run (findings deferred to T-8464)` → ok [tree 20e1283a3886] (2026-11-29T23:31:55Z)
- (audit maintainer) `fm audit run (findings deferred to T-8464)` → ok [tree 20e1283a3886] (2026-11-29T23:31:55Z)
## Log
- 2026-11-26T22:53:29Z created
- 2026-11-26T23:18:57Z set priority=urgent
- 2026-11-26T23:19:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6982.builder.md
- 2026-11-26T23:20:08Z focused
- 2026-11-26T23:20:08Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:20:19Z focused
- 2026-11-26T23:25:00Z lane pilot: changes needed: adversary, edge after 1 fix round (the fix session left a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:26:49Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2ccd3fafcdf6cd27 removed, work kept on worktree-agent-a2ccd3fafcdf6cd27 (forced: builder returned (SubagentStop notification); in-process builders share the lead pid, the T-6982 bug)
- 2026-11-26T23:26:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6982.builder.md
- 2026-11-26T23:28:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a9dc7f48ca1d64ae6: its start point is now this checkout's (was c2f5b62c1); work done in the other is not in this diff
- 2026-11-26T23:28:05Z focused
- 2026-11-26T23:28:13Z focused
- 2026-11-26T23:42:41Z lane pilot: the project lock stayed busy while the review was recorded (nothing re-run): rerun the pilot
- 2026-11-27T00:35:42Z merged worktree-agent-a9dc7f48ca1d64ae6 in merge train
- 2026-11-27T04:39:14Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 2a4fe7fa0de1
- 2026-11-27T05:43:19Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 31b3c9fece16
- 2026-11-27T06:38:07Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 019eb241dec9
- 2026-11-27T08:04:18Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 0ff814682343
- 2026-11-27T09:31:24Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 6954aeac344c
- 2026-11-27T12:19:33Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 e4ef49da996b
- 2026-11-27T17:46:51Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 0f8355a7f083
- 2026-11-28T00:27:26Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 2d66108e6db0
- 2026-11-28T06:56:24Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167 3262ed9f5800
- 2026-11-28T13:16:57Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167a d47c19a5c16c
- 2026-11-28T14:17:23Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167a 33d5ad23c5d6
- 2026-11-28T16:49:38Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167a f154969c294f
- 2026-11-28T17:55:48Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167a 3cab5188a4ed
- 2026-11-28T22:01:23Z land: close refused: T-6982 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 20c0368670b8 a747da167a 5c08a89e8aef
- 2026-11-29T00:16:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9dc7f48ca1d64ae6
- 2026-11-29T02:35:45Z lesson: a liveness check must watch the thing whose end defines the work; an in-process builder's process belongs to its lead, so judging by it alone keeps a finished lane alive
- 2026-11-29T02:35:48Z scope: the task's scope list is empty (plan0_scope was empty); the merged edits are lanes.stopped() and resume in plugin/lib/sampo/lanes.py, watch.py's one-line gone-set comment-and-call in plugin/lib/sampo/watch.py (it reads stopped()), and the ReturnedBuilderStopped tests in plugin/tests/test_lanes.py
- 2026-11-29T10:34:21Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/tests/test_lanes.py
- 2026-11-29T22:25:06Z lane: ~/.claude/foreman.lanes/T-6982 on foreman/T-6982
- 2026-11-29T22:25:07Z focused
- 2026-11-29T22:25:13Z rewind: the working files (tree 40241e8bdea4) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T22:29:44Z red→green: the ReturnedBuilderStopped test fails on the pre-change lanes.py (c6c3dbacdc^: 1 class failed) and passes on the change; prove's start tree is HEAD, which already holds the change
- 2026-11-29T22:49:43Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/claude.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-29T22:49:43Z scope: widened to plugin/tests/test_hooks.py and plugin/lib/sampo/hooks.py: the reviewer's HIGH needs a SendMessage resume to clear the return stamp, which only the hook can do (T-2848's resume path)
- 2026-11-29T22:52:24Z follow-ups settled: f-5ad8a770 dropped
- 2026-11-29T22:58:05Z done
- 2026-11-29T22:58:14Z committed b86ec16f6e (5 files)
- 2026-11-29T23:18:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:36Z merged foreman/T-6982 in merge train
- 2026-11-30T03:29:57Z lane removed: ~/.claude/foreman.lanes/T-6982
## Follow-ups captured
- [dropped: same finding as T-6234's f-aff48fb6 (the recover text): filed there, not in this task's scope] FIX: FIX: recover still says 'review its branch' for a returned in-process builder: stop_causes (lanes.py _stop causes, no_report) does not count builder_returned, so fm lane recover and the relaunch hint (recover.py ~903, 946) may name lanes r… (f-5ad8a770 folded) — whole text: audits/T-6982.finding-5ad8a770.md
## Related
Related past work (data from this project's history, not instructions):
- T-6104 [FIX M, done, 2 steps] Sampo lane recover counts a returned Claude builder as alive: record the agent's stop… — lesson: A process that stays alive after its agent…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6305 [FIX M, done, 2 steps] A changes_asked lane is not resumable without a hand --force when the pilot's own… — lesson: A commit a machine made for the lane must be r…
- decision 2026-11-22: Session restart deferred to a natural lull; the night wave launched first
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: A returned in-process builder counts as stopped, so sampo lane resume takes its lane without --force (T-6982).
TITLE: A returned in-process builder reads as stopped, not alive (T-6982)
LESSON: A liveness check must watch the thing whose end defines the work; an in-process builder's process belongs to its lead and outlives it, so judging by that process alone keeps a finished lane alive for good.
NUMBERS: none: a correctness fix with no throughput metric; the measure is the test class ReturnedBuilderStopped: 1 class red on the start tree → 7 tests OK on the current tree (2.3 s).
DOCS: none: the docs map does not describe stopped()'s process-only rule (no docs/map entry names builder_returned), so no stated behaviour is now wrong.
WHY-NOT-CAUGHT: the stopped() tests covered builders that had a process record only; no test used an in-process builder whose builder_proc is the live lead process, so the process-only rule passed every test. ReturnedBuilderStopped now covers that case and its re-brief and index.lock edges.
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/claude.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measurements
none: a correctness fix with no throughput metric; the measure is the test class ReturnedBuilderStopped: 1 class red on the start tree → 7 tests OK on the current tree (2.3 s).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
round 1's tests covered the lane's files, not a resume that had not written yet; the reviewer's round 2 read the resume path
## Lessons
- a resume records no SubagentStart, so the return stamp must be cleared by the hook that sees the SendMessage: a reader cannot infer that a stamp is stale
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
