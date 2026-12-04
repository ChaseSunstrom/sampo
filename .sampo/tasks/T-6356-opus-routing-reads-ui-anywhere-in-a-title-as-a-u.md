---
id: T-6356
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-25T09:32:50Z
updated: 2026-11-29T02:51:13Z
asked: derived
builder_model: haiku
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T09:50:35Z
plan0_scope: [plugin/lib/sampo/lanes.py]
local_escalated: 2026-11-25T09:50:39Z
base: 5641cceb1860b844d91f79b6ccd64b5060a6d192
base_tree: 69998448cbf6fce3a6ea092395185ad7920fec2a
recoveries: [run_unfinished@2026-11-25T20:26:01Z, run_unfinished@2026-11-25T23:40:20Z]
run_kept: ~/.claude/foreman.lanes/T-6356
pilot_for: tip:a13740d953309be16c876106d5ebdf913f55e678
review_tree: eb547f5a02b7
inferred_deps: [T-6187]
inferred_why: T-6187: named in its request
reviewed_tip: ddf09675764a589e0214c0d6e5ef9d513b8b19f0
ptier: small
ptier_why: claimed S
accepted_tip: ddf09675764a589e0214c0d6e5ef9d513b8b19f0
accepted_at: 1795737266.4
pilot_outcome: accepted
pilot_done_for: tip:a13740d953309be16c876106d5ebdf913f55e678
pilot_done_tip: a13740d953309be16c876106d5ebdf913f55e678
pilot_done_at: 2026-11-26T23:54:28Z
lane_stop: merged 2026-11-27T00:31:48Z
resume_why: its builder stopped with nothing running in its lane for 6.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
---
# Opus routing reads 'UI' anywhere in a title as a UI purpose: T-6187 (hand closes; its title counts '11: a UI screenshot') was briefed on opus; art_purpose must need a screen, style or panel file in the task's scope or diff, not a title word
## Raw request
> Opus routing reads 'UI' anywhere in a title as a UI purpose: T-6187 (hand closes; its title counts '11: a UI screenshot') was briefed on opus; art_purpose must need a screen, style or panel file in the task's scope or diff, not a title word
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task whose title merely mentions UI or a screenshot but whose scope and criteria touch no screen, style, mod or panel file routes to haiku; a task scoped to site/*.css or a mod's .tsx with a look request still routes to opus — verify with `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: ArtPurposeNeedsScreenFiles red on trunk (T-6187's title routes to opus)
2. [x] art_purpose: ui_request on the title AND a screen file in scope/criteria paths (site/, mods/, *.css, *.tsx, *.html, panels specs); else ''; NUMBERS: how many of the last 200 briefs the old rule sent to opus that the new one sends to haiku
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 1.8 s) / OK [ran] [tree d7b6ac005c3b] [world c30dcdb9a4] (2026-11-25T20:22:16Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 1.7 s) / OK [ran] [tree d7b6ac005c3b] [world c30dcdb9a4] (2026-11-25T20:22:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 1.7 s) / OK [ran] [tree d7b6ac005c3b] [world c30dcdb9a4] (2026-11-25T23:41:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d7b6ac005c3b] (2026-11-26T23:53:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d7b6ac005c3b] (2026-11-26T23:53:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree eb547f5a02b7] (2026-11-26T23:54:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree eb547f5a02b7] (2026-11-26T23:54:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree eb547f5a02b7] (2026-11-26T23:54:13Z)
- `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → ✗ exit 1 · Ran 7 tests in 5.7s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 5.4 s) / FAILED (1 classes: test_lanes.ArtPurposeNeedsScreenFiles) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:20Z)
- `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 1.6 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 7 tests in 22.7s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 2.0 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:46:55Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 7 tests in 6.3s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 2.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:03Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 7 tests in 13.2s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 2.1 s; waited 10 s of 13 s wall for a slot (76%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:18Z)
- (audit self) `Read the merged lanes.py diff (3d179ea0b5 vs its first parent): _SCREEN_FILE matches a screen, style, mod or panel directory or a css/tsx/html/svg/vue/svelte file or a panel-named file; art_purpose returns the UI purpose only when the title's purpose holds AND a scope path or a path the acceptance criteria cite matches; the symbol-form scope entries are reduced to their file. Ran ArtPurposeNeedsScreenFiles: 7 tests OK (AC and steps 1-2).` → pass: no defect; note: the merge title says scope or diff, the code reads scope and acceptance-criteria paths only (no diff exists at brief time), which matches the code's docstring [tree 1a93bd215ca8] (2026-11-29T02:47:25Z)
- `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → ✗ exit 1 · Ran 7 tests in 8.4s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 6.9 s) / FAILED (1 classes: test_lanes.ArtPurposeNeedsScreenFiles) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:13Z)
- `python3 plugin/tests/run.py test_lanes -k ArtPurposeNeedsScreenFiles` → exit 0 · Ran 7 tests in 2.3s (1 jobs, 16 at a time; slowest: ArtPurposeNeedsScreenFiles 1s; cpu 2.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:51:13Z)
## Log
- 2026-11-25T09:32:50Z created
- 2026-11-25T09:47:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6356.builder.md
- 2026-11-25T09:50:22Z lane: ~/.claude/foreman.lanes/T-6356 on foreman/T-6356
- 2026-11-25T09:50:23Z local builder started: sampo code on jarvis in ~/.claude/foreman.lanes/T-6356
- 2026-11-25T09:50:35Z focused
- 2026-11-25T09:50:35Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T09:50:38Z local builder stopped: sampo code ended 1
- 2026-11-25T09:50:39Z local builder escalated (abstain: the run ended 1): a Claude builder takes the lane with the local diff and notes
- 2026-11-25T09:50:40Z builder stopped: lane ~/.claude/foreman.lanes/T-6356 removed, work kept on foreman/T-6356
- 2026-11-25T09:50:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6356.builder.md
- 2026-11-25T09:50:45Z Claude builder launch (the new brief): Agent — subagent_type: "sampo:fm-builder", isolation: "worktree", model: "haiku", effort: "low", prompt: "Read ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6356.builder.md and work the task it describes."
- 2026-11-25T20:17:39Z lane: ~/.claude/foreman.lanes/T-6356 on foreman/T-6356
- 2026-11-25T20:17:47Z focused
- 2026-11-25T20:17:52Z focused
- 2026-11-25T20:25:16Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-25T20:25:16Z steer: scope widened to plugin/tests/test_lanes.py: the ArtPurposeNeedsScreenFiles tests live in the module's own class (T-6356 step 1 red test)
- 2026-11-25T20:25:34Z built a13740d95: ArtPurposeNeedsScreenFiles 6 tests (3 red on trunk, green now); HaikuDefault green; NUMBERS last 200 briefs: old opus 8, new 4, 4 flip to haiku; test_lanes 682/683, the RedFirst late failure is on base 32c967bb6 too (captured T-6527); ready for main-thread review and finish
- 2026-11-25T21:19:15Z lane pilot: its builder has not returned
- 2026-11-25T21:35:55Z lane pilot: its builder has not returned
- 2026-11-25T23:28:28Z lane pilot: its builder has not returned
- 2026-11-25T23:41:07Z worker (fm run): a13740d95 re-checked (ArtPurposeNeedsScreenFiles and HaikuDefault pass); ready for main-thread review, merge and finish: task finish is refused from a builder's lane. T-6527 holds the one test_lanes failure the builder saw on base
- 2026-11-25T23:56:38Z lane pilot: its builder has not returned
- 2026-11-26T00:23:59Z lane pilot: its builder has not returned
- 2026-11-26T00:58:37Z lane pilot: its builder has not returned
- 2026-11-26T01:39:14Z lane pilot: its builder has not returned
- 2026-11-26T02:09:39Z lane pilot: its builder has not returned
- 2026-11-26T02:39:40Z lane pilot: its builder has not returned
- 2026-11-26T03:00:32Z lane pilot: its builder has not returned
- 2026-11-26T03:58:17Z lane pilot: its builder has not returned
- 2026-11-26T04:11:07Z lane pilot: its builder has not returned
- 2026-11-26T04:26:23Z lane pilot: its builder has not returned
- 2026-11-26T07:01:04Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:14Z lane pilot: its builder has not returned
- 2026-11-26T19:00:05Z lane pilot: its builder has not returned
- 2026-11-26T19:30:34Z lane pilot: its builder has not returned
- 2026-11-26T20:00:07Z lane pilot: its builder has not returned
- 2026-11-26T20:37:59Z lane pilot: its builder has not returned
- 2026-11-26T21:00:07Z lane pilot: its builder has not returned
- 2026-11-26T22:10:04Z lane pilot: its builder has not returned
- 2026-11-26T22:47:46Z lane pilot: its builder has not returned
- 2026-11-26T23:14:59Z lane pilot: its builder has not returned
- 2026-11-26T23:20:56Z lane pilot: its builder has not returned
- 2026-11-26T23:39:12Z lane pilot: its builder has not returned
- 2026-11-27T00:31:48Z merged foreman/T-6356 in merge train
- 2026-11-27T04:38:27Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 2a4fe7fa0de1
- 2026-11-27T05:37:01Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 31b3c9fece16
- 2026-11-27T06:24:41Z blocked: its builder stopped with nothing running in its lane for 6.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T06:24:42Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 019eb241dec9
- 2026-11-27T07:58:18Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 0ff814682343
- 2026-11-27T09:19:30Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 6954aeac344c
- 2026-11-27T12:18:10Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 e4ef49da996b
- 2026-11-27T17:46:18Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 0f8355a7f083
- 2026-11-28T00:17:33Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 2d66108e6db0
- 2026-11-28T06:38:11Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf096757 a12788e040d5
- 2026-11-28T13:09:39Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf0967576 d47c19a5c16c
- 2026-11-28T14:10:56Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf0967576 33d5ad23c5d6
- 2026-11-28T16:43:05Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf0967576 f154969c294f
- 2026-11-28T17:50:04Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf0967576 3cab5188a4ed
- 2026-11-28T21:57:01Z land: close refused: T-6356 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-6356 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-6356 --run "<test cmd>", both times), or say why there is none (sampo task set T-6356 --section "Regression test" --text "none: <why>"); its lane … @ cee24c137694 ddf0967576 5c08a89e8aef
- 2026-11-29T00:16:14Z lane removed: ~/.claude/foreman.lanes/T-6356
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-5498 [PERFORMANCE M, done, 4 steps] Builder briefs carry the code the builder needs (the functions to change, the nearest… — lesson: A brief that names a function shou…
- T-5535 [PERFORMANCE M, done, 3 steps] A land's close settles the mechanical blockers of a merged, reviewed lane itself instead… — lesson: a close that repeats only check…
- decision 2026-11-08: Adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions (21/35 pass at $0.060 per pass vs all-Sonnet 16/35 at $0.129, and 17/35 at $…
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Opus routing takes a UI task only when its scope or acceptance criteria name a screen, style, mod or panel file, so a library change whose title says 'UI' goes to haiku (T-6356)
TITLE: Opus routing needs a screen file, not a UI word in the title (T-6356)
LESSON: A routing rule that reads a title word decides on what a change is called, not what it edits; key it on the files the work touches.
NUMBERS: last 200 briefs: the old rule sent 8 to opus, the new one 4, so 4 flip to haiku (the builder's count, task log 2026-11-25T20:25Z; not re-measured at close)
DOCS: none: routing code and its tests only; the rule is in art_purpose's docstring
