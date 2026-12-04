---
id: T-6655
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-4220, T-4221, T-4222, T-4223, T-4224, T-4239]
source: user
created: 2026-11-26T01:50:08Z
updated: 2026-12-03T12:50:11Z
asked: derived
batch: [T-3483, T-4219, T-4228, T-4229, T-5426, T-6198, T-6273]
inferred_deps: [T-5410]
inferred_why: T-5410: named in its request
---
# Batch: Keep using the small local models on re…; FEATURE: (user 2026-11-11, verbatim) 'I…; Before planning, read every …
## Raw request
> T-3483: Keep using the small local models on real work, analyse where they fall short of the frontier model and keep improving Sampo until their abilities match it completely (user 2026-11-06): a standing loop that runs the local models (jarvis qwen/gemma/mimo) on real tasks and exams every round, classifies each failure, builds the scaffold that closes it (calling cards, playbooks, decompositions, verifiers), and re-measures; GPU busy, never idle
> T-4219: FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks, XL, Huge, Giant, that allow you to do a shit ton more in one turn, instead of having to constantly iterate and whatever, and able to take one bigger things at once and actually fully plan them out and such'
> T-4228: Maybe we need that AI architecture I was talking about before, you might want to read every request ive made here and actually plan them all out as bigger tasks, and maybe you can try defaulting off thinking in the model and build that architecture I was talking about and they'd be better, I don't know, but once the bigger tasks finishes, merge everything in the inbox or whatever into a few of them, and everything else, effeciently, quickly, and allowing you to still improve yourself as you make changes and not have to wait forever for things to take effect and land or whatever, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4229: FEATURE: (user 2026-11-11, verbatim) 'Maybe we need that AI architecture I was talking about before, you might want to read every request ive made here and actually plan them all out as bigger tasks, and maybe you can try defaulting off thinking in the model and build that architecture I was talking about and they'd be better, I don't know, but once the bigger tasks finishes, merge everything in the inbox or whatever into a few of them, and everything else, effeciently, quickly, and allowing you to still improve yourself as you make changes and not have to wait forever for things to take effect and land or whatever, etc.'
> T-5426: It is 9 AM CST on 2026-11-21: the usage limit has reset. KITH TAKES PRIORITY (the user, 2026-11-20: "I will want kiths session to get everything done, and take priority, and not take forever to do a bunch of small tasks"): keep this session light, no Claude subagents while kith has work, my long jobs at nice 15. NO MODELS ON THIS MACHINE (the user, 2026-11-20: "can you stop running the local models here for now"): no ollama/gpu-* runs and no moon loop here until the user lifts it; the JARVIS box's models (jarvis*) are still allowed. FIRST, kith (tmux session kith): read its pane and 7d meter; restart the kith stuck watch; if it is idle or stopped with work queued, type one short line (under 80 chars) telling it to work its queue now, batching small tasks; check the bus steer sent 2026-11-20 was shown (sampo bus receipt). SECOND, JARVIS (box and tmux pane per memory jarvis-session-delivery): paused since 2026-11-20 13:20 CST (drive off; it sat at a Ward dialog asking the user for a core grant on its T-1582). Read its 7d meter. Turn its drive back on (sampo drive on, in /opt/jarvis). If the core-grant dialog is still open, press Escape (that cancels the ask, never grants), then type one short line (under 80 chars; Enter as a second command; confirm the box is empty): "NOW: T-1584, the car HUD light mode and time-of-day colours. Re-ask T-1582's core grant at the end." THEN, my own work at a moderate pace: read ~/.cache/claude-ops/land2-2026-11-20.log and land3-2026-11-20.log (record T-5410's evidence from the ship result), ~/.cache/claude-ops/remeasure2.log and remeasure2/*.grade.log (s8-060, s8-061 small, s21-062). In order: (1) finish T-5386 (sampo focus T-5386; diff backup in ~/.cache/claude-ops/t5386/; sampo check --affected; intent + edge + operator audits; sampo task finish --commit) unless a train is gating; (2) T-5411: where kith's small tasks spend their hours, cut the top two; (3) T-5387: read the re-measure against s8-054 (31/48
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6198: and before the generallity or whatever, make sure all cost stuff is in place, and performance stuff too, because we want sampo to be able to make those changes quickly, cost effectively, and with high quality, etc. once the usage resets on wednesday, you can go ham with everything, but in the correct order and making sure cost still stays 10x cheaper than plain claude code, etc. all improvements still need to be there, but we don't need to be as worried about running out of usage immediately, which allows things to get done quicker in the short term etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6273: how fast will you be able to get features out and working? because we'll also want to increase the speed, and reduce the amount of rounds/turns it takes to get something down, etc. because the true amount of merges that can get done and stuff isn't fully tested, because its so quick, like we will want as many builders going as possible (as cheap and efficient, fast, performant, as possible), and not wasting cost by spawning a bunch before the cost fixes are in place and such, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3483, T-4219, T-4228, T-4229, T-5426, T-6198, T-6273 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6655. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3483: Keep using the small local models on real work, analyse where they fall short of the… works
- [ ] T-4219: XL, HUGE and GIANT are accepted wherever a tier is, and S, M and L behave as before — verify with `python3 plugin/tests/run.py test_big_tiers -k tiers`
- [ ] T-4219: a big task cannot start until its plan covers every parent criterion with a child or an integration check, with no child above M, no cycle and no shared file in one wave — verify with `python3 plugin/tests/run.py test_big_plan -k gate`
- [ ] T-4219: expand makes the children with their links, order and criteria, and a second run makes none — verify with `python3 plugin/tests/run.py test_big_plan -k expand`
- [ ] T-4219: every ready child is launched in one wave, children land on the integration branch, and the parent lands once when its integration criteria pass — verify with `python3 plugin/tests/run.py test_big_run -k wave`
- [ ] T-4219: while children are ready or running the session is continued and reports once at the end — verify with `python3 plugin/tests/run.py test_big_run -k turn`
- [ ] T-4228: Before planning, read every request the user has made in this session and in the inbox,… works
- [ ] T-4229: the seven programmes exist with their asks, milestones and measures — verify with `sampo task show T-4238`
- [ ] T-4229: the thinking A/B has rows for three arms on the same tasks — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
- [ ] T-4229: the land does not wait for a ship — verify with `python3 plugin/tests/run.py test_land_ship`
- [ ] T-5426: **Standing priorities:** Kith comes first. Keep this session light and don't start… works
- [ ] T-6198: Sequence the work: first put the cost controls and the performance controls fully in… works
- [ ] T-6273: Measure throughput before claiming it: report time, turns/rounds, tokens and dollars per… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3483: Keep using the small local models on real work, analyse where they fall short of the…  <- CURRENT
2. [ ] T-4219: part A: one TIERS constant and the three tiers through intake, task new/set, gates (required audits, plan depth), routing (a big tier never goes to one builder), docs; S/M/L unchanged
3. [ ] T-4219: part B: the big plan gate (structure checks) and sampo big plan / big expand (children from the Breakdown, idempotent)
4. [ ] T-4219: part C: the integration branch, wave launch in sampo next and the drive, waves landing through the train with affected tests, the parent's close and single land
5. [ ] T-4219: part D: one turn and one report (Stop-hook continuation while children are ready or running), sampo big status, status line and Board, the estimate against actuals; Giant's milestones and re-plan
6. [ ] T-4219: prove it on a real task: run T-4185 (predict the next steer) as the first XL from plan to land, and write down turns, wall time and cost against T-4188's hand-split run
7. [ ] T-4228: Before planning, read every request the user has made in this session and in the inbox,…
8. [ ] T-4229: the seven programme briefs written from the full read
9. [ ] T-4229: thinking A/B on five tasks, three arms; the default set from it
10. [ ] T-4229: T-4239 built and landed; the land's clock measured again
11. [ ] T-4229: the big tiers land (T-4219); each programme passes sampo big check and is expanded
12. [ ] T-4229: the fold: every inbox and queue item gets its verdict; one page shows the programmes and their measures
13. [ ] T-5426: **Standing priorities:** Kith comes first. Keep this session light and don't start…
14. [ ] T-6198: Sequence the work: first put the cost controls and the performance controls fully in…
15. [ ] T-6273: Measure throughput before claiming it: report time, turns/rounds, tokens and dollars per…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:08Z created
- 2026-12-03T12:50:11Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
