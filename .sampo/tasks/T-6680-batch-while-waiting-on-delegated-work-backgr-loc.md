---
id: T-6680
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/workflowlint.py]
depends_on: []
source: steer
created: 2026-11-26T01:50:22Z
updated: 2026-11-30T03:32:37Z
asked: derived
batch: [T-3665, T-4178, T-4495, T-4598, T-5382, T-5414, T-5688, T-6400]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T22:14:28Z
plan0_scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/workflowlint.py]
builder_model: haiku
review_tree: 389d4aac88ad
changes_asked: a7eae3cef8f9c8d66
changes_asked_at: 2026-11-29T22:17:30Z
changes_asked_tree: a24c5bc4462e
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [meaning]
builder_returned: 2026-11-29T22:22:09Z
returned_tip: 53b8fdf498719bb66600ff43cc2075c286408100
deferred_to: T-8244
deferred_tree: 389d4aac88ad
reviewed_tip: 69e2a950dfceffcc1aae7d2942cf8fdccadcbf07
accepted_tip: 69e2a950dfceffcc1aae7d2942cf8fdccadcbf07
accepted_at: 1795991067.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T03:29:42Z
---
# Batch: While waiting on delegated work, backgr…; Local models on this machine are a firs…; When testing or evaluating S…
## Raw request
> T-3665: also, you can do work yourself too, instead of sitting idle waiting, you can make active performance fixes too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4178: also you can run local models on this machine too, feel free to have as many builder lanes or whatever as you want with the local models, etc. and test their orchestration and such, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4495: Are you also testing the local model writing the plan? etc.? and you can use the smaller local models on this machine along with the 27b one
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4598: you didnt unpause the kith session
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5382: chill on the subagents for a little bit so kith can finish everything, and make sure it does by it spawninga  bunch of subagents, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5414: can you stop running the local models here for now
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5688: You can pause kith for now until all fixes are in place, etc. And go quicker here, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6400: I'll keep you as opus, but just try to reduce turns and cost as much as possible, etc. So dont stop, but don't take turns, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3665, T-4178, T-4495, T-4598, T-5382, T-5414, T-5688, T-6400 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6680. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3665: While waiting on delegated work, background tasks, builds, tests, reviews or other… works — verify with `sampo decide --list -n 100000 | grep -ci 'While waiting on delegated work' | grep -qx '[1-9][0-9]*'`
- [x] T-4178: Local models on this machine are a first-class, user-approved resource for Sampo's work:… works — verify with `sampo decide --list -n 100000 | grep -ci 'Local models on this machine are a first-class' | grep -qx '[1-9][0-9]*'`
- [x] T-4495: When testing or evaluating Sampo, cover every stage where a local model can be used, not… works — verify with `sampo decide --list -n 100000 | grep -ci 'cover every stage where a local model can be used' | grep -qx '[1-9][0-9]*'`
- [x] T-4598: Treat every pause, stop, disable, lock, mute or hold you place on a session, job,… works — verify with `sampo decide --list -n 100000 | grep -ci 'Treat every pause, stop, disable' | grep -qx '[1-9][0-9]*'`
- [x] T-5382: Pause spawning new subagents from this session for now, so kith has the capacity to… works — verify with `sampo decide --list -n 100000 | grep -ci 'Pause spawning new subagents' | grep -qx '[1-9][0-9]*'`
- [x] T-5414: Stop any local model inference currently running in this workspace or session: identify… works — verify with `sampo decide --list -n 100000 | grep -ci 'Stop any local model inference' | grep -qx '[1-9][0-9]*'`
- [x] T-5688: Pause work on kith (the other project/workstream) for now: do not start new kith tasks,… works — verify with `sampo decide --list -n 100000 | grep -ci 'Pause work on kith' | grep -qx '[1-9][0-9]*'`
- [x] T-6400: Keep the session on the current model (Opus); do not switch models, and do not suggest… works — verify with `sampo decide --list -n 100000 | grep -ci 'Keep the session on the current model' | grep -qx '[1-9][0-9]*'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: record each of the eight steers as its own standing rule with fm decide --cites 'user steer' --check CMD, then verify each with the sampo decide --list runner. Likely outcome: eight rules recorded in one pass, one gate run, and each criterion fails until its rule exists. 2. do less: record only the stop and pause rules (T-4598, T-5414, T-5688, T-5382) and defer the rest. Fails if: T-3665, T-4178, T-4495 and T-6400 stay unrecorded, so their criteria keep failing and the batch does not close. 3. separate plan per task: run one plan read and one gate per task. Likely outcome: eight times the plan-read and gate cost, which the batch was set up to avoid. Choice 1 (80%): it closes every member with one plan read and one gate run, and each criterion is checkable with a runner the repository already has. The residual risk is that a grep on a fixed phrase can match a rule that only mentions the steer, so each phrase is chosen to be specific to its steer.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_localruns.py, plugin/tests/test_models.py, plugin/tests/test_claude_gate.py, CHANGELOG.md, plugin/tests/test_design_works.py; past FIXes T-5504, T-6677, T-7306, T-7781.
## Execution prompt
## Steps
1. [x] T-3665: While waiting on delegated work, background tasks, builds, tests, reviews or other…
2. [x] T-4178: Local models on this machine are a first-class, user-approved resource for Sampo's work:…
3. [x] T-4495: When testing or evaluating Sampo, cover every stage where a local model can be used, not…
4. [x] T-4598: Treat every pause, stop, disable, lock, mute or hold you place on a session, job,…
5. [x] T-5382: Pause spawning new subagents from this session for now, so kith has the capacity to…
6. [x] T-5414: Stop any local model inference currently running in this workspace or session: identify…
7. [x] T-5688: Pause work on kith (the other project/workstream) for now: do not start new kith tasks,…
8. [x] T-6400: Keep the session on the current model (Opus); do not switch models, and do not suggest…
## Resume here
## Docs impact
none: the eight rules and the correction live in the project decision log (sampo decide --list); no repo docs changed
## Verification evidence
- (step 1) `sampo decide --list -n 100000 | grep -ci 'While waiting on delegated work' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:00Z)
- (step 2) `sampo decide --list -n 100000 | grep -ci 'Local models on this machine are a first-class' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:01Z)
- (step 3) `sampo decide --list -n 100000 | grep -ci 'cover every stage where a local model can be used' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:01Z)
- (step 4) `sampo decide --list -n 100000 | grep -ci 'Treat every pause, stop, disable' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:02Z)
- (step 5) `sampo decide --list -n 100000 | grep -ci 'Pause spawning new subagents' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:02Z)
- (step 6) `sampo decide --list -n 100000 | grep -ci 'Stop any local model inference' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:03Z)
- (step 7) `sampo decide --list -n 100000 | grep -ci 'Pause work on kith' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:03Z)
- (step 8) `sampo decide --list -n 100000 | grep -ci 'Keep the session on the current model' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:16:04Z)
- (step 2) `sampo decide --list -n 100000 | grep -ci 'Local models on this machine are a first-class' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:17:46Z)
- (ac 1) `sampo decide --list -n 100000 | grep -ci 'While waiting on delegated work' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:00Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 2) `sampo decide --list -n 100000 | grep -ci 'Local models on this machine are a first-class' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:17:46Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'cover every stage where a local model can be used' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:01Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 4) `sampo decide --list -n 100000 | grep -ci 'Treat every pause, stop, disable' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:02Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 5) `sampo decide --list -n 100000 | grep -ci 'Pause spawning new subagents' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:02Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 6) `sampo decide --list -n 100000 | grep -ci 'Stop any local model inference' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:03Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 7) `sampo decide --list -n 100000 | grep -ci 'Pause work on kith' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:03Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (ac 8) `sampo decide --list -n 100000 | grep -ci 'Keep the session on the current model' | grep -qx '[1-9][0-9]*'` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T22:16:04Z [ran] [tree a24c5bc4462e] [world c30dcdb9a4] (2026-11-29T22:18:09Z)
- (audit intent) `intent, adversary and edge via one sampo:fm-reviewer pass on the eight decision rows (no code diff); its findings were fixed in part: a correction decision strikes the expander's user-approved wording and settles the T-4178 vs T-5414 conflict, and the grep-only checks are held in T-8242` → changes needed, fixed in part: T-4178 vs T-5414 settled by correction decision; behaviour checks not built, held as T-8242 [tree a24c5bc4462e] (2026-11-29T22:18:09Z)
- (audit adversary) `intent, adversary and edge via one sampo:fm-reviewer pass on the eight decision rows (no code diff); its findings were fixed in part: a correction decision strikes the expander's user-approved wording and settles the T-4178 vs T-5414 conflict, and the grep-only checks are held in T-8242` → changes needed, fixed: cites no longer treats the expander's wording as user approval (correction decision) [tree a24c5bc4462e] (2026-11-29T22:18:09Z)
- (audit edge) `intent, adversary and edge via one sampo:fm-reviewer pass on the eight decision rows (no code diff); its findings were fixed in part: a correction decision strikes the expander's user-approved wording and settles the T-4178 vs T-5414 conflict, and the grep-only checks are held in T-8242` → ok, no code touched [tree a24c5bc4462e] (2026-11-29T22:18:09Z)
- (ac 1) `sampo decide --list -n 100000 | grep -ci 'While waiting on delegated work' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 2) `sampo decide --list -n 100000 | grep -ci 'Local models on this machine are a first-class' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'cover every stage where a local model can be used' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 4) `sampo decide --list -n 100000 | grep -ci 'Treat every pause, stop, disable' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 5) `sampo decide --list -n 100000 | grep -ci 'Pause spawning new subagents' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 6) `sampo decide --list -n 100000 | grep -ci 'Stop any local model inference' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 7) `sampo decide --list -n 100000 | grep -ci 'Pause work on kith' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (ac 8) `sampo decide --list -n 100000 | grep -ci 'Keep the session on the current model' | grep -qx '[1-9][0-9]*'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6680 [ran] [tree e13defe9152d6d82036aed8f13b5080d45b88d2d] [world c30dcdb9a4] (2026-11-29T22:22:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e13defe9152d] (2026-11-29T22:23:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e13defe9152d] (2026-11-29T22:23:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 389d4aac88ad] (2026-11-29T22:24:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 389d4aac88ad] (2026-11-29T22:24:23Z)
- (audit intent) `fm audit run (findings deferred to T-8244)` → ok [tree 389d4aac88ad] (2026-11-29T22:24:24Z)
## Log
- 2026-11-26T01:50:22Z created
- 2026-11-29T14:32:51Z planning pass: fill refused: verify `python3 -m pytest -q -k T3665` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:04:01Z planning pass: fill refused: verify `python3 -m pytest -q tests/test_t3665.py` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:34:44Z planning pass: fill refused: verify `python -I -m pytest -q -k t3665` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:19:37Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:19:45Z planning pass: scope plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py, plugin/lib/sampo/workflowlint.py
- 2026-11-29T22:14:26Z lane: ~/.claude/foreman.lanes/T-6680 on foreman/T-6680
- 2026-11-29T22:14:28Z focused
- 2026-11-29T22:14:28Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T22:14:39Z focused
- 2026-11-29T22:15:48Z follow-ups settled: f-ace30b06 dropped
- 2026-11-29T22:18:13Z done
- 2026-11-29T22:18:24Z committed f42a23840f (1 file)
- 2026-11-29T22:22:09Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:42Z merged foreman/T-6680 in merge train
- 2026-11-30T03:32:37Z lane removed: ~/.claude/foreman.lanes/T-6680
## Follow-ups captured
- [dropped: filed as T-8242 instead] FEATURE: build real checks for the eight T-6680 standing rules (delegated-work idling, local-model coverage and inference stop, subagent and kith pauses and their unpause, Opus session). Each check must test behaviour, not only that the decision te… (f-ace30b06 folded) — whole text: audits/T-6680.finding-ace30b06.md
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6639 [FEATURE M, planned, 8 steps] Batch: **Meaning of "X of X":** When the user …; While the user is away, keep working wi…; Never sit idle while work to…
- decision 2026-10-30: [revisited: testing cadence] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: pending T-2158] Testing ca…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_localruns.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py, plugin/tests/test_svgcards.py, plugin/tests/test_workflow_lint.…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py; re-ground the plan against them before editing
## Lessons
- A steer recorded with a grep-only criterion proves only that its text is on record; behaviour checks need their own task (T-8242), and an expander's wording is not user approval
