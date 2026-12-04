---
id: T-6688
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/tests/test_stop_fixes.py, plugin/tests/test_exam.py, plugin/lib/sampo/cli.py, plugin/macros/triage-backlog.json, plugin/macros/blocked-check.json, plugin/lib/sampo/implied.py, plugin/lib/sampo/hooks.py]
depends_on: [T-3845, T-3921, T-3922, T-3923]
source: user
created: 2026-11-26T01:50:26Z
updated: 2026-12-03T23:35:23Z
asked: derived
batch: [T-3779, T-3780, T-3836, T-3867, T-4182, T-4183, T-5617]
inferred_deps: [T-4169]
inferred_why: T-4169: named in its request
rival_at: 2026-12-02T16:36:59Z
rival_split: true
planned_by: run-plan
lane: ~/.claude/foreman.lanes/T-6688
lane_branch: foreman/T-6688
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:42:06Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T17:42:11Z
plan0_scope: [plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, plugin/tests/test_stop_fixes.py, plugin/tests/test_exam.py]
lane_started: 2026-12-02T17:42:24Z
builder_model: haiku
paused_tree: cce1257ed71dd205fed628d6a734b408aebf823b
run_kept: ~/.claude/foreman.lanes/T-6688
reviewed_tip: d1ab7690e392f88a509d728a65d95c3c726e68c0
ptier: risky
ptier_why: claimed L; sensitive: sha1(
accepted_tip: d1ab7690e392f88a509d728a65d95c3c726e68c0
accepted_at: 1796340923.8
pilot_for: tip:ebccc4cc41cacb370a2bfdab66f2186255ecefc3
review_tree: 8e3338304e40
pilot_tip: ebccc4cc41cacb370a2bfdab66f2186255ecefc3
pilot_inputs: 4dcbf5e881a2f38997883bd69eeb485d67c1656780094526516d7d16605a23c6
pilot_code: 689ba8f5e534
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T23:23:14Z
changes_asked_tree: 8e3338304e40
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer with no fix round run (the lane holds uncommitted work before the fix session (MASTER.md): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: tip:ebccc4cc41cacb370a2bfdab66f2186255ecefc3
pilot_done_tip: ebccc4cc41cacb370a2bfdab66f2186255ecefc3
pilot_done_at: 2026-12-03T23:29:43Z
pilot_exc_tip: ebccc4cc41cacb370a2bfdab66f2186255ecefc3
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T23:29:43Z
---
# Batch: Pre-show critic from the user's own ste…; 'Would Sampo have caught it' exam (C18)…; FEATURE: an overseer keeps t…
## Raw request
> T-3779: FEATURE: Pre-show critic from the user's own steers (C14, C15, C16, C17, C34). Before a reply is sent, a UI change is shown or a task closes, a cheap local critic reads the output against the user's recorded steers and corrections and predicts the correction the user would make ('would the user have to say this?'); a hit is fixed before the user sees it, and the close report counts 'caught before you saw it'. It complements the [check: CMD] steer rules (hooks.py:4395), which only cover steers with a mechanical check. DONE-WHEN: on a replay of 2026-11-07's steers (the empty grid slot, 2 of 9 panels, the bad top bar, the cut words) the critic flags each before the user did, and its precision on clean outputs is reported.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
> T-3780: FEATURE: 'Would Sampo have caught it' exam (C18). Replay the user's past corrections and misses (steers, 'I shouldnt even need to say' moments, reopened tasks) against today's Sampo as a held-out exam, scoring how many it now catches first, so feed-forward quality is measured and every Sampo change can be checked against it. DONE-WHEN: sampo exam misses runs the corpus and prints caught/missed per miss kind, and a regression in the score fails the self-improvement gate.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
> T-3836: FEATURE: an overseer keeps the sessions doing the work on the user's direction: a watching session (sampo oversee) reads each worker's recent tool calls, briefs and closes (headless sampo run workers, fm-builder lanes, other Claude sessions) against the mandate, the profile and the user's recent steers, steers on drift with sampo conductor steer or bus send, and turns each correction into a standing rule plus a check; the user asked 2026-11-08 'how can I have an orchestrator watch over you, or you watch over an orchestrator that does all of the work, to make sure sampo starts going the direction I want'
> T-3867: Calling cards for big models too: one Sampo verb (a macro) that does a whole routine Claude now does by hand in many tool calls (hand-close a merged task: read its brief, diff and gaps, draft the close fields, run the finish; triage a left-out lane; record a builder's report), returning only a short result, so tokens and turns aren't spent on the mechanics. Mined from the session transcripts (the same multi-call sequence across sessions), each verified like Louhi's calling cards, and named by the skill that covers the judgment around it. User 2026-11-08: 'maybe we also need calling cards or something for bigger models like you too, where it can act as like a tool call that can do a bunch of things automatically so tokens/whatever aren't wasted'
> T-4182: FEATURE: think past the instruction (part 2 of T-4169): when a user message arrives, a local model reads it against the recent messages, the standing profile and the open work, off the hook's latency path, and the agent gets at its first tool call a note of at most 60 words: what the message implies beyond its words, what it overrides, and the user's likely next message; kept only if the steer meter's rates for 'message read alone' and 'carry on after a redirect' fall. The existing steer-expand and next-request prediction move to the local model
> T-4183: FEATURE: think before saying done, waiting or asking (part 3 of T-4169): at Stop, a local model reads the reply against the task's goal and the standing grants and returns at most one pointed question, once: a done claim with no look at the real surface, a fix with no cause named or siblings checked, a wait or a question the grants already answer, internal work while a user complaint is open; kept only if those roots' rates fall on the steer meter
> T-5617: FEATURE: `sampo card bench RUN --ablate NAME` pairs the full deck against the deck without one card on the same exam scenarios (SAMPO_CARDS=off:NAME withholds only the named cards), so one card's effect gets its own sign test, and `sampo doctor` flags a card with at least 10 fresh calls and a pass rate under 0.3 as `retire?`
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: bench exists and is aggregate: callcards.bench (callcards.py:1648) runs an exam run's scenarios with all cards off then on (ARMS, :1468) through fm code on a local model, bench_summary (:1488) gives per-arm pass rate, mean tokens and one sign test (:1458); `enabled()` (callcards.py:1348) knows only on or off. The result so far is "not proven": cards off 11 of 30, on 10 of 30, tokens up on five of seven repos (research/callcards/slice.md:5, :22). Missing: per-card arms, real closed tasks or lead sessions as the arena, a no-card day, and any retire step (no retire, prune or unused logic in callcards, cardauthor or cardmine). An ablation pattern exists for rules and skills (night.py:84 next_lesion, `sampo evolve --target F --drop`), not for cards. Flag, never delete: removal is a state change for a person.
> CONTEXT: tier M; bench runs on the local model box, never on Claude usage
> DONE-WHEN: `SAMPO_CARDS=off:py-callers` withholds only that card from fm code's offer and `sampo card bench RUN --ablate py-callers --json` returns a paired summary for that card alone :: python3 plugin/tests/run.py test_callcards -k ablate
> DONE-WHEN: a card with 10 fresh calls and a pass rate under 0.3 appears as `retire?` in `sampo doctor` and is not removed :: python3 plugin/tests/run.py test_doctor -k retire_flag
## Interpretation
Reading 1: do T-3779, T-3780, T-3836, T-3867, T-4182, T-4183, T-5617 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6688. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3779: a reply predicted to draw a user correction is fixed before it is sent, and the close report counts caught corrections — verify with `python3 plugin/tests/run.py test_callcards`
- [ ] T-3780: sampo exam misses replays the user's past corrections and prints caught and missed counts — verify with `python3 plugin/tests/run.py test_exam`
- [ ] T-3836: the overseer reads a worker's recent tool calls and steers on drift against the mandate — verify with `python3 plugin/tests/run.py test_sessions`
- [x] T-3867: a routine done by hand in many tool calls runs as one sampo verb and returns a short result — verify with `python3 plugin/tests/run.py test_callcards`
- [x] T-4182: a user message gets a note of at most 60 words at the first tool call, off the hook's latency path — verify with `python3 plugin/tests/run.py test_callcards`
- [x] T-4183: at Stop a local model asks at most one pointed question, once, for a done claim with no look at the real surface — verify with `python3 plugin/tests/run.py test_stop_fixes`
- [x] T-5617: SAMPO_CARDS=off:py-callers withholds only that card and sampo card bench RUN --ablate py-callers returns a paired summary — verify with `python3 plugin/tests/run.py test_callcards -k ablate`
- [x] T-5617: a card with 10 fresh calls and a pass rate under 0.3 appears as retire? in sampo doctor and is not removed — verify with `python3 plugin/tests/run.py test_doctor -k retire_flag`
## Non-goals
## Approach (options → choice → why)
1. Stage the seven members in four groups, each with its failing test first in the module that owns it: the card group (T-3867 macro verbs, T-5617 ablation with doctor retire flag) in plugin/tests/test_callcards.py and plugin/tests/test_doctor.py; the think group (T-4182 at user message, T-4183 at Stop) in plugin/tests/test_stop_fixes.py and the callcards offer path; the exam and critic group (T-3779 pre-show critic, T-3780 would-have-caught exam) in plugin/tests/test_exam.py; the overseer (T-3836) in plugin/tests/test_sessions.py. Per step, run only that step's own new test with -k. Fails if: T-3780's replay needs the user's past corrections in a form the exam loader cannot read, so the corpus must be built first as its own step. Likely outcome: the exam step waits for a corpus step inside the same batch. 2. Reuse the existing bench and deck code: callcards.bench (callcards.py:1648), bench_summary (:1488) and enabled() (:1348) already give a paired arm and a sign test, so T-5617 extends them with one ablate arm rather than a new harness; examgrade is reused for the exam replay. Fails if: enabled() cannot withhold one card without a deck change, so the ablate arm needs a new switch parsed in the env. 3. Do less: close T-5617 (ablation and retire flag) and T-3867 (macro verbs for the top routines), and capture the five others as follow-ups with their member ids. Fails if: the think and critic members (T-4182, T-4183, T-3779) stay open with no owner, so the pre-reply quality work never starts. Likely outcome: two members close and five are captured. Choice 1 (50%): fix the four groups in the modules that own them, reusing callcards.bench and examgrade, because the batch was filed to close together and each group is a bounded change on one module.
## Risks and rollback
L-tier and very broad: it touches the card offer path (callcards: a wrong withhold switch would bench a deck it did not mean to), the Stop and user-message hooks (a latency cost on every turn, so the local model call stays off the hook path), the exam corpus (a replay that reads the user's corrections could leak them into scoring), and the sessions overseer (a steer sent to a worker that is not the user's direction). Rollback: revert the batch merge commit; each group is its own hunk, so one can be reverted alone. Local-model calls run on the box, never on Claude usage.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_doctor_hook_fallback.py, plugin/lib/sampo/localruns.py, plugin/tests/test_cargo_disk.py, plugin/tests/test_census_doctor.py; past FIXes T-6677, T-6760, T-8394, T-8892, T-9302.
## Execution prompt
## Steps
1. [x] T-5617: write the failing tests in plugin/tests/test_callcards.py for the ablate arm and in plugin/tests/test_doctor.py for the retire flag, then extend callcards.bench and doctor.py
2. [x] T-3867: write the failing macro-verb test in plugin/tests/test_callcards.py, then register the top routines as verbs
3. [x] T-4182 and T-4183: write the failing tests in plugin/tests/test_callcards.py and plugin/tests/test_stop_fixes.py, then the local-model note and the Stop question off the hook path
4. [ ] T-3779 and T-3780: write the failing tests in plugin/tests/test_exam.py, then the pre-show critic and the exam replay  <- CURRENT
5. [ ] T-3836: write the failing overseer test in plugin/tests/test_sessions.py, then sampo oversee on top of the existing steer verb
## Resume here
<!-- auto -->
- 2026-12-02T17:54:22Z step 3/5: T-4182 and T-4183: write the failing tests in plugin/tests/test_callcards.py and plugin/tests/test_stop_fixes.py, then the local-model note and the Stop question off the hook path
- git: foreman/T-6688; 7 uncommitted: plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/tests/test_callcards.py, plugin/tests/test_doctor.py, plugin/macros/blocked-check.json, plugin/macros/triage-backlog.json
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/doctor.py, plugin/tests/test_callcards.py, plugin/macros/triage-backlog.json, plugin/macros/blocked-check.json
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k ablate` → exit 0 · Ran 4 tests in 6.0s (2 jobs, 14 at a time; slowest: Cli 1s, Bench 1s; cpu 1.8 s) / OK [ran] [tree d62b06833c2a] [world c30dcdb9a4] (2026-12-02T17:48:50Z)
- (step 1) `python3 plugin/tests/run.py test_doctor -k retire_flag` → exit 0 · Ran 2 tests in 6.2s (1 jobs, 14 at a time; slowest: CardLine 1s; cpu 1.6 s) / OK [ran] [tree d62b06833c2a] [world c30dcdb9a4] (2026-12-02T17:48:59Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k ablate` → Ran 4 tests OK (2026-12-02T17:49:03Z)
- (ac 7) `python3 plugin/tests/run.py test_callcards -k ablate` → Ran 4 tests OK (2026-12-02T17:49:04Z)
- (ac 8) `python3 plugin/tests/run.py test_doctor -k retire_flag` → Ran 2 tests OK (2026-12-02T17:49:05Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k a_routine_done_by_hand` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 14 at a time; slowest: Routines 1s; cpu 1.9 s) / OK [ran] [tree 783b523ccbb0] [world c30dcdb9a4] (2026-12-02T17:53:50Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k a_routine_done_by_hand` → Ran 1 test OK (2026-12-02T17:53:53Z)
- (ac 4) `python3 plugin/tests/run.py test_callcards -k a_routine_done_by_hand` → Ran 1 test OK (2026-12-02T17:53:56Z)
- (step 3) `python3 plugin/tests/run.py test_stop_fixes` → exit 0 · Ran 0 tests in 15.2s (0 jobs, 14 at a time; slowest: ; cpu 2.9 s); 14 more green in the cache / OK [ran] [tree cce1257ed71d] [world c30dcdb9a4] (2026-12-02T18:04:48Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k ImpliedNote` → exit 0 · Ran 5 tests in 26.3s (1 jobs, 14 at a time; slowest: ImpliedNote 0s; cpu 1.6 s; waited 20 s of 26 s wall for a slot (76%), 20 s summed over jobs) / OK [ran] [tree cce1257ed71d] [world c30dcdb9a4] (2026-12-02T18:05:21Z)
- (step 3) `python3 plugin/tests/run.py test_hooks.Stop` → exit 0 · Ran 0 tests in 45.9s (0 jobs, 14 at a time; slowest: ; cpu 28.4 s); 119 more green in the cache / OK [ran] [tree cce1257ed71d] [world c30dcdb9a4] (2026-12-02T18:12:17Z)
- (ac 6) `python3 plugin/tests/run.py test_stop_fixes` → OK 14 tests (2026-12-02T18:15:17Z)
- (ac 5) `python3 plugin/tests/run.py test_callcards` → OK 225 tests (2026-12-02T18:25:37Z)
- (audit intent) `builder self-review at tip ac53bae81e; lead check: trunk merged, criteria re-run in the lane` → test_callcards 225 OK, test_stop_fixes 14 OK, test_doctor -k retire_flag 2 OK, test_sessions 7 OK; test_exam LanesKind drill and test_verify_check fail identically on trunk (pre-existing) [tree 60352b5653d2] (2026-12-03T13:45:54Z)
- (audit adversary) `builder self-review at tip ac53bae81e; lead check: read implied.py and hooks.py diff as adversary` → session id hashed into spool name (no traversal); model note clamped to 60 words and redacted; stop question once per turn, local model with 3s timeout, failures swallowed; residual low: raw prompt text (600 chars) in detached job argv visible to same-user ps; no secfindings for T-6688 [tree 60352b5653d2] (2026-12-03T13:45:54Z)
- (audit edge) `builder self-review at tip ac53bae81e; lead check: no model, empty reply, spawn OSError, repeated Stop paths read` → all return None or False without raising; take removes the note once; stop mark file prevents repeats [tree 60352b5653d2] (2026-12-03T13:45:55Z)
- (audit operator) `builder self-review at tip ac53bae81e; lead check: hooks paths and spawn read` → detached job via start_new_session, no wait on hook path; Stop adds at most 3s with local model; FOREMAN_WORKER_OF skipped [tree 60352b5653d2] (2026-12-03T13:45:55Z)
- (audit maintainer) `builder self-review at tip ac53bae81e; lead check: module docstring, tests per criterion, file map names implied` → implied.py documented with task ids; tests added in test_callcards, test_doctor, test_stop_fixes; MASTER.md and docs/map name the module [tree 60352b5653d2] (2026-12-03T13:45:55Z)
- (audit intent) `builder self-review at tip d1ab7690e3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_callcards 225 OK, -k ablate / a_routine_done_by_hand / ImpliedNote OK, test_stop_fixes 14 OK, test_doctor -k retire_flag OK; steps 1-3 (T-5617, T-3867, T-4182, T-4183) delivered; steps 4-5 (T-3779, T-3780, T-3836) not built, task stays blocked for them [tree 8e3338304e40] (2026-12-03T23:35:14Z)
- (audit adversary) `builder self-review at tip d1ab7690e3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read implied.py and hooks.py diff as adversary: session id hashed into spool name, prompt redacted and clamped, note clamped to 60 words, detached job argv list with no shell, Stop question once per turn with 3s timeout and failures swallowed; no secfindings for T-6688; residual low only [tree 8e3338304e40] (2026-12-03T23:35:14Z)
- (audit edge) `builder self-review at tip d1ab7690e3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → no model, empty reply, spawn OSError, repeated Stop paths all return None or False; test_docs/test_left_out/test_fast_equiv green after fixing the MASTER bullet name and no-silent-cut markers [tree 8e3338304e40] (2026-12-03T23:35:14Z)
- (audit operator) `builder self-review at tip d1ab7690e3; lead check: hooks paths and spawn read` → detached job via start_new_session, no wait on the user-message hook path; Stop adds at most 3s with a local model; FOREMAN_WORKER_OF skipped [tree 8e3338304e40] (2026-12-03T23:35:15Z)
- (audit maintainer) `builder self-review at tip d1ab7690e3; lead check: docs and map` → implied.py documented with task ids; tests in test_callcards, test_doctor, test_stop_fixes; MASTER.md and files-lib-2 bullets renamed to sampo/implied.py and test_docs green [tree 8e3338304e40] (2026-12-03T23:35:15Z)
## Log
- 2026-11-26T01:50:26Z created
- 2026-12-01T03:28:32Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_stop_fixes.py', 'plugin/tests/test_exam.py']
- 2026-12-02T17:22:16Z planning pass: wrote dissent from one model call
- 2026-12-02T17:42:06Z lane: ~/.claude/foreman.lanes/T-6688 on foreman/T-6688
- 2026-12-02T17:42:11Z focused
- 2026-12-02T17:42:11Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T17:46:29Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_stop_fixes.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T17:46:37Z scope: cli.py gets the card bench --ablate flag (T-5617 step 1; the argparse flag lives there)
- 2026-12-02T17:49:07Z focused
- 2026-12-02T17:51:29Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_stop_fixes.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/cli.py', 'plugin/macros/triage-backlog.json', 'plugin/macros/blocked-check.json']
- 2026-12-02T17:51:33Z scope: plugin/macros routines for T-3867 (step 2: arg-free routines the sampo do runner already runs)
- 2026-12-02T17:55:32Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_stop_fixes.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/cli.py', 'plugin/macros/triage-backlog.json', 'plugin/macros/blocked-check.json', 'plugin/lib/sampo/implied.py', 'plugin/lib/sampo/hooks.py']
- 2026-12-02T17:55:33Z scope: plugin/lib/sampo/implied.py (new, T-4182/T-4183 local-model note and Stop question) and hooks.py (wiring them at first tool call and Stop)
- 2026-12-02T18:05:41Z criterion 5 was checked early on the ImpliedNote subset; the full test_callcards run is still owed before close (no uncheck verb)
- 2026-12-02T18:25:49Z blocked: Steps 4 and 5 not built in this run: T-3779/T-3780 need reply logging at Stop, correction-to-reply pairing, a once-per-turn Stop block for predicted corrections, the sampo exam misses verb, and a close-report count; T-3836 needs the overseer in sessions. Done and verified: steps 1-3 (T-5617, T-3867, T-4182, T-4183) with full test_callcards (225 OK), test_stop_fixes (14 OK), test_hooks.Stop (119 OK). Open: test_macros.Accept 3 failures from the background run, unconfirmed on HEAD.
- 2026-12-03T13:45:56Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/implied.py: subprocess.Popen(a, env=env, start_new_session=True, stdin=subprocess.DEVNULL, (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T23:29:43Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer with no fix round run (the lane holds uncommitted work before the fix session (MASTER.md): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T23:35:16Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/implied.py: subprocess.Popen(a, env=env, start_new_session=True, stdin=subprocess.DEVNULL, (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: build T-3779 alone.** A local critic runs on an output before it is sent, shown or closed. It reads the output against recorded steers and predicts "would the user have to say this?". A hit is fixed first and counted as "caught before you saw it" in the close report. It sits beside the…
- **The whole pasted batch as one initiative.** T-3779, T-3780 (the `sampo exam misses` exam), T-3836 (`sampo oversee`), T-3867 (macro verbs) and T-4182 (a 60-word implication note) would share one steer corpus and one eval gate. The list is cut off at T-4182, so I would not build that one from this …
- **T-3780 first, as the measurement half of T-3779.** The DONE-WHEN replay is effectively the exam. Building the exam first gives the critic its eval, but it is not what the first ticket asks for.
- **Each ticket as an independent task.** The shared CONTEXT (degrade without Ollama or a GPU, hook latency budgets, eval-gated rollout) would then be a per-ticket constraint rather than a shared design.
Approaches:
- **Retrieval first, model second.** I would add a steer store reader in `plugin/lib/sampo/` (probably next to the existing steer-rule code that `hooks.py` uses). It would rank the top-k steers for an output with a cheap lexical or embedding match and make a single small local-model call for a yes/no…
- **Run off the hot path, enforce only at the gates.** The critic would run at reply-send, UI-change and task-close, not on every hook. `plugin/tests/bench_hooks.py --runs 20` would enforce the latency budget, and the close-report counter would be written in the task-close path.
- **Pure-rules baseline.** Turn each recorded steer into a pattern or checklist item (empty grid slot, panel count versus expected, top-bar content, truncated words) and match without a model. This is the fallback when the model is off, and the control the model must beat to be switched on.
- **Shared corpus module for the replay.** The replay harness would load 2026-11-07's steers from `.sampo/` task and research data into labelled (output, steer) pairs, and `sampo exam misses` would reuse it. One corpus format would then serve both T-3779 and T-3780.
Failure modes:
- **Replay leakage.** If the critic's steer store includes the 2026-11-07 steers it is then tested on, the "flags each before the user did" result is trivially true. The replay needs a held-out split, or the store frozen to steers dated before 2026-11-07.
- **The visual steers are not text.** "Empty grid slot", "2 of 9 panels" and "bad top bar" are properties of rendered UI. A critic that reads only the reply text or the diff cannot see them, so it needs a DOM or screenshot summary as input (the `mods/sampo-ui` and `foreman-ui` test surface). Otherwis…
- **Precision on clean outputs is unmeasured or too small.** There are only about four known corrections, so there are few clean negatives. A critic that flags everything scores 4/4 recall, and a hand-picked negative set makes the precision figure meaningless. It needs a sizeable sample of real clean…
- **Latency and fail-open slips.** A model call inside a hook can exceed the budget that `bench_hooks.py` checks. A timeout, or an Ollama error that is treated as a hit, would block or rewrite good outputs. The "fix before the user sees it" step could also loop on a false positive.
## Dissent
- [x] rival reading: **Likeliest: build T-3779 alone.** A local critic runs on an output before it is sent, shown or closed. It reads the output against recorded steers and predicts "would the user have to say this?". A hit is fixed first and counted as "caught before you saw it" in the close report. It sits beside the… — answered: rejected: T-3779 alone would leave six of the seven members open; it is staged first in the exam and critic group, not built on its own, for: rival reading: Likeliest: build T-3779 alone. A local cri…
- [x] rival reading: **The whole pasted batch as one initiative.** T-3779, T-3780 (the `sampo exam misses` exam), T-3836 (`sampo oversee`), T-3867 (macro verbs) and T-4182 (a 60-word implication note) would share one steer corpus and one eval gate. The list is cut off at T-4182, so I would not build that one from this … — answered: adopted: the seven members share one steer corpus and one eval gate, so the corpus module and the gate are shared across the groups, for: rival reading: The whole pasted batch as one initiative. T-37…
- [x] rival reading: **T-3780 first, as the measurement half of T-3779.** The DONE-WHEN replay is effectively the exam. Building the exam first gives the critic its eval, but it is not what the first ticket asks for. — answered: adopted: the exam is sequenced before the critic, since the critic needs the exam as its eval, so T-3780 comes first inside the exam and critic group, for: rival reading: T-3780 first, as the measure…
- [x] rival reading: **Each ticket as an independent task.** The shared CONTEXT (degrade without Ollama or a GPU, hook latency budgets, eval-gated rollout) would then be a per-ticket constraint rather than a shared design. — answered: rejected: splitting into independent tasks would drop the shared design the members depend on (degrade without Ollama or a GPU, hook latency budgets, eval-gated rollout), so those stay as batch const…
- [x] rival approach: **Retrieval first, model second.** I would add a steer store reader in `plugin/lib/sampo/` (probably next to the existing steer-rule code that `hooks.py` uses). It would rank the top-k steers for an output with a cheap lexical or embedding match and make a single small local-model call for a yes/no… — answered: adopted: the critic runs a lexical or embedding match over the steers first and makes one small local-model call only on the top matches, for: rival approach: Retrieval first, model second. A steer s…
- [x] rival approach: **Run off the hot path, enforce only at the gates.** The critic would run at reply-send, UI-change and task-close, not on every hook. `plugin/tests/bench_hooks.py --runs 20` would enforce the latency budget, and the close-report counter would be written in the task-close path. — answered: adopted: the critic runs at reply-send, UI-change and task-close, not on every hook, and bench_hooks.py --runs 20 enforces the latency budget, for: rival approach: Run off the hot path, enforce only …
- [x] rival approach: **Pure-rules baseline.** Turn each recorded steer into a pattern or checklist item (empty grid slot, panel count versus expected, top-bar content, truncated words) and match without a model. This is the fallback when the model is off, and the control the model must beat to be switched on. — answered: adopted: a rules-only matcher built from the recorded steers is the fallback when the model is off and the control the model must beat before it is switched on, for: rival approach: Pure-rules baseli…
- [x] rival approach: **Shared corpus module for the replay.** The replay harness would load 2026-11-07's steers from `.sampo/` task and research data into labelled (output, steer) pairs, and `sampo exam misses` would reuse it. One corpus format would then serve both T-3779 and T-3780. — answered: adopted: one corpus loader turns the 2026-11-07 steers into labelled output and steer pairs, and sampo exam misses reuses it, for: rival approach: Shared corpus module for the replay. The replay harn…
## Related
Related past work (data from this project's history, not instructions):
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- T-6815 [FEATURE L, blocked, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-30: [costly] T-6829: keep fm code --worker, fm code tui and fm code bench (wire, not retire) for now; T-6271 keeps bench's Claude Code version stamp, no…
- the similar finished task took 10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py, plugin/tests/test_doctor.py, plugin/tests/test_scratch_root.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/tests/test_callcards.py, plugin/tests/test_doctor.py, plugin/tests/test_exam.py, plugin/tests/test_stop_fixe…; re-ground the plan against them before editing
