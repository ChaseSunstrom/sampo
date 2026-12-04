---
id: T-6616
type: RESEARCH
tier: M
status: blocked
priority: urgent
scope: [.sampo/README.md]
depends_on: []
source: self
created: 2026-11-26T01:49:37Z
updated: 2026-11-27T02:14:58Z
asked: derived
batch: [T-3162, T-3301, T-3314, T-3457, T-3668, T-5425]
plan_verify: [test -s .sampo/README.md, grep -q 'T-6616' .sampo/README.md]
builder_model: haiku
base: 164767741f0453273e8a450721e590089a5fed68
base_tree: 4191a1b4370d33c9dbf5c9ae929b7dbcff344132
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-27T02:10:44Z
plan0_scope: [.sampo/README.md]
paused_tree: 4191a1b4370d33c9dbf5c9ae929b7dbcff344132
---
# Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
## Raw request
> T-3162: how come the "ran 3 stop hooks" message in the CC terminal here isn't being rendered like the rest of the mod text in your output, and a few other things arent either
> (the user's friction with the hooks: run fm mission --request on it, then sampo ideas, then a build round)
> T-3301: fm code run killed
> (the user's friction with fm code: run fm mission --request on it, then sampo ideas, then a build round)
> T-3314: And also for this project specifically, why are you not able to recognize/come up with improvements to the framework? for example, there's only 26 tower ideas, but how come there's not more than that? what about the ability to recognize (hmm, we might want more than this), for example, in all aspec…
> (the user's friction with fm: run fm mission --request on it, then sampo ideas, then a build round)
> T-3457: why is there a .foreman and .sampo folder? also why was the rune page on the website not updated to be kalevala?and the demo video in the readme not rerecorded
> (the user's friction with fm folder: run fm mission --request on it, then sampo ideas, then a build round)
> T-3668: why is it spilling into the terminal like this, and why is the agent not already aware of everything? monitor the other sampo session I have going on this machine, and again, why was this stuff not already fixed
> (the user's friction with fm session: run fm mission --request on it, then sampo ideas, then a build round)
> T-5425: It is 9 AM CST on 2026-11-21: the usage limit has reset. KITH TAKES PRIORITY (the user, 2026-11-20: "I will want kiths session to get everything done, and take priority, and not take forever to do a bunch of small tasks"): keep this session light, no Claude subagents while kith has work, my long jo…
> (the user's friction with the TUI: run fm mission --request on it, then sampo ideas, then a build round)
## Interpretation
Reading 1: do T-3162, T-3301, T-3314, T-3457, T-3668, T-5425 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6616. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3162: Improve the hooks: sampo mission + sampo ideas from the user's friction works
- [ ] T-3301: Improve fm code: sampo mission + sampo ideas from the user's friction works
- [ ] T-3314: Improve fm: sampo mission + sampo ideas from the user's friction works
- [ ] T-3457: Improve fm folder: sampo mission + sampo ideas from the user's friction works
- [ ] T-3668: Improve fm session: sampo mission + sampo ideas from the user's friction works
- [ ] T-5425: Improve the TUI: sampo mission + sampo ideas from the user's friction works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [x] T-3162: Improve the hooks: sampo mission + sampo ideas from the user's friction
2. [x] T-3301: Improve fm code: sampo mission + sampo ideas from the user's friction
3. [x] T-3314: Improve fm: sampo mission + sampo ideas from the user's friction
4. [x] T-3457: Improve fm folder: sampo mission + sampo ideas from the user's friction
5. [x] T-3668: Improve fm session: sampo mission + sampo ideas from the user's friction
6. [x] T-5425: Improve the TUI: sampo mission + sampo ideas from the user's friction
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo task show T-3162 --full | grep -qF 'Ran N stop hooks'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6616 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:36Z)
- (step 2) `sampo task show T-3301 --full | grep -qF 'SIGTERM/SIGHUP'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6616 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:37Z)
- (step 3) `test -s ~/.claude/foreman/state/projects/foreman-4a056f/research/brainstorm-20261126-201208/ideas.md` → exit 0 · (no output) [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:37Z)
- (step 4) `sampo task show T-3457 --full | grep -qF '2026-11-08'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6616 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:38Z)
- (step 5) `sampo task show T-3668 --full | grep -qF 'no repro'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6616 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:38Z)
- (step 6) `sampo task show T-5425 --full | grep -qF 'kith-priority'` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6616 [ran] [tree 4191a1b4370d] [world c30dcdb9a4] (2026-11-27T02:14:39Z)
## Log
- 2026-11-26T01:49:37Z created
- 2026-11-27T01:47:42Z planning pass: scope .sampo/README.md
- 2026-11-27T02:10:36Z lane: ~/.claude/foreman.lanes/T-6616 on foreman/T-6616
- 2026-11-27T02:10:44Z focused
- 2026-11-27T02:10:44Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-27T02:14:46Z blocked: Investigated, not fixed: the six friction items are root-caused and logged (T-3162 the Ran-N line is Claude Code's own; T-3301 fm code has SIGTERM handling and --resume, no repro of the kill; T-3457 demo videos last committed 2026-11-08 and the Kalevala view exists but the site needs a deploy; T-3668 and T-5425 need the user's repro). Mission and ideas ran (147 ideas, one lens lost to a format error, captured as a follow-up). The build round is captured as T-7078..T-7082; acceptance criteria stay unmet.
- 2026-11-27T02:14:58Z lane removed: ~/.claude/foreman.lanes/T-6616
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, planned, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6655 [FEATURE L, planned, 15 steps] Batch: Keep using the small local models on re…; FEATURE: (user 2026-11-11, verbatim) 'I…; Before planning, read every …
- T-6823 [FEATURE M, planned, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
