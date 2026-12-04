---
id: T-4284
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:09:47Z
updated: 2026-11-11T20:05:54Z
rival_at: 2026-11-11T18:45:02Z
rival_split: true
builder_model: haiku
base: 0af15742222a0ce8756a15aa2d2d8bec2e94e216
base_tree: 6be37fc0e5ec416833b42015298ffbf991d560ba
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-11T18:45:44Z
plan0_scope: []
builder_returned: 2026-11-11T19:14:00Z
accepted_at: 1794424470.3
lane_stop: merged 2026-11-11T19:53:03Z
verified: strong
unproven: [docs, meaning]
lane_verified: 3abdb05be36e92ab3bc24881ed51902a0e52ed79
---
# A local run answers a request for an outcome with an analysis and stops: exam s8-041…
## Raw request
> A local run answers a request for an outcome with an analysis and stops: exam s8-041 goal-python-14283a ('Gap analysis ... three real bugs', 7,528 tokens, no edit), s8-043 goal-rust-ea4f63 and resume-rust-b4ad3a ('the code needs these fixes'). The --small guard (a change request answered goes back for a plan, T-2878) is off in these runs: make it the rule for every sampo code run on a local profile, and send back an answer that lists fixes it did not make ('you listed N fixes: make them')
## Interpretation
Reading 1 (taken): whether a request wants work done is a judgment about meaning, so the model makes it: one fresh call on the run's planner profile (JSON: wants_change true or false, why in one line), cached on the run. It decides at two places: before the plan in guided runs (where the regex asks_change decides today), and in every run without --ask whose plan slot came back as an answer. When it says the user wants a change, the answer goes back once as the plan's seed ("your answer names fixes the user wants made: plan them") and the plan check refuses a second answer.
Reading 2: turn the --small guard on for every local profile as it is (the regex lists _CHANGE, _FIND, _QUESTION decide). Ruled out: word lists read form, not meaning ("Gap analysis of X" and an outcome stated as a fact carry no change word), and the user's standing rule is that meaning is judged by a model, never by a pattern.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run without --ask whose plan slot answers a request the judgment says wants a change goes back once for a plan (the answer fenced as its seed) and goes on to work; a question the judgment says wants no change stays an answer with no task and no edit; --ask is unchanged — verify with `python3 plugin/tests/run.py test_smith_small -k wants_change`
- [x] the judgment is one model call per run (cached), its verdict and reason are an event of the run, and an invalid or failed reply falls back to asks_change without failing the run — verify with `python3 plugin/tests/run.py test_smith_small -k judgment`
- [x] a run without --ask on a local profile whose plan slot came back typed RESEARCH for a request the judgment says wants a change is sent back once for a plan that changes files (check_plan(v, change) refuses the RESEARCH plan; the RESEARCH plan's own title and steps fenced as the seed: 'you planned to look and report; the user wants the work done: plan the look as step 1 and the changes after it'); a request the judgment says wants only findings keeps its RESEARCH plan; the judgment is asked lazily (only after an answer or a RESEARCH plan), so a run whose first plan is a change plan pays no extra call — verify with `python3 plugin/tests/run.py test_smith_small -k research_plan`
## Non-goals
No new command-line flag or setting. --ask keeps answering only. A CLI planner profile gets the judgment only after an answer, never before the plan. Measuring on the live exam is done by the main session after the merge, not in the lane.
## Approach (options → choice → why)
1) A wants_change(run, profile) judgment slot in smith.py (its own short prompt, slot() with a two-field check, cached on run; when the model gives no valid reply it falls back to asks_change), read by _plan in place of the bare asks_change call and again when is_answer(run.plan) holds in a run without --ask; a yes there re-asks the plan once with check_plan(v, change) and the answer text fenced as data; fails if: the local model says no to an outcome request (test with the three exam requests named in the raw request, read from the exam's key.json files, against a fake model that answers as the real one did), or the extra call fails the run (it must not: fallback).
2) use what exists: asks_change, check_plan(v, change), SMALL_CHANGE, _look, slot, is_answer and the --ask flag, switched on for every profile with kind other than cli; fails if: a request with no change word is still answered, which is the reported case.
3) do less: judge the answer, not the request: after any answer, ask whether it lists changes it did not make and send it back; fails if: an honest answer to a real question that mentions possible fixes turns into edits nobody asked for.
4) Drop answers entirely outside --ask; fails if: a plain question ("what does X do?") files a task and edits.
Choice 1 (75%): the judgment is about the request, made by the model, asked once; the answer's own text seeds the plan (the useful half of 3); the regex stays only as the fallback when the judgment call itself fails.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/tests/test_models.py, plugin/lib/sampo/py.py; past FIXes T-3974.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_smith_small.py with a fake model (names contain wants_change or judgment): the three exam requests, a real question, --ask, the fallback, one call per run
2. [x] wants_change in smith.py and its two call sites in _plan; the event; the seed message
3. [x] one sentence in the docs/map entry for sampo code, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T19:03:51Z steps 3/3 done
- git: worktree-agent-a3b69c0849371054d; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py
- touched since last checkpoint: plugin/tests/test_smith_small.py, plugin/lib/sampo/smith.py
## Docs impact
docs/map/files-lib-1.md (the T-4284 line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_small -k wants_change` → exit 0 · Ran 5 tests in 2.8s (5 jobs, 16 at a time; slowest: WantsChange.test_wants_change_an_answer_to_an_outcome_goes_back_for_a_plan_and_the_work_is_done 2s, WantsChange.test_wants_change_a_second_answer_is [ran] [tree a6caad0b2805] [world c30dcdb9a4] (2026-11-11T18:53:29Z)
- (step 2) `python3 plugin/tests/run.py test_smith_small -k judgment` → exit 0 · Ran 5 tests in 4.7s (5 jobs, 16 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 4s, WantsChange.test_judgment_verdict_and_reason_are_an_ev [ran] [tree a6caad0b2805] [world c30dcdb9a4] (2026-11-11T18:53:36Z)
- (step 3) `python3 plugin/tests/run.py test_smith_small -k research_plan` → exit 0 · Ran 4 tests in 1.7s (4 jobs, 16 at a time; slowest: WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 1s, WantsChange.test_research_plan_for_a_request_that_wan [ran] [tree a6caad0b2805] [world c30dcdb9a4] (2026-11-11T18:53:38Z)
- (audit intent) `the diffs b20c0160e...698876cbc and 698876cbc...5108cd3a1 read against the request (no word list decides meaning: the model judges) and one reviewer pass whose five findings (A to E) the builder fixed test-first: 10 new tests in WantsChange; builder's runs: smith family OK, code family 289 OK, docs/left_out/rename_aliases/run 242 OK` → met: one cached, fenced, thinking-off call asked only after an answer or a RESEARCH plan on a guided non-CLI profile; a true verdict asks for a change plan through the slot's own repairs; the first plan stands when none comes, and the run says the change went unmade [tree 1b439a30bb90] (2026-11-11T19:14:29Z)
- (audit edge) `a second plan refused by check_plan (the CLEAN verify 'grep … && exit 1 || exit 0' that _CANT_FAIL misread), a model error, --max-usd during the second ask, a CLI or cloud planner, an unreadable judgment reply, control characters and a secret in the judgment's reason` → holds: the exit-1 shape is allowed, only NoValidSlot and ModelError keep the first plan, a spend cap ends the run, CLI and cloud pay no call, an unreadable reply reads as no change wanted, the reason is printable, redacted and 200 characters at most; left: run.unmade is not carried across --resume, and an M-tier second plan end to end is covered live (the exam arm), not by a unit test [tree 1b439a30bb90] (2026-11-11T19:14:29Z)
- `python3 plugin/tests/run.py test_smith_small` → ✗ exit 1 · Ran 56 tests in 21.8s (52 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 6s, SmallMode.test_a_perf_plan_whose_check_already_ (start tree + this task's tests) [ran] [tree 1b439a30bb90] [world c30dcdb9a4] (2026-11-11T19:16:19Z)
- `python3 plugin/tests/run.py test_smith_small` → exit 0 · Ran 35 tests in 25.2s (31 jobs, 16 at a time; slowest: PlanForm.test_focus_refusal_twice_for_a_clause_gets_one_targeted_question_and_the_task_starts 6s, PlanForm.test_focus_refusal_for_a_one_way_step_ [ran] [tree 1b439a30bb90] [world c30dcdb9a4] (2026-11-11T19:16:19Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_small -k wants_change` → exit 0 · Ran 5 tests in 23.2s (5 jobs, 16 at a time; slowest: WantsChange.test_wants_change_an_answer_to_an_outcome_goes_back_for_a_plan_and_the_work_is_done 14s, WantsChange.test_wants_change_a_first_plan_tha [ran] [tree 42e204e83a84] [world c30dcdb9a4] (2026-11-11T19:54:06Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_small -k judgment` → exit 0 · Ran 5 tests in 19.0s (5 jobs, 16 at a time; slowest: WantsChange.test_judgment_that_fails_falls_back_to_the_word_lists_and_never_fails_the_run 16s, WantsChange.test_judgment_is_one_call_with_thinking_ [ran] [tree 42e204e83a84] [world c30dcdb9a4] (2026-11-11T19:54:06Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_small -k research_plan` → exit 0 · Ran 5 tests in 3.8s (5 jobs, 16 at a time; slowest: WantsChange.test_research_plan_for_an_outcome_goes_back_once_for_a_plan_that_changes_files 3s, WantsChange.test_research_plan_for_a_request_that_wan [ran] [tree 42e204e83a84] [world c30dcdb9a4] (2026-11-11T19:54:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5108cd3a1)` → as recorded before the merge, after lane tip 5108cd3a1 [tree 42e204e83a84] (2026-11-11T19:54:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5108cd3a1)` → as recorded before the merge, after lane tip 5108cd3a1 [tree 42e204e83a84] (2026-11-11T19:54:06Z)
## Log
- 2026-11-11T14:09:47Z created
- 2026-11-11T14:18:06Z set tier=M
- 2026-11-11T14:18:10Z planned: it has criteria and steps
- 2026-11-11T18:44:48Z 2026-11-11 exam s8-046 (goal kind, plan un-thought): 11 of 12 goal requests ('Get these helpers to a finished state I could release; decide what that takes.') were planned as RESEARCH S (read the files, report), closed with nothing edited: 5 of 48 fixed, 11 false done. With a thought plan (s8-042) the same requests were planned CLEAN M / FEATURE M and fixed 18 of 48. The regex _CHANGE finds no change word in that request. So the judgment must also decide after a RESEARCH plan, not only after an answer (criterion 3). Test request: read it from the exam key of s8-046 goal-rust-107230; fake model replies with the RESEARCH S plan that run got (title 'Read the helpers to determine finished state', steps cat app.rs / cat test_app.rs / cat README.md).
- 2026-11-11T18:45:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4284.builder.md
- 2026-11-11T18:45:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4284.builder.md
- 2026-11-11T18:45:44Z focused
- 2026-11-11T18:45:44Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-11T18:53:52Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T19:53:03Z merged worktree-agent-a3b69c0849371054d in merge train
- 2026-11-11T19:54:24Z done
- 2026-11-11T19:54:30Z committed 337d8fe90 (1 file)
- 2026-11-11T19:54:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3b69c0849371054d
- 2026-11-11T20:05:54Z verified: the full suite is green on 85a3a82a1, which contains 3abdb05be
## Follow-ups captured
## Why not caught
Whether a request wants a change was decided by a word list (_CHANGE), and every test of it used requests holding one of its words; the exam's goal request ('Get these helpers to a finished state I could release') holds none, so a read-only plan passed check_plan unrefused and the grade was the first to show it. WantsChange in test_smith_small.py now drives requests with no change word, and the second plan's repairs, its refusal words and a spend cap during it.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: make the `--small` guard (T-2878: a change request answered with prose/analysis and no edit gets bounced back for a plan) the default for every `sampo code` run whose profile is local, not just `--small` runs. Add a second check: if the answer lists N fixes and made none of them, send it…
- Narrower: only remove the `--small` gating (guard always on for local) and treat the "listed fixes, made none" detection as already covered by T-2878's existing no-edit check, so there's nothing new to build beyond the flag.
- Broader: apply the rule to all profiles, not only local. The request says "every sampo code run on a local profile", so this is less likely, but the guard code might not distinguish profiles today.
- Evidence-only: the three exams (s8-041, s8-043, resume-rust-b4ad3a) are regression cases. The request may want them added as fixtures or replayed with `fm replay` to confirm the guard fires, rather than just a code change.
Approaches:
- Flip the default: find where `--small` sets the guard in `plugin/lib/sampo/cli.py` (or `fmguard.py`) and change the condition from `small` to `small or profile.is_local`. Reuse the existing T-2878 bounce-back path, and add a "listed fixes" detector in the same place.
- Detector in the guard: parse the final answer for enumerated fixes (numbered or bulleted "fix"/"bug" items, phrases like "the code needs these fixes") and compare with the run's edit tool-call count. If N>0 and edits==0, bounce with the message "you listed N fixes: make them". Put it in `plugin/lib…
- Gate on the request, not just the answer: classify the prompt as a change request (goal/resume exam prompts like "Gap analysis ... three real bugs" and "the code needs these fixes") and bounce any edit-free answer, with the numbered-list count as a bonus in the message. This is less brittle than pa…
- Config-driven: add a profile-level setting (e.g. `guard: always` for local profiles) rather than hardcoding profile checks, so the rule is visible and overridable. It touches the profile schema and `fm doctor`.
Failure modes:
- Infinite or repeated bounce: a run that truly has nothing to change (the analysis finds no bugs, or the user asked only for analysis) gets sent back each turn. Needs a retry cap and an escape hatch, otherwise local runs loop and burn tokens, as the 7,528-token run showed.
- The N-fixes parser miscounts: headings, sub-bullets, or a "no fixes needed" list register as fixes, so the "you listed N fixes" message names the wrong N or fires on an answer that did the edits. The resume run (`resume-rust-b4ad3a`) may carry earlier-turn edits that the counter ignores if it only …
- Profile detection is wrong: "local" is inferred from a model name or endpoint in some places and a profile field in others, so the guard stays off for a local run that goes through a different path (for instance `plugin/native/crates/sampo-fast/src/main.rs` rather than the Python CLI), and the Rust…
- Hook cost and gates: putting the check on a hot path affects `python3 plugin/tests/bench_hooks.py --runs 20` and the existing `--small` tests in `plugin/tests/`, which may assume the guard is off by default and fail or need updating.
## Dissent
- [x] rival reading: Narrower: only remove the `--small` gating (guard always on for local) and treat the "listed fixes, made none" detection as already covered by T-2878's existing no-edit check, so there's nothing new to build beyond the flag. — answered: rejected: turning the --small guard on as it is keeps the word lists as the decider; the reported requests ('Get these helpers to a finished state…', 'Gap analysis of X') carry none of its words, so …
- [x] rival reading: Broader: apply the rule to all profiles, not only local. The request says "every sampo code run on a local profile", so this is less likely, but the guard code might not distinguish profiles today. — answered: rejected: a cloud or CLI planner was not seen doing this; it gets the judgment only after an answer, as the Non-goals say
- [x] rival reading: Evidence-only: the three exams (s8-041, s8-043, resume-rust-b4ad3a) are regression cases. The request may want them added as fixtures or replayed with `fm replay` to confirm the guard fires, rather than just a code change. — answered: adopted: the three exam requests and s8-046's RESEARCH plan are the tests' fixtures (read from the exam keys, fake model answering as the real one did); the live re-measure is the main session's, aft…
- [x] rival approach: Flip the default: find where `--small` sets the guard in `plugin/lib/sampo/cli.py` (or `fmguard.py`) and change the condition from `small` to `small or profile.is_local`. Reuse the existing T-2878 bounce-back path, and add a "listed fixes" detector in the same place. — answered: rejected: same as line 1: the flipped default still asks a word list what the request means
- [x] rival approach: Detector in the guard: parse the final answer for enumerated fixes (numbered or bulleted "fix"/"bug" items, phrases like "the code needs these fixes") and compare with the run's edit tool-call count. If N>0 and edits==0, bounce with the message "you listed N fixes: make them". Put it in `plugin/lib… — answered: rejected: counting numbered 'fix' items in an answer is a pattern read of meaning; the model's own judgment of the request decides, and the answer's text only seeds the plan
- [x] rival approach: Gate on the request, not just the answer: classify the prompt as a change request (goal/resume exam prompts like "Gap analysis ... three real bugs" and "the code needs these fixes") and bounce any edit-free answer, with the numbered-list count as a bonus in the message. This is less brittle than pa… — answered: adopted: this is the plan's choice 1: the judgment is about the request, made by the model, cached; it now also decides after a RESEARCH plan (criterion 3)
- [x] rival approach: Config-driven: add a profile-level setting (e.g. `guard: always` for local profiles) rather than hardcoding profile checks, so the rule is visible and overridable. It touches the profile schema and `fm doctor`. — answered: rejected: no new setting (Non-goals); the rule is for every local profile and a setting nobody sets changes nothing
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4282 [FIX M, active, 3 steps] Sampo code gives up a whole local run on a plan FORM rule: exam s8-041 goal-rust-ea4f63…
- T-4358 [FIX M, planned, 5 steps] sampo code: the planner's rule for 'continue' no longer turns a goal request into a refusal to plan; the plan thinks where the acts do n…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: sampo code asks the model whether a request wants a change when a local planner answers it or plans it read-only, and asks again for a plan that makes the change; a second plan gets the slot's repairs, CLEAN and verifies that exit 1 on a match are allowed, and a run that still makes no change says so in a note and its closing event (T-4284)
TITLE: sampo code judges whether a request wants a change, and says when the change went unmade (T-4284)
LESSON: A bare except around a retry slot turns a checker's false positive into silence: catch the one no-valid-result error, and put the checker's own words in the note and the closing event.
NUMBERS: live, seed 8 goal scenarios, thinking off: the judgment said true on 2 of 2 read-only plans it met (s8-048 in progress); the exam arm with it is the main session's measure under T-4358
DOCS: docs/map/files-lib-1.md (the T-4284 line)
## Measurements
live, seed 8 goal scenarios, thinking off: the judgment said true on 2 of 2 read-only plans it met (s8-048 in progress); the exam arm with it is the main session's measure under T-4358
## Lessons
- A bare except around a retry slot turns a checker's false positive into silence: catch the one no-valid-result error, and put the checker's own words in the note and the closing event.
## Files touched
- plugin/tests/test_smith_small.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_code_close_scaffold.py
- plugin/tests/test_code.py
- docs/map/files-lib-1.md
- plugin/tests/test_smith_cards.py
