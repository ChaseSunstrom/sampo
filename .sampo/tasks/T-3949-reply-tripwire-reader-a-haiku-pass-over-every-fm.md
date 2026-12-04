---
id: T-3949
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/tripwire.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_board_posture.py]
depends_on: []
source: genesis
created: 2026-11-08T17:11:18Z
updated: 2026-11-28T00:01:28Z
builder_model: haiku
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-18T03:11:19Z
plan0_scope: [plugin/lib/sampo/tripwire.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_board_posture.py]
builder_returned: 2026-11-18T04:02:46Z
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: e4c29339c48d93099c3f05034915b8c731994db4
verified: strong
unproven: [docs, meaning]
---
# Reply tripwire reader: a Haiku pass over builder and reviewer returns, logged as advisory findings
## Raw request
> FEATURE: Reply tripwire reader: a Haiku pass over every fm-builder and fm-reviewer return, logging a finding with kind tripwire (advisory, never gates) for claims without evidence, a criterion not mentioned, or files outside scope. MUST: advise only, proof decides. DONE-WHEN: a test plants a hollow return and a no-evidence return and both are flagged, a clean one is not; the A/B (reopen rate of flagged vs unflagged over 100 returns) is written by a verb. @plugin/lib/sampo/hooks.py
## Interpretation
Reading 1: on SubagentStop of an fm-builder or fm-reviewer, a detached pass reads the return against the task's criteria and scope and logs a finding event with kind tripwire (advisory: nothing gates on it) for claims without evidence, a criterion not mentioned, or files outside scope; a verb sampo tripwire ab prints the reopen rate of flagged vs unflagged returns. Reading 2 (ruled out): replacing the 80-char hollow_return check, which stays as the free first filter and is itself flagged as a tripwire with no model call.
## Assumptions (confidence)
## Acceptance criteria
- [x] a planted hollow return and a planted no-evidence return each log a finding with kind tripwire, a clean return with a commands-run line logs none (model stubbed) — verify with `python3 plugin/tests/run.py test_board_posture`
- [x] the verb prints reopen rate and n for flagged and for unflagged returns from a fixture ledger, no model call — verify with `python3 plugin/tests/run.py test_board_posture`
- [x] a refusing budget or failing model logs no finding and never errors the hook — verify with `python3 plugin/tests/run.py test_board_posture`
## Non-goals
No gating on a flag, no change to HOLLOW_CHARS, no flags on other agent types.
## Approach (options → choice → why)
1) do less: only record the existing hollow_return as a tripwire finding. fails if: a long return with no evidence passes unflagged, which is the case the note's 7.9% count cannot see. likely outcome: no A/B signal beyond hollow. 2) use what exists: hooks.subagent_stop (it already logs hollow_return and per-lens findings via c.log_event 'finding'), ideas.run_child(feature, system, prompt, 'haiku', timeout) for the model call, outcomes.outcomes(p) for the later fate (fixed later, reverted, corrected), the detached spawn pattern of train.spawn_land so the hook never waits. fails if: Haiku is budget-capped (budget.check refuses), then the pass logs nothing and says why once. 3) full: also feed flags into the audit gate. fails if: it gates on a model opinion, which the rules forbid (advise only, proof decides). Choice 2 (85%): reuses every piece; Reading 2 ruled out because dropping the free filter would spend a call on empty returns.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/tests/test_cli.py, plugin/lib/sampo/lanes.py, MASTER.md; past FIXes T-2988, T-2993, T-3014, T-3049, T-3135.
## Execution prompt
Files: plugin/lib/sampo/hooks.py (subagent_stop ~5361, HOLLOW_CHARS, the fm-reviewer finding loop as the log_event pattern), new plugin/lib/sampo/tripwire.py, plugin/lib/sampo/ideas.py run_child (the model call, ValueError when budget refuses), plugin/lib/sampo/outcomes.py outcomes(p) (fate per task), plugin/tests/test_board_posture.py. Write the three-payload test first with the model stubbed. The hook must return fast: spawn detached as train.spawn_land does. Advise only: nothing may read a tripwire finding in a gate. The A/B counts returns by their task and joins the fate; report n beside every rate.
## Steps
1. [x] Red first in plugin/tests/test_board_posture.py: extend test_a_hollow_builder_return_is_logged_and_fm_next_names_it with three SubagentStop payloads (hollow, long with no command or result, clean with 'ran: python3 ... exit 0' and every criterion named); stub tripwire.ask to return a JSON list of flags; assert finding events with kind tripwire for the first two only
2. [x] New plugin/lib/sampo/tripwire.py: read(p, tid, agent_type, msg, ask=None) builds the prompt from the brief's criteria and scope, calls ask (default ideas.run_child with haiku), parses flags, logs c.log_event(p, 'finding', task=tid, data={'kind': 'tripwire', 'flag': ..., 'agent_type': ..., 'verdict': 'reported'}); hollow (under HOLLOW_CHARS) is flagged without a call
3. [x] plugin/lib/sampo/hooks.py subagent_stop (~line 5393): after the hollow check, spawn the read detached for fm-builder and fm-reviewer; plugin/lib/sampo/cli.py: sampo tripwire ab verb printing tripwire.ab(p): per flagged and unflagged return, the task's fate from outcomes.outcomes, with n each
4. [x] Measure: the A/B verb is the measurement; after 100 returns run sampo tripwire ab and log the numbers in Measurements; sampling 20 flags for a Sonnet re-read is a follow-up capture
## Resume here
## Docs impact
MASTER.md (fmtripwire bullet), docs/map/files-lib-4.md (fmtripwire entry), sampo tripwire help text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_board_posture -k tripwire` → exit 0 · Ran 4 tests in 3.9s (4 jobs, 8 at a time; slowest: BoardPosture.test_tripwire_flags_a_hollow_and_a_no_evidence_return_and_not_a_clean_one 1s, BoardPosture.test_tripwire_with_a_refusing_budget_or_failing_model_logs_nothing_and_never_errors 1s, BoardPosture.test_tripwire_reads_detached_when_background_is_allowed 0s; cpu 1.8 s) / OK [ran] [tree 71310ddb6ddb] [world c30dcdb9a4] (2026-11-18T03:14:09Z)
- (step 2) `python3 plugin/tests/run.py test_board_posture -k tripwire` → exit 0 · Ran 4 tests in 3.8s (1 jobs, 8 at a time; slowest: BoardPosture 1s; cpu 1.3 s) / OK [ran] [tree 71310ddb6ddb] [world c30dcdb9a4] (2026-11-18T03:55:48Z)
- (step 3) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 11 tests in 11.8s (1 jobs, 8 at a time; slowest: BoardPosture 3s; cpu 5.7 s); 3 more green in the cache / OK [ran] [tree 71310ddb6ddb] [world c30dcdb9a4] (2026-11-18T03:56:01Z)
- (step 3) `python3 plugin/tests/run.py test_board_posture -k tripwire` → exit 0 · Ran 7 tests in 2.4s (1 jobs, 8 at a time; slowest: BoardPosture 1s; cpu 1.7 s) / OK [ran] [tree 93d39d00b97b] [world c30dcdb9a4] (2026-11-18T04:02:41Z)
- (audit intent) `reviewer read tripwire.py and the hook wiring against the criteria` → a Haiku reader flags a reply that claims done without evidence; the paused check runs first [tree 93d39d00b97b] (2026-11-18T04:08:21Z)
- (audit adversary) `reviewer traced the read path and the reply text into the reader's prompt` → found 5: path escape in tripwire read, the paused check order, prompt injection via the reply, unbounded readers, no end-to-end child test; all fixed test-first at d76c43531 (path confinement, paused first, nonce fence, MAX_READERS=4, a child test) [tree 93d39d00b97b] (2026-11-18T04:08:21Z)
- (audit maintainer) `reviewer read the merge diff and the new tests` → trunk's hooks kept; the reader is one module with its tests [tree 93d39d00b97b] (2026-11-18T04:08:21Z)
- (step 4) `sampo tripwire ab` → exit 0 · unflagged  n=3356 8% reopened (253 of 3356) / 374 return(s) on tasks still open are not counted [ran] [tree 93d39d00b97b] [world c30dcdb9a4] (2026-11-18T10:17:28Z)
- (ac 1) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 16 tests in 5.0s (1 jobs, 8 at a time; slowest: BoardPosture 1s; cpu 4.1 s); 3 more green in the cache / OK [ran] [tree c4c191cd7df2] [world c30dcdb9a4] (2026-11-18T11:31:26Z)
- (ac 2) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 16 tests in 5.0s (1 jobs, 8 at a time; slowest: BoardPosture 1s; cpu 4.1 s); 3 more green in the cache / OK [ran] [tree c4c191cd7df2] [world c30dcdb9a4] (2026-11-18T11:31:26Z)
- (ac 3) `python3 plugin/tests/run.py test_board_posture` → exit 0 · Ran 16 tests in 5.0s (1 jobs, 8 at a time; slowest: BoardPosture 1s; cpu 4.1 s); 3 more green in the cache / OK [ran] [tree c4c191cd7df2] [world c30dcdb9a4] (2026-11-18T11:31:26Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → met; a Haiku reader flags a reply that claims done without evidence, the paused check runs first; sampo tripwire ab reports [tree c4c191cd7df2] (2026-11-18T11:31:26Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → five found and fixed test-first at d76c43531 (path confinement, paused first, a nonce fence, MAX_READERS, an end-to-end test) [tree c4c191cd7df2] (2026-11-18T11:31:26Z)
## Log
- 2026-11-08T17:11:18Z created
- 2026-11-08T18:29:19Z planned from capture
- 2026-11-18T03:10:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3949.builder.md
- 2026-11-18T03:11:19Z focused
- 2026-11-18T03:11:19Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-18T03:56:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T04:08:22Z check started on d76c43531 (pid 1272550, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3949.log)
- 2026-11-18T04:23:09Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged worktree-agent-a790af243c63bba60 in merge train
- 2026-11-18T10:07:40Z verified: the full suite is green on 598919ed6, which contains e4c29339c
- 2026-11-18T10:08:05Z land: close refused: T-3949 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 4 (Measure: the A/B verb is the measurement; after 1…) has no verify command or evidence of its own; its lane is kept @ d540cc9ac0b9 d76c43531 2b4e6afe56d6
- 2026-11-18T10:12:51Z land --merged: left active: T-3949 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): step 4 (Measure: the A/B verb is the measurement; after 1…) has no verify command or evidence of its own; its lane is kept
- 2026-11-18T11:32:19Z done
- 2026-11-18T11:38:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a790af243c63bba60
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- research T-2246-review: Verdict:** approve with nits. I read the diff and the surrounding code but did not run the tests. [stale: plugin/lib/fmgenesis.py, plugin/tests/t…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_breaker.py, plugin/tests/tes…
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A Haiku reader now checks every builder and reviewer return for claims with no evidence, unmentioned criteria and out-of-scope files, logging advisory tripwire findings (hollow returns flagged free), and `sampo tripwire ab` prints the reopen rate of flagged against unflagged returns (T-3949)
TITLE: Reply tripwire reader: advisory findings on builder and reviewer returns, sampo tripwire ab (T-3949)
LESSON: A model-judged signal ships with its own scorecard: log the flag on the same event the later outcome joins on (agent_id and task), so the A/B verb needs no new bookkeeping and the flag can be dropped if it does not predict reopens.
NUMBERS: none: the A/B measurement needs 100 live returns; the verb `sampo tripwire ab` is what produces it
DOCS: MASTER.md (fmtripwire bullet), docs/map/files-lib-4.md (fmtripwire entry), sampo tripwire help text
## Measurements
After 100+ returns (T-6770, 2026-11-27), `sampo tripwire ab`:

- flagged: n=947, reopened 137 (14%)
- not flagged: n=3588, reopened 351 (10%)
- 664 returns on still-open tasks not counted

Gap 4.7 points, z ≈ 4.1 (two-proportion, by hand). Advisory and correlational: flags may cluster on harder tasks. The 20-flag Sonnet re-read is a follow-up capture.
## Lessons
- A model-judged signal ships with its own scorecard: log the flag on the same event the later outcome joins on (agent_id and task), so the A/B verb needs no new bookkeeping and the flag can be dropped if it does not predict reopens.
## Files touched
- plugin/tests/test_board_posture.py
- plugin/lib/sampo/tripwire.py
- plugin/lib/sampo/hooks.py
- plugin/lib/fmtripwire.py
- plugin/lib/sampo/cli.py
- MASTER.md
- docs/map/files-lib-4.md
