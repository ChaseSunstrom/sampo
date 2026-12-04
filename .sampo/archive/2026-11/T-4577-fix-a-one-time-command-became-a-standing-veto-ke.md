---
id: T-4577
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T17:23:07Z
updated: 2026-11-14T08:23:44Z
builder_model: haiku
base: ee1939a4cb36310267fe505db39fa5913e7d7bb0
base_tree: f4a73a22a829df50c5f49a3595c9a48ff13afdae
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T04:11:22Z
plan0_scope: []
builder_returned: 2026-11-14T06:27:15Z
lane_stop: merged 2026-11-14T07:43:52Z
verified: strong
unproven: [docs]
lane_verified: a7d107dc2956bf7635678da4a24e870df922abde
---
# FIX: a one-time command became a standing veto keyed on one common word: the user's…
## Raw request
> FIX: a one-time command became a standing veto keyed on one common word: the user's 2026-11-12 stop command was stored as a veto with a single key word, and on 2026-11-13 (after the user said to continue) it flagged a capture whose text held that word inside a quoted exam request. Whether a message is a standing no or a momentary command, and whether a later message lifts it, is the model's judgment when it is stored and when a later message arrives; a veto must not match on a single common word
## Interpretation
Reading 1 (chosen): core.add_veto stores a veto from a user message by a pattern (_VETO) and keeps up to three key words; core.veto_hits flags any later command or capture in which every key word starts a word. A one-time stop command of 2026-11-12 became a standing veto with ONE key word, and a day later, after the user had said to continue, it flagged a capture that only quoted that word. Three faults: (a) a momentary command ('stop everything now') is stored as a standing prohibition; (b) one common word is enough to match; (c) a later user message that resumes the work does not lift it. Wanted: (a) and (c) are the model's judgment, not a word list: when a message looks like a veto to the existing cheap check, the judge model Sampo already uses for message reading is asked once whether it is a standing prohibition or a command for now, and what action it prohibits; a command for now is acted on (pause) and not stored. When a user message arrives while vetoes are stored, the same single judgment says which stored vetoes it lifts (one call covers all, only when at least one veto is stored). (b) structural: a veto with fewer than two key words never matches by words alone; it is shown to the session as context instead of blocking. With no model reachable: store nothing new as standing from a one-clause stop command, and keep rule (b). Reading 2 (ruled out): widen the stop-word lists; that is the word-list reading of meaning the user has ruled out. Reading 3 (ruled out): drop vetoes; 'never push to main' must keep working.
## Assumptions (confidence)
## Acceptance criteria
- [x] a stop command for now is not stored as a standing veto, a real prohibition is stored with at least two key words, a later resume message lifts what it lifts by the judge's reading, and a one-word veto never blocks by words alone — verify with `python3 plugin/tests/run.py test_veto_judged`
## Non-goals
No new word list; no model call on a prompt where no veto pattern fired and none is stored; the user's sampo vetoes rm stays; an agent still cannot lift a user's veto.
## Approach (options → choice → why)
1) use what exists: add_veto, veto_hits, hooks' prompt path at the add_veto call, the judge call Sampo already makes on a user message (find it: the correction/steer reading in hooks.py and models.py; reuse its reply rather than adding a call where one is already made), vetoes.json. Measure: tests with a scripted judge: the 2026-11-12 shape (a stop command) is not stored; 'never push to main' is stored with at least two key words; a later 'continue' lifts a stored momentary veto; a one-word veto does not block a capture quoting the word. Likely outcome: stale stop commands no longer flag work; fails if: the judge is unreachable (then the offline rule above) or adds a call to every prompt (it must ride on a call already made, or run only when the pattern fired or a veto is stored). 2) expiry: every veto lapses after N hours unless said twice. Likely outcome: stale ones fade; fails if: a real 'never' lapses. 3) do less: only rule (b). Likely outcome: this incident fixed; fails if: two-word stop commands recur. Choice 1 (80%), with 3's rule inside it.
## Risks and rollback
Risk: the judge calls a real prohibition momentary and it is not stored; the session is told what was not stored and why, and sampo vetoes add stores it by hand. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read add_veto, veto_hits, the prompt hook's veto and steer path and the judge call already made there; failing tests in plugin/tests/test_veto_judged.py with a scripted judge; the judged store and lift; the two-word match rule; existing veto tests kept green; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-14T04:41:19Z steps 1/1 done
- git: worktree-agent-a26ba50a5d740aa2b; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_veto_judged.py, plugin/tests/test_autonomy_user.py, plugin/lib/sampo/core.py, docs/map/ops-2.md
## Docs impact
docs/map/ops-2.md (a "Vetoes read by the model" bullet).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_veto_judged 2>&1 | tail -30` → ✗ exit 1 · Ran 19 tests in 84.4s (5 jobs, 8 at a time; slowest: Offline 1s, Lifted 0s, Stored 0s; cpu 6.7 s; waited 76 s of 84 s wall for a slot (89%), 203 s summed over jobs) / FAILED (1 classes: test_veto_judged.Stored) [ran] [tree ee5fd2180524] [world c30dcdb9a4] (2026-11-14T04:16:55Z)
- (step 1) `python3 plugin/tests/run.py test_veto_judged` → exit 0 · Ran 3 tests in 10.8s (1 jobs, 8 at a time; slowest: Offline 1s; cpu 5.8 s); 16 more green in the cache / OK [ran] [tree 05cd304edf43] [world c30dcdb9a4] (2026-11-14T04:19:51Z)
- `python3 plugin/tests/run.py test_veto_judged` → ✗ exit 1 · Ran 26 tests in 21.5s (6 jobs, 8 at a time; slowest: Recoverable 1s, Lifted 1s, Stored 0s; cpu 8.3 s) / FAILED (6 classes: test_veto_judged.Offline, test_veto_judged.Recoverable, test_veto_judged.Lifted, test_veto_judged.Stored, test_veto_judged.OneWord, +1 more) (start tree + this task's tests) [ran] [tree f09f228eec12] [world c30dcdb9a4] (2026-11-14T05:32:12Z)
- `python3 plugin/tests/run.py test_veto_judged` → exit 0 · Ran 26 tests in 15.6s (6 jobs, 8 at a time; slowest: Offline 1s, Recoverable 1s, Calls 1s; cpu 7.5 s) / OK [ran] [tree f09f228eec12] [world c30dcdb9a4] (2026-11-14T05:32:12Z)
- (audit intent) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:55Z)
- (audit edge) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:55Z)
- (audit adversary) `read the builder's report, rule and tests against the request; reviewed at the lane tip after merging the trunk` → held: its test module green red-first; limits named in the report (T-4577: real-model path in the hook untested, lifts are parked and restorable; T-4606: a builder task's audit from a lane is refused loudly with the working command, not recorded; T-4595: re-plan branches by mocks) [tree 6ea1350f59cb] (2026-11-14T05:32:56Z)
- (audit intent) `re-read at the lane tip: the judge (veto_ask, veto_read) moved to hooks.py so the evidence core imports no model layer; storage stays in core; lifts park in a restorable list` → held: test_models.ModelRules and 705 tests in the touched, docs and guard modules green; real-model path in the hook exercised only with a scripted judge [tree 9900f2731067] (2026-11-14T06:27:21Z)
- (audit edge) `re-read at the lane tip: the judge (veto_ask, veto_read) moved to hooks.py so the evidence core imports no model layer; storage stays in core; lifts park in a restorable list` → held: test_models.ModelRules and 705 tests in the touched, docs and guard modules green; real-model path in the hook exercised only with a scripted judge [tree 9900f2731067] (2026-11-14T06:27:22Z)
- (audit adversary) `re-read at the lane tip: the judge (veto_ask, veto_read) moved to hooks.py so the evidence core imports no model layer; storage stays in core; lifts park in a restorable list` → held: test_models.ModelRules and 705 tests in the touched, docs and guard modules green; real-model path in the hook exercised only with a scripted judge [tree 9900f2731067] (2026-11-14T06:27:22Z)
- (audit intent) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:41Z)
- (audit edge) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:41Z)
- (audit adversary) `re-read at the lane tip after merging the trunk again (T-4606: the builder-task test class states why it reruns the verb checks; T-4577: judge in hooks.py, core model-free)` → held: its own module, test_suite_hygiene, test_models and test_map_room green on the merged tip [tree f4a73a22a829] (2026-11-14T07:14:41Z)
- (ac 1) `python3 plugin/tests/run.py test_veto_judged` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 8 at a time; slowest: ; cpu 3.2 s); 26 more green in the cache / OK [ran] [tree 780e6f01ccf1] [world c30dcdb9a4] (2026-11-14T07:45:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4073d3af1)` → as recorded before the merge, after lane tip 4073d3af1 [tree 780e6f01ccf1] (2026-11-14T07:45:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4073d3af1)` → as recorded before the merge, after lane tip 4073d3af1 [tree 780e6f01ccf1] (2026-11-14T07:45:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4073d3af1)` → as recorded before the merge, after lane tip 4073d3af1 [tree 780e6f01ccf1] (2026-11-14T07:45:22Z)
## Log
- 2026-11-13T17:23:07Z created
- 2026-11-14T03:38:34Z planned: it has criteria and steps
- 2026-11-14T04:10:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4577.builder.md
- 2026-11-14T04:11:22Z focused
- 2026-11-14T04:11:22Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T04:44:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T05:31:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T06:01:03Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 476 affected test module(s), failing test_models.ModelRules; blamed: bisection, 2 probe(s) of only test_models.ModelRules
        self.assertEqual({"fmmodels", "sampo.models"} & names, set(), mod)
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: Items in the first set but not the second:
    'sampo.models' : sampo/core.py
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.739s
    
    FAILED (failures=1)
    
      failed class: test_models.ModelRules
    
    Ran 9252 tests in 1287.3s (5021 jobs, 8 at a time; slowest: Rendered 130s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 93s, LeanKindGateHookDelay 44s; cpu 5506.3 s; waited 565 s of 1287 s wall for a slot (44%), 585 s summed over jobs); 427 more green in the cache
    
    FAILED (1 classes: test_models.ModelRules)
- 2026-11-14T06:27:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T07:43:52Z merged worktree-agent-a26ba50a5d740aa2b in merge train
- 2026-11-14T07:45:58Z done
- 2026-11-14T07:46:06Z committed ce6dc4e7f (1 file)
- 2026-11-14T07:46:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a26ba50a5d740aa2b
- 2026-11-14T08:23:44Z verified: the full suite is green on a7d107dc2, which contains a7d107dc2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-02: [costly] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: pending T-2625] Standing rule (MOONSHOT.md part B, for #3 Anticipati…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A one-time stop command is no longer stored as a standing veto, a veto needs two key words to match by words alone, and a resume message lifts vetoes by the model's reading (T-4577).
TITLE: A stop for now is no standing veto; vetoes need two key words and lift on resume (T-4577)
LESSON: A rule keyed on one common word will fire on any later mention of it, so a stored rule needs a structural floor (two matching words) plus a model reading of whether it was meant to stand.
NUMBERS: none: a behaviour fix with no metric; 766 tests in the touched and related modules, all green after the fixture change.
DOCS: docs/map/ops-2.md (a "Vetoes read by the model" bullet).
WHY-NOT-CAUGHT: none: no test covered a stored veto matching on a single common word, or a stop command read as standing; test_veto_judged now does.
## Measurements
none: a behaviour fix with no metric; 766 tests in the touched and related modules, all green after the fixture change.
## Why not caught
none: no test covered a stored veto matching on a single common word, or a stop command read as standing; test_veto_judged now does.
## Lessons
- A rule keyed on one common word will fire on any later mention of it, so a stored rule needs a structural floor (two matching words) plus a model reading of whether it was meant to stand.
## Files touched
- plugin/tests/test_veto_judged.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_autonomy_user.py
- docs/map/ops-2.md
- plugin/tests/test_steering.py
- plugin/lib/sampo/cli.py
