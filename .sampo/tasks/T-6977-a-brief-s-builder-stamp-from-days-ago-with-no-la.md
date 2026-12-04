---
id: T-6977
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py, plugin/tests/test_builder_mark.py]
depends_on: []
source: discovered
created: 2026-11-26T22:48:33Z
updated: 2026-11-30T19:23:33Z
asked: derived
builder_model: haiku
base: ea8e463860a9185733437ea800097025f355e4b2
base_tree: c3bab3f74f216888c877cba072e125a8d9eb9264
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:20:13Z
plan0_scope: []
pilot_for: 2026-11-26T23:32:30Z
review_tree: 2b49b99154da
pilot_tip: 11bbe84dae2f66a325ad7d18955eaa131242e323
pilot_code: 3667daf8bcc3
pilot_ok: [edge:11bbe84dae2f66a325ad7d18955eaa131242e323]
changes_asked: acfa4983cbea9f35e
changes_asked_tree: 0608cf726c1f
pilot_outcome: accepted
pilot_done_for: 2026-11-26T23:32:30Z
pilot_done_tip: b6479d3ea4f67463361475a484b05dc6ae9587ac
reviewed_tip: 5ff90f9a3d3599ccdb565e18d0f63e2f39d6366a
ptier: normal
ptier_why: claimed M; 97 changed lines
accepted_tip: 5ff90f9a3d3599ccdb565e18d0f63e2f39d6366a
accepted_at: 1796014490.0
deferred_to: T-7012
deferred_tree: 35ff7052c2a8
plan_verify: [python3 -I plugin/tests/run.py test_builder, python3 -I plugin/tests/run.py test_builder_mark, python3 -I plugin/tests/run.py test_lanes]
changes_asked_at: 2026-11-30T04:33:07Z
verified: strong
builder_returned: 2026-11-30T04:52:44Z
returned_tip: 5ff90f9a3d3599ccdb565e18d0f63e2f39d6366a
pilot_reason: 
lane_stop: merged 2026-11-30T05:50:10Z
---
# A brief's builder: stamp from days ago with no lane and no live agent makes brief…
## Raw request
> A brief's builder: stamp from days ago with no lane and no live agent makes brief --ready skip the task forever as 'already briefed' (T-5733, T-5732, T-5864, T-5865 stamped 2026-11-22, never launched); expire a stamp with no lane after one land cycle
## Interpretation
Reading 1 (taken): brief_ready's not_ready returns 'already briefed' whenever meta builder is set, so a stamp left by a builder that never started a lane (no lane, no live builder, days old) blocks the task from every brief forever; such a stamp must expire. Reading 2 (ruled out): clear builder stamps in a sweep: a second writer and a race with a real launch.
## Assumptions (confidence)
## Acceptance criteria
- [x] A brief whose builder stamp is older than the stale window with no lane is briefable again (not_ready gives no 'already briefed'); a fresh stamp still is 'already briefed' — verify with `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp`
## Non-goals
## Approach (options → choice → why)
1. In not_ready, a builder stamp older than FM_BRIEF_STALE_H (default 6 h) with no lane and no builder_returned-after-it is stale: not 'already briefed'; brief overwrites it: likely outcome: tasks unblock on the next brief, no sweep. 2. A sweep in sampo next clearing stamps: fails if: races a launch in flight. 3. Make lane brief --force: fails if: the lead has to notice each one. Choice 1 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/redfirst.py, plugin/agents/fm-builder.md; past FIXes T-4826, T-5471, T-6548, T-6559, T-6896.
## Execution prompt
## Steps
1. [x] Red test class StaleBuilderStamp in plugin/tests/test_lanes.py: a brief with meta builder stamped 2 days ago and no lane is not refused as already briefed; one stamped now is
2. [x] Change the 'already briefed' branch in lanes.py (~4981, brief_ready/not_ready) to skip stale stamps (age from the stamp's timestamp; unreadable stamp = stale only if no lane); env override FM_BRIEF_STALE_H
## Resume here
## Docs impact
none: internal brief selection; no user-facing doc describes the 'already briefed' skip
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T22:54:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T22:55:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T22:55:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T23:17:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T23:18:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · run.py: no test matches test_lanes with -k StaleBuilderStamp [ran] [world c30dcdb9a4] (2026-11-26T23:19:18Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 1.8 s) / OK [ran] [tree cb7ee0d00356] [world c30dcdb9a4] (2026-11-26T23:20:51Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 1.8 s) / OK [ran] [tree cb7ee0d00356] [world c30dcdb9a4] [rewound] (2026-11-26T23:20:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 2.0 s) / OK [ran] [tree 98935f1ae36f] [world c30dcdb9a4] (2026-11-26T23:22:02Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 2.0 s) / OK [ran] [tree 98935f1ae36f] [world c30dcdb9a4] [rewound] (2026-11-26T23:22:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 98935f1ae36f] (2026-11-26T23:23:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 4 tests in 7.3s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 6.6 s) / OK [ran] [tree a234f2e4d43a] [world c30dcdb9a4] (2026-11-26T23:30:21Z)
- `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · Ran 4 tests in 8.4s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 6.6 s) / FAILED (1 classes: test_lanes.StaleBuilderStamp) (start tree + this task's tests) [ran] [tree a234f2e4d43a] [world c30dcdb9a4] (2026-11-26T23:30:37Z)
- `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 2.2 s) / OK [ran] [tree a234f2e4d43a] [world c30dcdb9a4] (2026-11-26T23:30:37Z)
- (audit intent) `lane pilot review round 1, round-2 report read, StaleBuilderStamp re-run by the lead` → the land-cycle finding is fixed: a no-lane stamp expires after a land past a 30 min grace or the 6 h window; 4 tests OK, proved red to green [tree a234f2e4d43a] (2026-11-26T23:33:08Z)
- (audit adversary) `lane pilot adversary lens, round-2 fix report` → one residual: a builder that never focuses past 30 min with a land since can be re-briefed while running; not fixed here, captured as T-7008; stamps are overwritten, never swept, so no race with a launch [tree a234f2e4d43a] (2026-11-26T23:33:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a234f2e4d43a] (2026-11-26T23:34:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 35ff7052c2a8] (2026-11-26T23:36:37Z)
- (audit intent) `fm audit run (findings deferred to T-7012)` → ok [tree 35ff7052c2a8] (2026-11-26T23:36:38Z)
- (audit adversary) `fm audit run (findings deferred to T-7012)` → ok [tree 35ff7052c2a8] (2026-11-26T23:36:39Z)
- `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → ✗ exit 1 · Ran 5 tests in 7.4s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 1s; cpu 6.9 s) / FAILED (1 classes: test_lanes.StaleBuilderStamp) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:40Z)
- `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.3s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 2.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 2.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:48Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 2.9 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:34:53Z)
- (audit intent) `read the merged lanes.py diff (_stale_stamp, LAND_GRACE_S, the not_ready branch in brief_ready) against the AC: a days-old no-lane stamp is briefable, a fresh one still reads 'already briefed', window from FM_BRIEF_STALE_H with the 6 h default` → pass: the stale rule matches the AC; a live builder process and a relaunched lane keep the stamp; the stamp is overwritten by the next brief, never swept [tree 1a93bd215ca8] (2026-11-29T02:35:00Z)
- (audit edge) `read the StaleBuilderStamp tests and _stale_stamp's branches: zero or negative or unparsable window falls back to 6 h; an unreadable stamp counts stale only with no live builder; a land after the stamp expires it only after the 30 min grace` → pass: each branch has an assertion in StaleBuilderStamp; residual (a builder that never focuses past the grace while a land ran) is the captured T-7008, not a defect of this merge [tree 1a93bd215ca8] (2026-11-29T02:35:01Z)
- (step 1) `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.6s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.0 s) / OK [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:30:32Z)
- (step 2) `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.8s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.0 s) / OK [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:30:37Z)
- `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 13.9s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 8.4 s) / OK (start tree + this task's tests) [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:31:30Z)
- `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.1 s) / OK [ran] [tree 0608cf726c1f] [world c30dcdb9a4] (2026-11-30T04:31:30Z)
- (step 1) `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 3s; cpu 3.1 s) / OK [ran] [tree 11974bf9814b] [world c30dcdb9a4] (2026-11-30T04:33:45Z)
- (step 2) `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 4.0s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.1 s) / OK [ran] [tree 11974bf9814b] [world c30dcdb9a4] (2026-11-30T04:33:50Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.0 s) / OK [ran] [tree 11974bf9814b] [world c30dcdb9a4] (2026-11-30T04:34:21Z)
- `python3 -I plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T04:33:50Z [ran] [tree 11974bf9814b] [world c30dcdb9a4] (2026-11-30T04:34:21Z)
- (audit intent) `sampo:fm-reviewer pass (intent, adversary, edge) on the task diff; MEDIUM (live builder exemption) decided and recorded; LOW docstring fixed; other LOWs captured as T-8578; red->green shown by reverting lanes.py to the pre-change base (tests fail), restored` → ok after decision: the live-builder exemption is the title's 'no live agent' and is recorded as a decision; the no-lane stale stamp is briefable (test) [tree 11974bf9814b] (2026-11-30T04:34:21Z)
- (audit adversary) `sampo:fm-reviewer pass (intent, adversary, edge) on the task diff; MEDIUM (live builder exemption) decided and recorded; LOW docstring fixed; other LOWs captured as T-8578; red->green shown by reverting lanes.py to the pre-change base (tests fail), restored` → ok: reviewer found no destructive sink; PID reuse is bounded by the proc start time (bus.py) [tree 11974bf9814b] (2026-11-30T04:34:21Z)
- (audit edge) `sampo:fm-reviewer pass (intent, adversary, edge) on the task diff; MEDIUM (live builder exemption) decided and recorded; LOW docstring fixed; other LOWs captured as T-8578; red->green shown by reverting lanes.py to the pre-change base (tests fail), restored` → ok for the criteria; LOW: unparsable live stamp docstring fixed; future-dated stamp, FM_BRIEF_STALE_H env warning and in-flight launch duration captured as T-8578 [tree 11974bf9814b] (2026-11-30T04:34:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StaleBuilderStamp` → exit 0 · Ran 5 tests in 5.4s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 2s; cpu 3.0 s) / OK [ran] [tree 2b49b99154daf31fd14ad244cd85a04b4c2bb213] [world c30dcdb9a4] (2026-11-30T04:52:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2b49b99154da] (2026-11-30T04:54:46Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2b49b99154da] (2026-11-30T04:54:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2b49b99154da] (2026-11-30T04:54:47Z)
## Log
- 2026-11-26T22:48:33Z created
- 2026-11-26T23:19:11Z set priority=urgent
- 2026-11-26T23:19:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6977.builder.md
- 2026-11-26T23:20:13Z focused
- 2026-11-26T23:20:13Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:20:25Z focused
- 2026-11-26T23:24:49Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session made no commit (it changed nothing): I made no edits. Every Edit on this task's files was refused by a lease held by task T-6977 in another session (e43fecc5), and I have no shell to message that session or drop the lease.Reasons t
- 2026-11-26T23:28:02Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a91caf53938ecc194 removed, work kept on worktree-agent-a91caf53938ecc194 (forced: builder returned (SubagentStop notification); in-process builders share the lead pid, the T-6982 bug)
- 2026-11-26T23:28:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6977.builder.md
- 2026-11-26T23:28:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a904a4be7e549a13d: its start point is now this checkout's (was c2f5b62c1); work done in the other is not in this diff
- 2026-11-26T23:28:32Z focused
- 2026-11-26T23:28:39Z focused
- 2026-11-27T00:41:32Z merged worktree-agent-a904a4be7e549a13d in merge train
- 2026-11-27T04:39:16Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 2a4fe7fa0de1
- 2026-11-27T05:43:11Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 31b3c9fece16
- 2026-11-27T06:37:45Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 019eb241dec9
- 2026-11-27T08:04:12Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 0ff814682343
- 2026-11-27T09:31:15Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 6954aeac344c
- 2026-11-27T12:19:22Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea e4ef49da996b
- 2026-11-27T17:46:44Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 0f8355a7f083
- 2026-11-28T00:27:01Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 2d66108e6db0
- 2026-11-28T06:56:06Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea 3262ed9f5800
- 2026-11-28T13:16:32Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea4 d47c19a5c16c
- 2026-11-28T14:17:10Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea4 33d5ad23c5d6
- 2026-11-28T16:49:25Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea4 f154969c294f
- 2026-11-28T17:55:35Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea4 3cab5188a4ed
- 2026-11-28T22:01:15Z land: close refused: T-6977 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 8f8c7a4dd16c b6479d3ea4 5c08a89e8aef
- 2026-11-29T00:16:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a904a4be7e549a13d
- 2026-11-29T02:35:05Z lesson: a marker written before a launch needs an expiry a process can check; an 'already X' skip with no age limit blocks the work for good when the launch never happens
- 2026-11-29T02:35:06Z scope: the task's scope list is empty (plan0_scope was empty); the merged edits are the brief-readiness skip in plugin/lib/sampo/lanes.py and its StaleBuilderStamp tests in plugin/tests/test_lanes.py, the code the AC names
- 2026-11-29T10:34:00Z planning pass: scope plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py, plugin/tests/test_builder_mark.py
- 2026-11-30T04:26:55Z lane: ~/.claude/foreman.lanes/T-6977 on foreman/T-6977
- 2026-11-30T04:26:56Z focused
- 2026-11-30T04:27:06Z rewind: the working files (tree 0608cf726c1f) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-30T04:34:07Z follow-ups settled: f-91d9d521 captured T-8578
- 2026-11-30T04:34:41Z done
- 2026-11-30T04:34:52Z committed 5ff90f9a3d (2 files)
- 2026-11-30T04:52:44Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T05:50:10Z merged foreman/T-6977 in merge train
- 2026-11-30T19:23:33Z lane removed: ~/.claude/foreman.lanes/T-6977
## Follow-ups captured
- [captured T-8578] FIX: FIX: a brief's stale builder stamp: refuse a future-dated stamp as stale (lanes.py _stale_stamp: negative age stays fresh up to 3 days, also _builder_returned); warn on stderr when FM_BRIEF_STALE_H is unparsable (3h silently falls back to … (f-91d9d521 folded) — whole text: audits/T-6977.finding-91d9d521.md
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-3995 [FIX S, done, 2 steps] FIX: briefs stamped for a builder that never started count as working builders forever: T-3290, T-3291 and T-3292 (planned, no lane, stampe…
- decision 2026-11-22: Hold T-5501 (agent rename) unaccepted until the land queue drains, then land it alone and restart sessions
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: A brief whose builder stamp is old with no lane and no live builder is briefed again, instead of being skipped as 'already briefed' forever (T-6977).
TITLE: Stale builder stamps expire, so a launch that never happened stops blocking its brief (T-6977)
LESSON: A marker written before a launch must carry an expiry that a process can check, and a liveness test; any 'already X' skip with no age limit blocks the work for good when its launch never happens.
NUMBERS: the request's count: T-5733, T-5732, T-5864 and T-5865 stamped 2026-11-22 and never launched → not re-measured in this hand close; StaleBuilderStamp: 1 class red on the start tree → 5 tests OK on the current tree (3.2 s).
DOCS: none: FM_BRIEF_STALE_H is read in lanes.py's _stale_stamp only; no doc names it or the 'already briefed' skip (grep of docs and plugin markdown).
WHY-NOT-CAUGHT: no test covered a builder stamp that outlived its launch; brief_ready's skip was tested only for a fresh stamp, so the permanent block showed only on the live queue. StaleBuilderStamp now asserts both sides and the window default.
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py, plugin/tests/test_builder_mark.py; re-ground the plan against them before editing
## Measurements
the request's count: T-5733, T-5732, T-5864 and T-5865 stamped 2026-11-22 and never launched → not re-measured in this hand close; StaleBuilderStamp: 1 class red on the start tree → 5 tests OK on the current tree (3.2 s).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no test covered a builder stamp that outlived its launch: brief_ready's skip was tested only for a fresh stamp; StaleBuilderStamp now asserts both sides and the window default
## Lessons
- A stamp that records a launch needs an expiry, and its test must pin both sides (a stale stamp briefable, a fresh one blocked); otherwise the permanent block only shows on the live queue
## Files touched
- plugin/lib/sampo/lanes.py
