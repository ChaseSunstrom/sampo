---
id: T-6606
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:29Z
updated: 2026-11-30T05:15:27Z
asked: derived
batch: [T-3041, T-3465, T-3764, T-4110, T-4114, T-4133, T-4184, T-5566]
plan_verify: [fm check]
builder_model: haiku
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
predict_minutes: 21
predict_attempts: 1
plan0_at: 2026-11-27T09:09:31Z
plan0_scope: [.sampo/README.md]
paused_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
---
# Batch: Sampo's "10000 moons" target is a liter…; Treat a request as the whole outcome, n…; Build quality in on the firs…
## Raw request
> T-3041: and with the 10000 moons thing, I want it to literally output 10000 moons that will be used, not just in total, so the 300 number tat was kept, I want 10000 to be kept, and such, and you can do moons on anything related to sampo, like its problem solving, memory, effeciency, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3465: and again, I shouldn't even need to send any of the messages I have been sending at all, you should just be able to figure it out and do all of it on your own, and other things in the future that haven't even happened yet
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3764: how come you never did that either? also, what about in addition to the classifier model too? and other things that we could do with AI and pipelining, etc. and quality output without needing failures/feedback first, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4110: how can we make a small model to monitor the orchestrator or whatever? kind of like I was talking about earlier? and other things, like moons, etc.? basically everything besides writing code, and also, we can use HF training sets, etc. and make it so you don't need to plan tasks or worry about sampo stuff, you can just do, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4114: how come the other models are big and still suck? how big would this model be? and its architecture? also you can train on JARVIS, I will also want you to look through every steer I did, and why sampo never saw it or fixed it without me having to say something, and more
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4133: is fable 5.2 on medium more worth it than high? if so, switch every session to that, and you can read all of the JARVIS logs to start getting things to work on here
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4184: and its not just those things either, i want the AI to genuinely be able to see very possibility, like for example, I shouldn't even need to send this message, or tell you to do anything else ever again, but I will probably end up having to continuously steer and manage you
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5566: I approve every idea, I dont need to review them, I trust you, and make sure it helps with your usage and context, etc. to help save your tokens, etc. same with the other things as well
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3041, T-3465, T-3764, T-4110, T-4114, T-4133, T-4184, T-5566 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6606. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3041: Sampo's "10000 moons" target is a literal count. It must produce 10000 distinct moons… works
- [ ] T-3465: Treat a request as the whole outcome, not the literal sentence. Work out the steps the… works
- [ ] T-3764: Build quality in on the first pass. Every change runs its proactive checks (tests, type… works
- [ ] T-4110: Build a small, separately trained "sidecar" model that takes over every non-code-writing… works
- [ ] T-4114: Treat every past steer from the user as a standing rule. Audit all of them (session… works
- [ ] T-4133: Answer the question first, with a recommendation and numbers rather than a survey.… works
- [ ] T-4184: Treat each request as the standing goal behind it, not just the literal instance. Before… works
- [ ] T-5566: Act on your own ideas, proposals and improvements without asking the user to review or… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [ ] T-3041: Sampo's "10000 moons" target is a literal count. It must produce 10000 distinct moons…  <- CURRENT
2. [ ] T-3465: Treat a request as the whole outcome, not the literal sentence. Work out the steps the…
3. [ ] T-3764: Build quality in on the first pass. Every change runs its proactive checks (tests, type…
4. [ ] T-4110: Build a small, separately trained "sidecar" model that takes over every non-code-writing…
5. [ ] T-4114: Treat every past steer from the user as a standing rule. Audit all of them (session…
6. [ ] T-4133: Answer the question first, with a recommendation and numbers rather than a survey.…
7. [ ] T-4184: Treat each request as the standing goal behind it, not just the literal instance. Before…
8. [ ] T-5566: Act on your own ideas, proposals and improvements without asking the user to review or…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:29Z created
- 2026-11-27T04:54:09Z planning pass: scope .sampo/README.md
- 2026-11-27T09:09:23Z lane: ~/.claude/foreman.lanes/T-6606 on foreman/T-6606
- 2026-11-27T09:09:31Z focused
- 2026-11-27T09:09:31Z predicted from its closes: 21 min, 1 attempt(s)
- 2026-11-27T09:09:37Z focused
- 2026-11-27T09:11:31Z blocked: Not finishable in one lane pass; the batch bundles 8 separate multi-week items, and step 1 is not a code fix. Findings: (1) moons 10000: TARGET=10000 already exists (plugin/lib/sampo/moonscale.py:33) and no moon path caps at 300 (grep of plugin/lib/sampo for moon slices). The real gap is data: the store (state/projects/foreman-4a056f/research/genesis/moons/funnel.jsonl, last verdict per id) holds 3249 kept of 83706 candidates, so 10000 kept needs paid grow runs (sampo moons grow --keep 10000), a budgeted spend the user has not granted. (2) steps 2-8 (sidecar model, steer audit of all past steers, anticipation, decisions) each need their own brief and design. Recommend: split the batch into 8 tasks (sampo task new per item) and grant the grow spend or cap it.
- 2026-11-27T09:11:43Z lane removed: ~/.claude/foreman.lanes/T-6606
- 2026-11-30T04:00:22Z reopened: plugin/lib/sampo/moonscale.py changed since it was blocked
- 2026-11-30T05:14:05Z lane: ~/.claude/foreman.lanes/T-6606 on foreman/T-6606
- 2026-11-30T05:14:05Z focused
- 2026-11-30T05:15:13Z blocked: Not finishable as one lane pass: the eight members are separate multi-week items. Step 1 is coded already (TARGET=10000, moonscale.py:33; grow counts kept moons, T-3046), but reaching 10000 kept needs paid grow runs (about 3249 kept now) that no budget grant covers. Steps 2-8 (sidecar model, steer audit, anticipation, decisions, own ideas) each need their own brief. Next: grant or cap the grow budget, then run each member as its own task.
- 2026-11-30T05:15:17Z correction: the 3249 kept figure is from the 2026-11-27 block note; I did not re-count the funnel store this pass
- 2026-11-30T05:15:27Z lane removed: ~/.claude/foreman.lanes/T-6606
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6608 [FEATURE L, planned, 11 steps] Batch: Design works at scale: thousands of gen…; Answer the concurrency question from th…; **Opus for design work.** An…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
