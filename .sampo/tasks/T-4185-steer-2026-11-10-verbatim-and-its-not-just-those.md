---
id: T-4185
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T05:43:07Z
updated: 2026-11-17T14:59:44Z
inferred_deps: [T-4169]
inferred_why: T-4169: named in its request
base: ff0e3430ad3417557ba81aab71348f8a128fd851
verified: ok
unproven: [meaning, typed]
---
# STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
## Raw request
> STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to genuinely be able to see very possibility, like for example, I shouldn't even need to send this message, or tell you to do anything else ever again, but I will probably end up having to continuously steer and manage you'. Foresight: Sampo predicts the user's next steers before they are sent. A local model, given the steer history (575 read messages, the eight roots), the standing profile and the live state, writes at every instruction, idle point and task close the N things the user would say next; each is acted on or captured unasked; every real later message is scored against the predictions (hit, miss, and the question that would have caught the miss feeds the next prompt). Target: steers per day falls to zero; part of T-4169, measured by T-4181
## Interpretation
Reading 1 (taken): at each turn's end a local model writes the few things this user would have to say next, each as a gap that can be checked now; a gap that checks out becomes the session's required next action (the drive continues the turn once with it) or a captured task; when the user's real next message arrives it is scored against what was predicted, and classes of prediction that keep missing are muted from the data, never from a list. Reading 2 (ruled out): a longer rule file of past steers handed to the agent: rules are notes, and the steer history shows notes lose to the agent's focus; a prediction is only worth something when it is checked and acted on.
Evidence: 575 user messages read directly: almost every avoidable steer was visible in live state before it was sent (nothing pushed while the user waited to see it, CPU over the user's goal, a reply that narrated a wait, a mid-turn message unanswered, a claimed fix with no look at the real surface, an idle machine with a queue). foresight.local_predict already guesses the next request's type, paths and words and scores itself, but nothing it predicts changes what the agent does.
A complete version has:
- plugin/lib/sampo/ahead.py (the name is the builder's): tick(p) run detached from the Stop hook next to the steer meter's (never on the hook's latency path; refused while paused). Input to the local model: the turn's final reply; the live state in a few lines (open concerns once T-4188 lands, else the user's unlanded asks; self-check hits; unpushed commits; running and idle lanes; what the reply claimed done); the standing profile; and the avoidable steers from the meter's rows (T-4181) nearest to this situation, each with its missed thought, chosen by the model from a compact list (root, concern, missed thought), not by keyword match.
- Output, strict line format (small models fail on one large JSON): up to 3 predictions, each: what the user would say; the missed thought; a check, one of a closed set of state probes Sampo already has (unpushed, a concern or ask without proof, a claimed-done task without surface evidence, a wait over its typical time, CPU over goal, idle capacity with queued work, an unanswered message this turn) or `none`; and the action: do now (a sampo verb line), capture (a task line), or tell.
- Checked before believed: a prediction whose probe is false is dropped and booked as such; one with check `none` can only capture or tell, never interrupt.
- Acted on: confirmed predictions are written where the session must read them: `sampo next` leads with "Before the user has to say it: <thing> → <action>", and with the drive on the Stop hook continues the session once per turn with the top one (the existing drive continuation, bounded: never twice for the same prediction id, never while the user is typing a follow-up).
- Scored: each prediction is a row (id, turn, text, probe, verdict, action, acted). The steer meter's next rows for that session are matched to open predictions by the same local read (did the user say this: yes/no/partly): said anyway after it was acted on = failed fix; said and it was not predicted = miss (the row's root and concern feed the next prompt as "missed last time"); predicted, acted, never said = booked as prevented only when the probe was true before and false after.
- Learned muting: per (probe, root) precision over the last N; under a floor it stops interrupting and only captures; shown in `sampo ahead` with hits, misses, prevented, and the avoidable-steer rate from T-4181 before and after.
- `sampo ahead [--json|--tick]`; one line in `sampo status`; a Board row "caught before you noticed: N" (numbers only when rows exist).
- Any project; no hard-coded complaint list (the probes are generic state facts; which matter is learned per user from the meter's rows); works with zero rows (no predictions, no noise).
## Assumptions (confidence)
## Acceptance criteria
- [x] a predicted gap that checks out leads sampo next and continues the session once, never twice — verify with `python3 plugin/tests/run.py test_ahead -k act`
- [x] a prediction whose probe is false, or with no probe, never interrupts — verify with `python3 plugin/tests/run.py test_ahead -k probe`
- [x] the user's next message is scored against open predictions: hit, miss, said anyway, prevented — verify with `python3 plugin/tests/run.py test_ahead -k score`
- [x] a class whose precision falls under the floor stops interrupting, from the rows alone — verify with `python3 plugin/tests/run.py test_ahead -k mute`
- [x] foresight and hook suites stay green — verify with `python3 plugin/tests/run.py test_foresight test_hooks`
## Non-goals
## Approach (options → choice → why)
1) Predict → probe → act → score, on the meter's rows; fails if: the local model predicts generic things ("you will want tests"), so every prediction must name a probe from the closed set or be capture-only, and precision per class gates interruption.
2) Hand-write a checklist of the eight roots run at every Stop; fails if: it is the selfcheck list again: fixed, unranked, unscored, and blind to a new kind of steer.
3) use what exists: steermeter rows and its detached tick (T-4181), concerns (T-4188, optional at first), foresight.local_predict/_local_prompt/prediction_kinds/muted_kinds (extend the scoring and muting, replace the unused output), selfcheck's probes as the closed set's implementations, the drive's Stop-hook continuation, models.complete with think off; likely outcome: choice 1 is one module that wires four existing pieces and adds the act and score steps.
4) do less: only show predictions in sampo next; fails if: a note again.
Choice: 1 on 3 (75%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_ahead.py with a fake local model: a prediction whose probe is true becomes the lead of sampo next and one drive continuation; a false probe drops it; check none never interrupts
2. [x] ahead.py: prompt from state and nearest steer rows, the line format and its parser, probes mapped onto selfcheck's functions, rows
3. [x] scoring against the meter's later rows (hit, miss, said anyway, prevented) and learned muting per (probe, root)
4. [x] sampo ahead, the status line, the Board row; MASTER.md row; affected check green
## Resume here
## Docs impact
None of its own: each part mapped its own code (T-4662 ahead.py, T-4664 acting, T-4665 scoring, muting and the Board row) in MASTER.md and docs/map when it landed.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ahead test_foresight test_hooks` → exit 0 · Ran 334 tests in 79.1s (205 jobs, 8 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s, PromptApprovals 6s, PredictionBook.test_predictions_report_hit_rates_beside_the_baseline_and_mute_a_kind_that_trails_it 5s; cpu 128.3 s; waited 71 s of 79 s wall for a slot (90%), 396 s summed over jobs); 222 more green in the cache / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T13:46:35Z)
- (step 2) `part A T-4662 closed` → landed and closed with its own run; covered by the 334-test run of test_ahead test_foresight test_hooks recorded on step 1 today [tree dba2ab59f925] (2026-11-17T14:57:03Z)
- (step 3) `part C T-4665 closed` → landed and closed with its own run; covered by the 334-test run recorded on step 1 today [tree dba2ab59f925] (2026-11-17T14:57:03Z)
- (step 4) `parts B T-4664 and C T-4665 closed` → sampo ahead, the status line and the Board row landed; covered by the 334-test run recorded on step 1 today [tree dba2ab59f925] (2026-11-17T14:57:03Z)
- (ac 1) `python3 plugin/tests/run.py test_ahead -k act` → exit 0 · Ran 29 tests in 5.6s (8 jobs, 8 at a time; slowest: ActHook 3s, Act 2s, Tick 1s; cpu 3.9 s) / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T14:59:36Z)
- (ac 2) `python3 plugin/tests/run.py test_ahead -k probe` → exit 0 · Ran 20 tests in 4.0s (7 jobs, 8 at a time; slowest: Probes 1s, Show 1s, Quiet 1s; cpu 2.4 s) / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T14:59:36Z)
- (ac 3) `python3 plugin/tests/run.py test_ahead -k score` → exit 0 · Ran 24 tests in 1.2s (3 jobs, 8 at a time; slowest: Score 0s, Board 0s, Mute 0s; cpu 1.4 s) / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T14:59:36Z)
- (ac 4) `python3 plugin/tests/run.py test_ahead -k mute` → exit 0 · Ran 13 tests in 1.0s (3 jobs, 8 at a time; slowest: Mute 0s, Act 0s, Board 0s; cpu 1.1 s) / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T14:59:36Z)
- (ac 5) `python3 plugin/tests/run.py test_foresight test_hooks` → exit 0 · Ran 302 tests in 114.0s (167 jobs, 8 at a time; slowest: PreToolUse 24s, NoTaskGateClose 8s, PluginPins 6s; cpu 115.1 s; waited 108 s of 114 s wall for a slot (95%), 700 s summed over jobs); 161 more green in the cache / OK [ran] [tree dba2ab59f925] [world c30dcdb9a4] (2026-11-17T14:59:36Z)
- (audit intent) `a parent with no change of its own: parts A T-4662, B T-4664, C T-4665 are done and landed; each recorded its lenses on its own diff; test_ahead, test_foresight and test_hooks green on today's trunk (334 tests)` → the four criteria map to the parts (act: T-4664, probe: T-4662, score and mute: T-4665), each verified by its test_ahead -k filter inside the 334-test run [tree dba2ab59f925] (2026-11-17T14:59:36Z)
- (audit adversary) `a parent with no change of its own: parts A T-4662, B T-4664, C T-4665 are done and landed; each recorded its lenses on its own diff; test_ahead, test_foresight and test_hooks green on today's trunk (334 tests)` → recorded on the parts (T-4664 independent reviewer, read-only action table; T-4665 local model only, redacted steer text) [tree dba2ab59f925] (2026-11-17T14:59:36Z)
- (audit edge) `a parent with no change of its own: parts A T-4662, B T-4664, C T-4665 are done and landed; each recorded its lenses on its own diff; test_ahead, test_foresight and test_hooks green on today's trunk (334 tests)` → recorded on the parts (T-4662 paused, concurrent tick, raising probe; T-4665 reply-time race, trim, sessionless rows) [tree dba2ab59f925] (2026-11-17T14:59:36Z)
- (audit operator) `a parent with no change of its own: parts A T-4662, B T-4664, C T-4665 are done and landed; each recorded its lenses on its own diff; test_ahead, test_foresight and test_hooks green on today's trunk (334 tests)` → T-4665's hot path: muted keys only after a candidate, scoring after steers.lock, SCORE_MAX caps model calls [tree dba2ab59f925] (2026-11-17T14:59:36Z)
- (audit maintainer) `a parent with no change of its own: parts A T-4662, B T-4664, C T-4665 are done and landed; each recorded its lenses on its own diff; test_ahead, test_foresight and test_hooks green on today's trunk (334 tests)` → T-4665's fixtures write the production field; each fixed edge has a test [tree dba2ab59f925] (2026-11-17T14:59:36Z)
## Log
- 2026-11-11T05:43:07Z created
- 2026-11-11T06:52:41Z planned: it has criteria and steps
- 2026-11-14T16:51:46Z parts: A T-4662 (built), B T-4664 (acting), C T-4665 (scoring, muting, display); the parent closes when C lands
- 2026-11-17T13:46:35Z start point recorded late (no focus had kept one): its diff starts at ff0e343
- 2026-11-17T14:59:44Z done
## Follow-ups captured
## Lessons
- A parent whose parts each closed with their own lenses closes on the parts' evidence and today's suite run, not a second review
