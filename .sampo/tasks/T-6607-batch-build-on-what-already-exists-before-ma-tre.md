---
id: T-6607
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/commands/build.md, plugin/agents/fm-builder.md, BUILD_PROMPT.md, plugin/tests/test_builder.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:30Z
updated: 2026-11-29T02:35:45Z
asked: derived
batch: [T-3052, T-3315, T-3491, T-4937, T-5563, T-5727, T-6208, T-6476]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_builder.py -q, python3 -m pytest plugin/tests/test_callcards.py -q]
base: c35970a19f252578736568347c958934f043e1ed
base_tree: 47fdd1e3dfb5e767ccfadb12546f037efd0e54a4
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T22:14:59Z
plan0_scope: [plugin/commands/build.md, plugin/agents/fm-builder.md, BUILD_PROMPT.md, plugin/tests/test_builder.py]
base_note: Calibration: this plan states Choice 60% where FEATURE M closes (908) held on the first finish 96% of the time: 36 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: a3c3557e2b20
pilot_tip: 509a03909d1fa76c69123a66ad662d19738f4bd0
pilot_code: a7a5d43c8df2
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T02:32:20Z
changes_asked_tree: a3c3557e2b20
pilot_reason: 
pilot_for: tip:509a03909d1fa76c69123a66ad662d19738f4bd0
pilot_done_at: 2026-11-28T02:08:58Z
pilot_exc_tip: 509a03909d1fa76c69123a66ad662d19738f4bd0
pilot_exc_tries: 3
pilot_done_for: tip:509a03909d1fa76c69123a66ad662d19738f4bd0
pilot_done_tip: 509a03909d1fa76c69123a66ad662d19738f4bd0
pilot_outcome: accepted
deferred_to: T-7657
deferred_tree: a3c3557e2b20
reviewed_tip: 509a03909d1fa76c69123a66ad662d19738f4bd0
ptier: normal
ptier_why: agent-driving prose: plugin/skills/debug-test/SKILL.md, plugin/skills/next/SKILL.md
accepted_tip: 509a03909d1fa76c69123a66ad662d19738f4bd0
accepted_at: 1795860650.1
lane_stop: merged 2026-11-28T10:22:22Z
---
# Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
## Raw request
> T-3052: and keep like building on built things going forward, for example if new things change how you behave, like coming up with ideas/more thoughts and such better, add that to the genesis of genesis, an infinite loop, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3315: And also for this project specifically, why are you not able to recognize/come up with improvements to the framework? for example, there's only 26 tower ideas, but how come there's not more than that? what about the ability to recognize (hmm, we might want more than this), for example, in all aspects of it, like fully self aware, and again, not specific to Sampo
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3491: ok but why cant you create the ability for you to come up with new ideas on ideas and keep recursively improving yourself? like why do I need to even say anything
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4937: continue, feel free to use as many subagents as you want to max out ussage for today (it resets at 1:00 AM wednesday this week) I want you to max it out while still keeping the kith session in mind, etc. then once it resets calm down a little bit, and make sure kith doesnt ask me any questions or anything, I approve all of it, I still want kith to finish everything, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5563: and actually, remove the usage limit until wednesday, just keep improving performance and cost, effeciency, etc. etc. here, and remove the limit on kith as well, use as many subagents as needed, but I want to make sure kith gets everything done as well, before usage runs out, so keep doing the improvements, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5727: And also fixing stuff like that that costs extra turns, where you just failed a command, and keep having to create scripts that waste context and time, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6208: you can finish more cost/performance tasks on top of everything, again, reducing turns, context, cost, etc. but we do want to make sure no task that gets opened is unfinished before the usage is cut off, otherwise stuff will get stuck mid flight, so just be careful of that
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6476: So can you do the runner fixes/improvements yourself, again, if stuff like this keeps happening, keep watching it to make sure it doesnt, and fix any bottlenecks
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3052, T-3315, T-3491, T-4937, T-5563, T-5727, T-6208, T-6476 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6607. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3052: Build on what already exists. Before making anything new, find the existing code, tools,… works — verify with `pytest -q -k 'T_3052 or build_on_existing'`
- [ ] T-3315: Treat the framework itself (its catalogs, checklists, rule sets, stages, and measures)… works — verify with `pytest -q -k 'T_3315 or framework_catalog_review'`
- [ ] T-3491: After finishing a task, don't wait for the next prompt. Review the result for gaps,… works — verify with `pytest -q -k 'T_3491 or post_task_review'`
- [ ] T-4937: Continue the current kith work from where it stands now, without waiting for further… works — verify with `pytest -q -k 'T_4937 or kith_continue'`
- [ ] T-5563: **Lift the usage cap until Wednesday (2026-11-25, end of day).** In this project and in… works — verify with `pytest -q -k 'T_5563 or usage_cap_lifted'`
- [ ] T-5727: When a command fails or a workflow keeps costing extra turns, find the root cause (wrong… works — verify with `pytest -q -k 'T_5727 or root_cause_on_failure'`
- [ ] T-6208: Keep taking on further cost and performance work across the whole harness, stacked on… works — verify with `pytest -q -k 'T_6208 or cost_perf_stack'`
- [ ] T-6476: Take ownership of the runner (the Sampo harness's job/test/task execution component)… works — verify with `pytest -q -k 'T_6476 or runner_ownership'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build on the existing framework catalogs, checklists, runner and usage-limit settings, and add the self-review and steer rules to them. fails if: lifting the usage limit lets kith run past the budget before the review step can stop it. 2. do less: change only the usage-limit settings (T-5563, T-4937) and leave the self-improvement members for later. likely outcome: the idea-generation and root-cause members stay open. 3. write a new self-improvement framework alongside the existing one. likely outcome: two catalogs that drift apart and a second place to maintain rules. Choice 1 (60%): the catalogs and runner already exist, so extending them is the cheapest path. Confidence is moderate because the usage-limit change needs a measured check before it can be called done.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_accept_shape.py; past FIXes T-5475.
## Execution prompt
## Steps
1. [x] T-3052: Build on what already exists. Before making anything new, find the existing code, tools,…
2. [x] T-3315: Treat the framework itself (its catalogs, checklists, rule sets, stages, and measures)…
3. [x] T-3491: After finishing a task, don't wait for the next prompt. Review the result for gaps,…
4. [x] T-4937: Continue the current kith work from where it stands now, without waiting for further…
5. [x] T-5563: **Lift the usage cap until Wednesday (2026-11-25, end of day).** In this project and in…
6. [x] T-5727: When a command fails or a workflow keeps costing extra turns, find the root cause (wrong…
7. [x] T-6208: Keep taking on further cost and performance work across the whole harness, stacked on…
8. [x] T-6476: Take ownership of the runner (the Sampo harness's job/test/task execution component)…
## Resume here
<!-- auto -->
- 2026-11-27T22:22:54Z steps 8/8 done
- git: foreman/T-6607; 5 uncommitted: plugin/skills/debug-test/SKILL.md, plugin/skills/next/SKILL.md, plugin/templates/genesis.md, plugin/templates/standing-intent.md, plugin/tests/test_standing_steers.py
- touched since last checkpoint: plugin/rules/sampo.md, plugin/templates/genesis.md, plugin/skills/next/SKILL.md, plugin/skills/debug-test/SKILL.md, plugin/templates/standing-intent.md, plugin/tests/test_standing_steers.py
## Docs impact
updated in the merge: plugin/templates/genesis.md and plugin/templates/standing-intent.md (the rules themselves), plugin/skills/next/SKILL.md and plugin/skills/debug-test/SKILL.md (the procedures they name); plugin/tests/test_genesis.py renumbered for item 10
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_standing_steers -k T_3052` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 1.2 s) / OK [ran] [tree 969549e1a666] [world c30dcdb9a4] (2026-11-27T22:19:28Z)
- (step 2) `python3 plugin/tests/run.py test_standing_steers -k T_3315` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 1.2 s) / OK [ran] [tree 969549e1a666] [world c30dcdb9a4] (2026-11-27T22:19:32Z)
- (step 3) `python3 plugin/tests/run.py test_standing_steers -k T_3491` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 1.2 s) / OK [ran] [tree 969549e1a666] [world c30dcdb9a4] (2026-11-27T22:19:35Z)
- (step 6) `python3 plugin/tests/run.py test_standing_steers -k T_5727` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 1.2 s) / OK [ran] [tree 969549e1a666] [world c30dcdb9a4] (2026-11-27T22:19:37Z)
- (step 7) `not runnable: T-6208 has no single done state for a check to pin (open-ended cost and perf work across the harness)` → blocked, not verified; split into concrete cost/perf tasks (logged 2026-11-27) [tree 969549e1a666] (2026-11-27T22:20:52Z)
- (step 4) `not runnable: kith stays held (decision 2026-11-22); not restarted under this batch` → blocked, not verified [tree 969549e1a666] (2026-11-27T22:20:54Z)
- (step 5) `not runnable: the usage-cap window ended 2026-11-25 end of day` → blocked, not verified [tree 969549e1a666] (2026-11-27T22:20:55Z)
- (step 8) `not runnable: T-6476 (runner ownership) has no single done state for a check to pin` → blocked, not verified; split into concrete tasks [tree 969549e1a666] (2026-11-27T22:20:55Z)
- (step 3) `python3 plugin/tests/run.py test_standing_steers -k T_3491` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 0.9 s) / OK [ran] [tree 95a98dbfdd30] [world c30dcdb9a4] (2026-11-27T22:23:58Z)
- (step 6) `python3 plugin/tests/run.py test_standing_steers -k T_5727` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: StandingSteers 0s; cpu 1.0 s) / OK [ran] [tree 95a98dbfdd30] [world c30dcdb9a4] (2026-11-27T22:23:59Z)
- (audit intent) `fm-reviewer pass on audit brief` → 2 MEDIUM: T-3052/T-3315/T-3491/T-5727 are rule text with text checks, no behaviour; AC4-8 (kith, usage cap, cost/perf, runner) not in the diff, blocked with reasons [tree a3c3557e2b20] (2026-11-27T22:29:23Z)
- (audit adversary) `fm-reviewer pass on audit brief` → ok: diff adds prose only; destructive sinks cleared (louhi.py, moonscale.py, rune.py guards) [tree a3c3557e2b20] (2026-11-27T22:29:23Z)
- (audit edge) `fm-reviewer pass on audit brief` → 1 MEDIUM: gen-2..4 seeds hold the old item 9; genesis drift lists new items as carry-forward notes; seeds are historical snapshots, not re-seeded here [tree a3c3557e2b20] (2026-11-27T22:29:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a3c3557e2b20] (2026-11-28T02:36:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a3c3557e2b20] (2026-11-28T10:10:46Z)
- (audit intent) `fm audit run (findings deferred to T-7657)` → ok [tree a3c3557e2b20] (2026-11-28T10:10:46Z)
- (audit adversary) `fm audit run (findings deferred to T-7657)` → ok [tree a3c3557e2b20] (2026-11-28T10:10:47Z)
- (audit intent) `read the merged diff 6010352ce5 (six files): genesis.md gets the build-on-existing and framework-self-review MUSTs, standing-intent.md item 9, the next and debug-test skills get the review-for-gaps and root-cause lines; each steer with a text rule has a check in test_standing_steers` → pass: steers 1, 2, 3 and 6 are delivered as rule text with checks; steers 4, 5, 7 and 8 have no checkable rule and stay blocked with reasons, as the task records [tree 1a93bd215ca8] (2026-11-29T02:35:37Z)
- (audit edge) `the renumbered standing item 10 is pinned in test_genesis; the gen-1..4 seeds under .sampo/research/genesis are historical snapshots and keep the old item 9, so the new rules reach a generation only through the live template (a known medium, already deferred to T-7657)` → pass: no edge break in the live template; the snapshot drift is the deferred T-7657 item [tree 1a93bd215ca8] (2026-11-29T02:35:38Z)
- (audit maintainer) `read the rule text in genesis.md, standing-intent.md and the two skills: each new line is one sentence that names its steer's task id, and test_standing_steers reads each rule where it lives so an edit that drops it turns its check red; test_genesis 110 tests OK after the renumber` → pass: the rule text and its checks are kept together; no drift beyond T-7657 [tree 1a93bd215ca8] (2026-11-29T02:35:39Z)
## Log
- 2026-11-26T01:49:30Z created
- 2026-11-27T14:16:56Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:17:05Z planning pass: scope plugin/commands/build.md, plugin/agents/fm-builder.md, BUILD_PROMPT.md, plugin/tests/test_builder.py
- 2026-11-27T22:14:57Z lane: ~/.claude/foreman.lanes/T-6607 on foreman/T-6607
- 2026-11-27T22:14:59Z focused
- 2026-11-27T22:14:59Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T22:15:13Z focused
- 2026-11-27T22:16:49Z scope: the standing steers' rules live in plugin/templates/genesis.md, plugin/templates/standing-intent.md and plugin/rules/sampo.md (genesis of genesis; rules every session reads); their checks in plugin/tests/test_standing_steers.py
- 2026-11-27T22:20:06Z step 4 T-4937 blocked: kith stays held (decision 2026-11-22, kith-held-until-fixes); not restarted under this batch
- 2026-11-27T22:20:07Z step 5 T-5563 blocked: its window ended 2026-11-25 end of day; nothing left to lift
- 2026-11-27T22:20:07Z step 7 T-6208 blocked: open-ended, no single done state; needs split into concrete cost/perf tasks
- 2026-11-27T22:20:08Z step 8 T-6476 blocked: open-ended runner ownership; needs split into concrete tasks
- 2026-11-27T22:20:08Z pytest is not installed here: the criteria's verify commands run as python3 plugin/tests/run.py test_standing_steers -k <ID> (the project's own runner)
- 2026-11-27T22:23:56Z scope: plugin/skills/next/SKILL.md and plugin/skills/debug-test/SKILL.md, one sentence each: the T-3491 and T-5727 rules moved out of always-on rules/sampo.md, which sits at its size cap (test_rules_headroom)
- 2026-11-27T22:25:54Z scope: plugin/tests/test_genesis.py, one assertion: the standing-intent item that ends the list is now 10 (T-6607 added item 9, Build on what exists)
- 2026-11-27T22:29:37Z blocked: Done: 1 (genesis MUST build on what exists), 2 (genesis MUST framework reviews itself), 3 (next skill: review each finished task for gaps, bounded by the queue), 6 (debug-test skill: a failed command gets its root cause). Not done: 4 kith held per the 2026-11-22 decision (kith-held-until-fixes), nothing auto-restarts it; 5 usage cap window ended 2026-11-25 end of day, nothing left to lift; 7 cost and perf work is open-ended, needs splitting into concrete tasks; 8 runner ownership is open-ended, needs splitting into concrete tasks. The verify lines for 4, 5, 7, 8 select no tests, so the task cannot close as done.
- 2026-11-27T23:58:41Z lane pilot: reviewed at 509a03909d1f, changes needed: waiting for the builder's next commit
- 2026-11-28T00:55:50Z lane pilot: reviewed at 509a03909d1f, changes needed: waiting for the builder's next commit
- 2026-11-28T02:08:58Z lane pilot: reviewed at 509a03909d1f, changes needed: waiting for the builder's next commit
- 2026-11-28T10:22:22Z merged foreman/T-6607 in merge train
- 2026-11-29T00:16:16Z lane removed: ~/.claude/foreman.lanes/T-6607
- 2026-11-29T02:35:44Z scope: the merged edits to plugin/skills/next/SKILL.md, plugin/skills/debug-test/SKILL.md, plugin/templates/genesis.md, plugin/templates/standing-intent.md, plugin/tests/test_genesis.py and plugin/tests/test_standing_steers.py are the rule text the batch's steers name; the scope globs cover only the build command, the builder agent, BUILD_PROMPT and test_builder
- 2026-11-29T02:35:45Z lesson: a standing rule holds only when a check reads its text where it lives; an edit that drops the rule turns the check red
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6655 [FEATURE L, planned, 15 steps] Batch: Keep using the small local models on re…; FEATURE: (user 2026-11-11, verbatim) 'I…; Before planning, read every …
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/agents/fm-builder.md, plugin/tests/test_builder.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Sampo's genesis and standing rules now say to build on existing code and to review its own framework, and the next and debug-test skills review a finished task's gaps and find the root cause of a failed command (T-6607).
TITLE: Batch: standing rules to build on existing work, self-review and root-cause failures
LESSON: A standing rule holds only when a check reads its text where it lives; an edit that drops the rule turns the check red.
NUMBERS: none: the batch adds rule text and checks, so no metric applies
DOCS: plugin/templates/genesis.md and plugin/templates/standing-intent.md (rule text, updated in the merge); plugin/skills/next/SKILL.md and plugin/skills/debug-test/SKILL.md
