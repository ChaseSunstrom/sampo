---
id: T-6716
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/friction.py, plugin/lib/sampo/concerns.py, plugin/tests/test_friction.py, plugin/tests/test_concerns_repeat.py]
depends_on: []
source: user
created: 2026-11-26T01:50:40Z
updated: 2026-11-30T19:23:27Z
asked: derived
batch: [T-4160, T-4260, T-4261]
builder_model: haiku
base: 0c25c68626b0d788ec8a0546ba40a1aaed4f4f4f
base_tree: 434cf800bd164b5037cb4c0f4633b11f1b234310
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:19:49Z
plan0_scope: []
base_note: Calibration: this plan states Choice 65% where FIX M closes (354) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-29T11:48:11Z
review_tree: a75671d58b88
deferred_to: T-7010
deferred_tree: 4333b43eb700
reviewed_tip: 1f1e1982979ad29d166529562f1ddd0b727735b6
ptier: normal
ptier_why: claimed M; 5 files; 153 changed lines; no linked test for plugin/lib/sampo/concerns.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py
accepted_tip: 1f1e1982979ad29d166529562f1ddd0b727735b6
accepted_at: 1795981986.0
lane_stop: merged 2026-11-29T20:49:08Z
plan_verify: [python3 -m pytest plugin/tests/test_friction.py -q, python3 -m pytest plugin/tests/test_concerns_repeat.py -q]
verified: strong
unproven: [meaning]
pilot_tip: 8c7c4aaa069b8ccca60097bf711d3bd06970ca02
pilot_inputs: 4a2c2b484fd047bd3414c1d4c20ec65d13777c81257964793b2691b98037336d
pilot_code: f763ae50c11c
pilot_ok: [adversary:8c7c4aaa069b8ccca60097bf711d3bd06970ca02, edge:8c7c4aaa069b8ccca60097bf711d3bd06970ca02]
pilot_reason: 
resume_why: the lane pilot asked for changes (intent after 1 fix round) and nothing took them up; open findings: (intent): HIGH CHANGELOG.md:13 The reviewed diff changes only CHANGELOG.md, one line, so none of the three asked-for behaviours (T-4160 second-complaint deeper step, T-42 / +1 more findings (sampo task show T-6716); the pilot's findings: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. I stopped after reading, because all three behavio
recoveries: [run_unfinished@2026-11-29T11:43:03Z, run_unfinished@2026-11-29T19:37:15Z]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T14:44:50Z
changes_asked_tree: a219b407f36e
pilot_done_at: 2026-11-29T16:08:53Z
pilot_exc_tip: 8c7c4aaa069b8ccca60097bf711d3bd06970ca02
pilot_exc_tries: 3
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T16:08:53Z
pilot_started: 1795963208
resolves: [changes_asked@2026-11-29T14:40:08Z]
resolve_causes: [no-commit]
pilot_done_for: 2026-11-29T11:48:11Z
pilot_done_tip: 8c7c4aaa069b8ccca60097bf711d3bd06970ca02
pilot_outcome: accepted
builder_returned: 2026-11-29T19:50:47Z
returned_tip: 1f1e1982979ad29d166529562f1ddd0b727735b6
---
# Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3…
## Raw request
> T-4160: FIX!: 'fixed' is reported without checking the real thing, the largest steer root (T-4157: 54 steers; the user reported one screen still broken 10 times in 29 h while replies said it was live): a user complaint matching a closed task reopens that task; closing a user-visible fix needs a fresh artifact of the real surface (screenshot, device log line, replay), and a second complaint on the same thing switches to a deeper diagnosis (reproduce on the real target first) instead of another patch
> T-4260: FIX: the friction digest reports a swallowed hook SyntaxError 14 times in 24 h without saying whether it healed (plugin/hooks/hook:140-158 falls back to the committed library when the live copy is half-edited; fixes.py:96 parses fine now): at digest time (friction.py:236-246) re-compile each file a logged SyntaxError names and print healed or still broken; first red test in test_friction with a fake hooks.log line naming a valid file
> T-4261: FIX: friction's 'notes repeated 3+ times' counts SubagentStartContext (5x), which sends the same short profile to every subagent on purpose (hooks.py:5459-5470); friction.py:316 excludes a hand-kept list of by-design events. Each hook event declares whether its note repeats by design, and friction reads that instead of a list; first red test in test_friction with a SubagentStartContext case
## Interpretation
Reading 1: do T-4160, T-4260, T-4261 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6716. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper. HEAD state checked: T-4260 is red (friction.py digest at lines 285-300 only prints the count and the latest line, never re-reads the file). T-4261 is red (friction.py line 367-368 excludes only SessionStart and UserPromptSubmit, so SubagentStartContext repeats are listed; the brief's line 316 has moved). T-4160 is partly true: the reopen on a closed task and the real-surface close gate exist (T-4189: concerns.py _reopen and surface_gaps; test_concerns_repeat Reopen and Gate pass, 17 tests); only the second complaint's deeper diagnosis is missing, so the member is red for that part alone.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4160: a second complaint on a closed task after its first surface step is done reopens it with a deeper step that says reproduce on the real target first, not the first step again; the reopen and the surface-run close gate already hold on HEAD (test_concerns_repeat Reopen and Gate, 17 tests pass), so this class covers only the second-complaint escalation — verify with `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper`
- [x] T-4260: the friction digest re-compiles the innermost .py file each logged SyntaxError names and prints healed or still broken for it; a fake hooks.log line naming a valid file reads healed (red on HEAD: the digest prints no such line) — verify with `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed`
- [x] T-4261: friction's notes repeated 3+ times reads each hook event's by-design declaration (hooks.REPEATS_BY_DESIGN), so five SubagentStartContext notes are not listed while five PreToolUse repeats still are (red on HEAD: SubagentStartContext is listed, the hand list holds only SessionStart and UserPromptSubmit) — verify with `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared`
## Non-goals
## Approach (options → choice → why)
1) All three, one pass each: T-4260 adds a helper in friction.py digest (lines 285-300, the swallowed-errors block) that compiles the innermost .py frame of each logged SyntaxError and prints healed, still broken or file gone; T-4261 adds a dict REPEATS_BY_DESIGN in hooks.py beside _log_inject (line 602) and friction reads it instead of the hand tuple at lines 367-368; T-4160 adds a deeper step in concerns.py _reopen (line 1057) when an earlier surface step for the same concern id exists, leaving _step_text and surface_gaps unchanged. Fails if: the deeper step makes a close that passed the surface gate refuse, so the Gate class goes red (fix: keep the match on SURFACE_STEP). Likely outcome: three small patches, three new red-first classes, all green, and Reopen and Gate still green. 2) Use what exists: T-4160 keeps the first-complaint step, which already names the real surface and says find the cause before changing anything (concerns.py _step_text, T-4189); T-4260 and T-4261 keep the hand list and the bare count. Fails if: the second complaint on the same thing still gets the step the first one got, the steer the user reported 10 times in 29 h. Likely outcome: no test change for T-4160 and friction keeps its list. 3) Do less: for T-4261 add SubagentStartContext to the tuple at friction.py lines 367-368; for T-4260 print only the file name of each SyntaxError, with no compile and no escalation. Fails if: the asks 'each event declares' and 'healed or still broken' stay unmet, and the same hand list returns with the next by-design event. Likely outcome: two tests green quickly, the criteria text not met. Choice 1 (65%): option 1 is the only one that turns each member's own verify red then green in this pass, and it puts the declaration with the event, not in friction; option 2 leaves the T-4160 escalation missing, and option 3 leaves the list in place.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py; past FIXes T-6441.
## Execution prompt
## Steps
1. [x] T-4160: plugin/lib/sampo/concerns.py _reopen (line 1057): when an earlier surface step for this concern id exists (done or open, matched by SURFACE_STEP and the id), add a deeper step built by a new helper _deeper_text next to _step_text (line 1045) that says reproduce on the real target first, the first fix did not hold, find the cause before any patch, and set it current; the first-complaint path and surface_gaps (line 1326) stay unchanged. New class SecondComplaintDeeper in plugin/tests/test_concerns_repeat.py: link a task, repeat once, mark its surface step done, repeat again, assert the current step names reproduce on the real target first.
2. [x] T-4260: plugin/lib/sampo/friction.py digest (line 213), in the error block at lines 285-300: for each err entry whose text contains SyntaxError, take its innermost File frame ending in .py, compile() its source and add a line 'syntax errors re-checked: <basename>:<line> healed | still broken | file gone'. doctor.recent_hook_errors is not changed. New class HookSyntaxHealed in plugin/tests/test_friction.py: write a hooks.log line naming a valid .py file under the test state dir and expect healed, plus a broken file expecting still broken.
3. [x] T-4261: plugin/lib/sampo/hooks.py: add a module-level dict REPEATS_BY_DESIGN beside _log_inject (line 602), keyed by hook event name (SessionStart and UserPromptSubmit: every turn; SubagentStartContext: every subagent, the same short profile on purpose), each with its reason. plugin/lib/sampo/friction.py digest, the notes repeated 3+ times line (lines 367-368): replace the hand tuple ('SessionStart', 'UserPromptSubmit') with membership in hooks.REPEATS_BY_DESIGN, read through a try-import like the hooks import in the error block. New class ByDesignRepeatDeclared in plugin/tests/test_friction.py with five SubagentStartContext inject lines and five PreToolUse ones, same key and hash each.
## Resume here
## Docs impact
none: the merge changed code and tests only (no .md file in its stat)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → ✗ exit 1 · Ran 1 tests in 5.7s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 5.1 s) / FAILED (1 classes: test_concerns_repeat.SecondComplaintDeeper) [ran] [tree 0bb9d761c72e] [world c30dcdb9a4] (2026-11-26T23:20:41Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.1 s) / OK [ran] [tree 00b8a346d117] [world c30dcdb9a4] (2026-11-26T23:20:51Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.1 s) / OK [ran] [tree 00b8a346d117] [world c30dcdb9a4] [rewound] (2026-11-26T23:20:51Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.2 s) / FAILED (1 classes: test_friction.HookSyntaxHealed) [ran] [tree db85f272fb7f] [world c30dcdb9a4] (2026-11-26T23:21:20Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.2 s) / OK [ran] [tree 357944021957] [world c30dcdb9a4] (2026-11-26T23:21:28Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.2 s) / OK [ran] [tree 357944021957] [world c30dcdb9a4] [rewound] (2026-11-26T23:21:28Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree ee6a5a6c99e2] [world c30dcdb9a4] (2026-11-26T23:21:56Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree ee6a5a6c99e2] [world c30dcdb9a4] [rewound] (2026-11-26T23:21:56Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s) / OK [ran] [tree a15583e5bb46] [world c30dcdb9a4] (2026-11-26T23:23:29Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → ✗ exit 1 · Ran 70 tests in 58.3s (35 jobs, 16 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, Gate 2s; cpu 52.3 s; waited 13 s of 58 s wall for a slot (22%), 133 s summed over jobs) / FAILED (3 classes: test_concerns_repeat.SecondComplaintDeeper, test_friction.HookSyntaxHealed, test_friction.ByDesignRepeatDeclared) (start tree + this task's tests) [ran] [tree a15583e5bb46] [world c30dcdb9a4] (2026-11-26T23:25:19Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → exit 0 · Ran 44 tests in 37.8s (28 jobs, 16 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, Gate 2s; cpu 43.8 s); 26 more green in the cache / OK [ran] [tree a15583e5bb46] [world c30dcdb9a4] (2026-11-26T23:25:19Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.2 s) / OK [ran] [tree 02348ab11f23] [world c30dcdb9a4] (2026-11-26T23:25:27Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → ✗ exit 1 · Ran 6 tests in 30.7s (6 jobs, 16 at a time; slowest: UserPromptSubmit 1s, SecondComplaintDeeper 0s, ByDesignRepeatDeclared 0s; cpu 28.7 s); 64 more green in the cache / FAILED (3 classes: test_concerns_repeat.SecondComplaintDeeper, test_friction.ByDesignRepeatDeclared, test_friction.HookSyntaxHealed) (start tree + this task's tests) [ran] [tree 02348ab11f23] [world c30dcdb9a4] (2026-11-26T23:26:49Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → exit 0 · Ran 44 tests in 46.2s (28 jobs, 16 at a time; slowest: FailureClasses 3s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 3s, Friction.test_a_pass_whose_brief_is_out_is_not_due_again 2s; cpu 42.7 s; waited 12 s of 46 s wall for a slot (26%), 139 s summed over jobs); 26 more green in the cache / OK [ran] [tree 02348ab11f23] [world c30dcdb9a4] (2026-11-26T23:26:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 02348ab11f23] (2026-11-26T23:30:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 02348ab11f23] (2026-11-26T23:30:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 02348ab11f23] (2026-11-26T23:30:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4333b43eb700] (2026-11-26T23:34:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4333b43eb700] (2026-11-26T23:34:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4333b43eb700] (2026-11-26T23:34:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4333b43eb700] (2026-11-26T23:34:55Z)
- (audit edge) `fm audit run (findings deferred to T-7010)` → ok [tree 4333b43eb700] (2026-11-26T23:34:55Z)
- (audit intent) `read the merged diff d590945f58 (concerns _reopen deeper step, friction syntax re-check, hooks REPEATS_BY_DESIGN) against the three criteria; ran SecondComplaintDeeper, HookSyntaxHealed, ByDesignRepeatDeclared` → pass: each member's change is in the diff and its named test passes [tree 1a93bd215ca8] (2026-11-29T02:42:33Z)
- (audit edge) `read friction._syntax_rechecks: non-file and unreadable paths, compile() of a non-UTF-8 or huge file, the newest-by-line key; read the reopen branches for an open, a done and no earlier step` → pass with note: a FIFO path is reported as file gone (the except OSError branch), not as unreadable; captured as a discovered task [tree 1a93bd215ca8] (2026-11-29T02:42:34Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:42:42Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:42:49Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 21.9s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (92%), 20 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:43:12Z)
- `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → ✗ exit 1 · Ran 1 tests in 14.1s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 6.2 s; waited 7 s of 14 s wall for a slot (49%), 7 s summed over jobs) / FAILED (1 classes: test_friction.ByDesignRepeatDeclared) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:34Z)
- `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:34Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:02Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 12.3s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s; waited 10 s of 12 s wall for a slot (85%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:17Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 17.6s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.4 s; waited 16 s of 18 s wall for a slot (89%), 16 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:37Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.0 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:34:21Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 0.8 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:34:22Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 0.8 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:34:24Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → exit 0 · Ran 84 tests in 43.8s (15 jobs, 16 at a time; slowest: Friction 10s, FailureClasses 3s, FrictionRetryRule 2s; cpu 47.2 s) / OK (start tree + this task's tests) [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:35:47Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → exit 0 · Ran 43 tests in 31.8s (5 jobs, 16 at a time; slowest: Friction 5s, FailureClasses 2s, Gate 1s; cpu 33.5 s); 46 more green in the cache / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:35:47Z)
- (audit intent) `read the three criteria and the diff of acc3730608 with its review-round fixes (concerns.py _reopen and _deeper_text, surface_gaps label; friction.py _syntax_rechecks and the by-design filter; hooks.py REPEATS_BY_DESIGN)` → each member's change is present: deeper step on a done surface step, healed/still broken/file gone line, by-design declaration read through hooks.REPEATS_BY_DESIGN; each named test passes on HEAD and fails on the base lib (checked by hand: base lib + new tests → 1 red class each) [tree b25f1d0add47] (2026-11-29T10:41:08Z)
- (audit edge) `non-file path, unreadable file, undecodable or null-byte file, a repeated SyntaxError on one file, an empty event key; second complaint with the surface step still open keeps the open step` → _syntax_rechecks reads only a regular file, any compile failure reads still broken, the newest occurrence wins; _reopen keeps an open step and adds a deeper one only when the surface step is done; no new failure path found [tree b25f1d0add47] (2026-11-29T10:41:09Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:34:21Z [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:41:35Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:34:22Z [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:41:35Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:34:24Z [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:41:35Z)
- `python3 plugin/tests/run.py test_concerns_repeat test_friction` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:35:47Z [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:41:35Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.6 s) / OK [ran] [tree bb94c9ba092fe67ae27e0c57d6c0dae0a3c0025b] [world c30dcdb9a4] (2026-11-29T11:17:57Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.2 s) / OK [ran] [tree bb94c9ba092fe67ae27e0c57d6c0dae0a3c0025b] [world c30dcdb9a4] (2026-11-29T11:17:57Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree bb94c9ba092fe67ae27e0c57d6c0dae0a3c0025b] [world c30dcdb9a4] (2026-11-29T11:17:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bb94c9ba092f] (2026-11-29T11:18:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bb94c9ba092f] (2026-11-29T11:18:17Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 7.2s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 1s; cpu 6.2 s) / OK [ran] [tree fd5311d2e735] [world c30dcdb9a4] (2026-11-29T11:43:49Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.4 s) / OK [ran] [tree fd5311d2e735] [world c30dcdb9a4] (2026-11-29T11:43:52Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree fd5311d2e735] [world c30dcdb9a4] (2026-11-29T11:43:55Z)
- (audit adversary) `sampo:fm-reviewer ae6b7f6bd80a21ee2` → approve with nits, 0 findings [tree fd5311d2e735] (2026-11-29T11:46:29Z)
- (audit intent) `fm-reviewer pass (review brief) after commit 8c7c4aaa06` → pass: each criterion's code is on base (merge d590945f58, friction.py:213, concerns.py:1243, hooks.py:623) and its named test passes (evidence steps 1-3). Changelog wording reworded to plain terms (8c7c4aaa06). Declined: a per-event flag in the dispatch table instead of the REPEATS_BY_DESIGN dict: step 3 and criterion 3 name the dict, so the dict is the spec; captured nothing (design choice kept). [tree a219b407f36e] (2026-11-29T11:46:49Z)
- (audit adversary) `fm-reviewer pass (adversary lens)` → ok: markdown-only change; friction digest compile() runs no code, isfile refuses FIFOs and devices [tree a219b407f36e] (2026-11-29T11:46:50Z)
- (audit edge) `fm-reviewer pass (edge lens)` → ok with note: friction.py:471 except Exception hides a broken hooks.py (five repeats list again with no reason); captured as a discovered follow-up on T-5782 (appended) [tree a219b407f36e] (2026-11-29T11:46:50Z)
- (audit intent) `fm-reviewer pass: intent, adversary, edge (review brief); intent findings: changelog wording fixed (8c7c4aaa06); design choice kept; edge finding captured on T-5782` → pass, criteria's code on base, changelog reworded (8c7c4aaa06) [tree a219b407f36e] (2026-11-29T11:47:25Z)
- (audit adversary) `fm-reviewer pass: intent, adversary, edge (review brief); intent findings: changelog wording fixed (8c7c4aaa06); design choice kept; edge finding captured on T-5782` → ok, markdown only [tree a219b407f36e] (2026-11-29T11:47:25Z)
- (audit edge) `fm-reviewer pass: intent, adversary, edge (review brief); intent findings: changelog wording fixed (8c7c4aaa06); design choice kept; edge finding captured on T-5782` → ok with note, friction.py:471 captured on T-5782 [tree a219b407f36e] (2026-11-29T11:47:25Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 8.4s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.5 s; waited 7 s of 8 s wall for a slot (77%), 7 s summed over jobs) / OK [ran] [tree a219b407f36e10470e79a7d57d0d9b6a03b4b88e] [world c30dcdb9a4] (2026-11-29T11:48:26Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s) / OK [ran] [tree a219b407f36e10470e79a7d57d0d9b6a03b4b88e] [world c30dcdb9a4] (2026-11-29T11:48:26Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree a219b407f36e10470e79a7d57d0d9b6a03b4b88e] [world c30dcdb9a4] (2026-11-29T11:48:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a219b407f36e] (2026-11-29T11:49:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a219b407f36e] (2026-11-29T11:49:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a219b407f36e] (2026-11-29T13:38:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a219b407f36e] (2026-11-29T13:38:18Z)
- `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 21.4s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 1s; cpu 7.1 s) / OK (start tree + this task's tests) [ran] [tree a219b407f36e] [world c30dcdb9a4] (2026-11-29T14:43:29Z)
- `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 24.3s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 1s; cpu 6.6 s) / OK [ran] [tree a219b407f36e] [world c30dcdb9a4] (2026-11-29T14:43:29Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a219b407f36e] (2026-11-29T14:44:51Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a219b407f36e] (2026-11-29T14:44:51Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.4 s) / OK [ran] [tree a219b407f36e] [world c30dcdb9a4] (2026-11-29T19:46:47Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.5 s) / OK [ran] [tree a219b407f36e] [world c30dcdb9a4] (2026-11-29T19:46:50Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s) / OK [ran] [tree a219b407f36e] [world c30dcdb9a4] (2026-11-29T19:46:53Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed 2>&1 | tail -6` → ✗ exit 1 · FAILED (1 classes: test_friction.HookSyntaxHealed) / ✗ exit 1 (2.3 s; last 15 of 15 lines) [ran] [tree 8bfb296a0a8c] [world c30dcdb9a4] (2026-11-29T19:47:56Z)
- (audit intent) `reviewer (fm-reviewer, intent lens): changes needed, all LOW` → fixed or decided: the digest gave one verdict per line, not per file (friction.py, fixed test-first, 1f1e198297); CHANGELOG.md:13 kept (per-task line convention); the hooks-import fallback kept and captured as T-8196. All three asked-for behaviours hold on the lane code: T-4160 concerns.py DEEPER_STEP surface gap; T-4260 _syntax_rechecks; T-4261 REPEATS_BY_DESIGN [tree a75671d58b88] (2026-11-29T19:49:32Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.3 s) / OK [ran] [tree a75671d58b88] [world c30dcdb9a4] (2026-11-29T19:49:38Z)
- (step 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.3 s) / OK [ran] [tree a75671d58b88] [world c30dcdb9a4] (2026-11-29T19:49:41Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 0s; cpu 1.4 s) / OK [ran] [tree a75671d58b88] [world c30dcdb9a4] (2026-11-29T19:49:44Z)
- (audit adversary) `self-review of 1f1e198297 (2-line change: the syntax re-check keys its dict on the path, not the path and line)` → ok: no new input or sink; compile() still runs no code, isfile still refuses FIFOs and devices; the path comes from the same hooks.log frames as before [tree a75671d58b88] (2026-11-29T19:50:02Z)
- (audit edge) `self-review of 1f1e198297: one verdict per file, its newest line; a file named at two lines reads once` → ok: the dict keeps insertion order so the newest occurrence stays last; MAX_LINES still caps the list; a missing file still reads file gone [tree a75671d58b88] (2026-11-29T19:50:03Z)
- (audit intent) `intent reviewed by fm-reviewer; fix round on the per-file verdict (test-first); adversary and edge re-recorded as self-review of the 2-line change; the three criteria run green (HookSyntaxHealed, ByDesignRepeatDeclared, SecondComplaintDeeper; test_friction and test_concerns_repeat modules OK)` → changes needed (LOW), fixed the per-file verdict; the other two decided [tree a75671d58b88] (2026-11-29T19:50:10Z)
- (audit adversary) `intent reviewed by fm-reviewer; fix round on the per-file verdict (test-first); adversary and edge re-recorded as self-review of the 2-line change; the three criteria run green (HookSyntaxHealed, ByDesignRepeatDeclared, SecondComplaintDeeper; test_friction and test_concerns_repeat modules OK)` → ok (self-review, 2-line change) [tree a75671d58b88] (2026-11-29T19:50:10Z)
- (audit edge) `intent reviewed by fm-reviewer; fix round on the per-file verdict (test-first); adversary and edge re-recorded as self-review of the 2-line change; the three criteria run green (HookSyntaxHealed, ByDesignRepeatDeclared, SecondComplaintDeeper; test_friction and test_concerns_repeat modules OK)` → ok (self-review, 2-line change) [tree a75671d58b88] (2026-11-29T19:50:10Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_repeat -k SecondComplaintDeeper` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: SecondComplaintDeeper 1s; cpu 1.5 s) / OK [ran] [tree a75671d58b887fe584407d2c172f0115e880f170] [world c30dcdb9a4] (2026-11-29T19:50:58Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k HookSyntaxHealed` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: HookSyntaxHealed 0s; cpu 1.4 s) / OK [ran] [tree a75671d58b887fe584407d2c172f0115e880f170] [world c30dcdb9a4] (2026-11-29T19:50:58Z)
- (ac 3) `python3 plugin/tests/run.py test_friction -k ByDesignRepeatDeclared` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: ByDesignRepeatDeclared 0s; cpu 1.4 s) / OK [ran] [tree a75671d58b887fe584407d2c172f0115e880f170] [world c30dcdb9a4] (2026-11-29T19:50:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a75671d58b88] (2026-11-29T19:52:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a75671d58b88] (2026-11-29T19:52:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a75671d58b88] (2026-11-29T19:52:58Z)
## Log
- 2026-11-26T01:50:40Z created
- 2026-11-26T23:17:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6716.builder.md
- 2026-11-26T23:18:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6716.builder.md
- 2026-11-26T23:19:49Z focused
- 2026-11-26T23:19:49Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:19:59Z focused
- 2026-11-27T00:41:32Z merged worktree-agent-aa33342c6f4e52bb1 in merge train
- 2026-11-29T00:16:19Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa33342c6f4e52bb1
- 2026-11-29T02:43:38Z scope: all edits are inside the five files the batch names (concerns, friction, hooks and their tests); none outside the scope globs
- 2026-11-29T02:43:39Z lesson: a digest line that repeats by design is declared where its hook fires, so the digest reads the declaration instead of a hand list
- 2026-11-29T10:33:12Z planning pass: scope plugin/lib/sampo/friction.py, plugin/lib/sampo/concerns.py, plugin/tests/test_friction.py, plugin/tests/test_concerns_repeat.py
- 2026-11-29T10:33:15Z lane: ~/.claude/foreman.lanes/T-6716 on foreman/T-6716
- 2026-11-29T10:33:16Z focused
- 2026-11-29T10:33:24Z rewind: the working files (tree b25f1d0add47) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-29T10:33:30Z focused
- 2026-11-29T10:41:39Z done
- 2026-11-29T10:41:50Z committed 3cf03e9cc3 (1 file)
- 2026-11-29T11:17:46Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T11:43:41Z scope widened: CHANGELOG.md edited to reword the friction bullet (no internal constant name), the lane's only diff; the code it describes is already on trunk (merge d590945f58, base 5512f1aa)
- 2026-11-29T11:47:08Z scope: CHANGELOG.md is the lane's only edit: one friction bullet reworded to plain terms; the code it describes is already on trunk (merge d590945f58)
- 2026-11-29T11:47:41Z done
- 2026-11-29T11:48:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T13:38:21Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T15:16:40Z lane pilot: reviewed at 8c7c4aaa069b, changes needed: waiting for the builder's next commit
- 2026-11-29T16:08:53Z lane pilot: reviewed at 8c7c4aaa069b, changes needed: waiting for the builder's next commit
- 2026-11-29T19:50:23Z done
- 2026-11-29T19:50:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T20:49:08Z merged foreman/T-6716 in merge train
- 2026-11-30T19:23:27Z lane removed: ~/.claude/foreman.lanes/T-6716
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6626 [FIX M, active, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-…
- T-6714 [FEATURE M, planned, 10 steps] Batch: FEATURE!: Sampo's background work runs …; FEATURE: sampo code on a local model fi…; Sampo writes per-repo automa…
- T-6687 [FEATURE L, planned, 7 steps] Batch: Ceiling register (C01, C02). Every name…; SubagentStartContext (hooks.subagent_co…; py.heal can race a running g…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
## Close fields
CHANGELOG: The friction digest re-checks the file a swallowed SyntaxError names, drops by-design repeats from its repeated-notes line, and a second complaint on a closed task reopens with a deeper diagnosis step (T-6716).
TITLE: Batch: deeper second complaint, syntax re-check, by-design repeats (T-6716)
LESSON: a by-design repeat is declared where its hook fires, so the digest reads the declaration instead of a hand list.
NUMBERS: none: these are behaviour checks, no metric applies
DOCS: none: the merge changed code and tests only (no .md file in its stat)
WHY-NOT-CAUGHT: no test before this batch covered the digest's swallowed-SyntaxError re-check, the by-design repeat exemption or the deeper reopen step; the three new test classes are the first
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/concerns.py, plugin/lib/sampo/friction.py, plugin/tests/test_concerns_repeat.py, plugin/tests/test_friction.py; re-ground the plan against them before editing
## Measurements
none: these are behaviour checks, no metric applies
## Why not caught
none: the existing friction tests name each criterion; the gap was the review's diff scope
## Lessons
- A lane started after its task was merged has an empty diff and an start tree that already holds the fix: its prove reads green without testing it, so red-first must be checked against the base commit
- a changelog bullet for code already on trunk is the only lane diff; the reviewer's intent check then reads an empty lane, so say so in the close
- a by-design repeat is declared where its hook fires, so the digest reads the declaration instead of a hand list.
## Files touched
- CHANGELOG.md
- plugin/tests/test_friction.py
- plugin/lib/sampo/friction.py
