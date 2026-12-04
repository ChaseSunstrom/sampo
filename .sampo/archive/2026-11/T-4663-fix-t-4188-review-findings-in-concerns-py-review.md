---
id: T-4663
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T16:29:31Z
updated: 2026-11-15T08:47:25Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T16:50:43Z
plan0_scope: []
builder_returned: 2026-11-14T17:13:16Z
lane_stop: merged 2026-11-14T19:37:38Z
lane_verified: e9f8670b29eeba3bac48c0941082cae651bc2771
verified: strong
unproven: [docs, meaning]
---
# FIX: T-4188 review findings in concerns.py (reviewer pass 2026-11-14, two spot-checked…
## Raw request
> FIX: T-4188 review findings in concerns.py (reviewer pass 2026-11-14, two spot-checked in the code). (1) _captured_from links any capture event of the session within 30 min to the user's message, whatever its source: an agent's own 'capture --source discovered' for an unrelated bug gives the concern a task, drops the stop hold and ranks that task first as 'the user is waiting'; link only captures made from the user's words (source user/intake) or naming the concern. (2) a concern whose only linked task was dropped or archived stays open for ever with no hold and no order (tasks non-empty, repeated() counts only done): treat a dropped or missing linked task as no task and bring the concern back for action; then recount the '21 concerns not shown' line. (3) a 'num:<v> via <cmd>' proof runs any argv and so proves only that the number was typed: require a command from SURFACE_CMDS or the project's surface_commands and cap its output; skip remeasure when the stored proof text was cut or redacted. (4) _capture puts the CLI's refuted text into a brief without c.plain; a K-id string anywhere in an unrelated brief links it. (5) path:, git: and url: proofs are loose (any existing path, a stale remote-tracking ref without fetch, a GET that follows redirects): tighten to project paths and say when a ref was not fetched. (6) concerns.jsonl has no rotation. Tests first for 1 and 2
## Interpretation
Reading 1 (chosen): six findings from one reviewer pass over plugin/lib/sampo/concerns.py as it stands on the trunk (the task's raw request lists them; read it whole with sampo task show T-4663). Two change behaviour the user sees and come first, each proved red before its fix: (1) _captured_from links every capture event of the session within 30 minutes to the user's message, so an agent's own capture of an unrelated bug gives the concern a task, drops the stop hold and ranks that task first; only captures made from the user's words (source user or intake) or naming the concern's id may link. (2) a concern whose only linked task was dropped, archived or is missing counts as having a task for ever: it has no hold, no order and is never shown; such a task counts as no task, so the concern comes back for action. Then the four smaller ones: (3) a 'num:' proof may only run a command from SURFACE_CMDS or the project's surface_commands, its output is capped, and a stored proof whose text was cut or redacted is not re-measured; (4) refuted text goes through c.plain before it enters a brief, and a K-id links a brief only where the brief names it as a concern (its own section or field), not anywhere in its text; (5) path: proofs must lie inside the project, git: proofs say when the ref is a remote-tracking one that was not fetched, url: proofs do not follow redirects off the host; (6) concerns.jsonl is rotated the way the other jsonl ledgers are. Reading 2 (ruled out): only 1 and 2; the others are small, in the same file and would need a second lane over the same lines. Reading 3 (ruled out): redesign the proof kinds; the reviewer found no way to run something the guard would refuse, so tightening is enough.
## Assumptions (confidence)
## Acceptance criteria
- [x] a capture whose source is not the user's words and does not name the concern never links to it, and a concern whose only linked task is dropped, archived or missing is open for action again — verify with `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order`
- [x] num proofs run only surface commands with capped output, cut or redacted proofs are not re-measured, path proofs stay in the project, and the ledger rotates — verify with `python3 plugin/tests/run.py test_concerns test_concerns_repeat`
## Non-goals
No new proof kind; no change to the stop hook's cost bound (test_concerns_hold's cost test must stay green); no model on a hook path; the rules file is not touched; the real state ledger is never written by hand.
## Approach (options → choice → why)
1) use what exists: concerns.py's own readers and its four test modules (test_concerns, test_concerns_repeat, test_concerns_order, test_concerns_hold: add cases there, in the style they have), core's rotation helper that other ledgers use (find it with grep for rotate in plugin/lib/sampo/core.py before writing one), c.plain, SURFACE_CMDS. Measure: a failing test per finding first (1 and 2 proved red on the start tree with sampo task prove), then the four modules green plus test_selfcheck and test_queue_preview. Likely outcome: six small changes in one file, each with its test; fails if: the fix for 2 makes long-finished concerns flood back (then bound it to concerns the fold still calls open, and say how many came back on this project's real ledger, read-only). 2) split into six lanes. Likely outcome: clean bisects; fails if: all six touch the same functions and conflict at the train. 3) do less: only 1 and 2 with tests, capture 3 to 6. Likely outcome: the two visible faults fixed fast; fails if: the loose proofs stay and the next review finds them again. Choice 1 (80%); if 3 to 6 turn out larger than about 40 lines each, stop at what is done and name the rest in the report.
## Risks and rollback
Risk: concerns that were silently parked reappear in status lines (intended; count them in the report). Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/tests/test_core.py, docs/map/files-lib-4.md; past FIXes T-2839, T-2866, T-2951, T-2988, T-3189.
## Execution prompt
## Steps
1. [x] failing tests for findings 1 and 2, proved red; their fixes; then tests and fixes for 3 to 6; test_selfcheck and test_queue_preview green; map note if a function is added
## Resume here
<!-- auto -->
- 2026-11-14T17:07:06Z steps 1/1 done
- git: worktree-agent-a1de14cab80d6cc68; 5 uncommitted: plugin/lib/sampo/concerns.py, plugin/tests/test_concerns.py, plugin/tests/test_concerns_hold.py, plugin/tests/test_concerns_order.py, plugin/tests/test_concerns_repeat.py
- touched since last checkpoint: plugin/lib/sampo/concerns.py
## Docs impact
docs/map/files-lib-4.md (T-4663 line, linked-tasks wording)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order` → exit 0 · run.py: skipped 3 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 0a5ca79bcb76] [world c30dcdb9a4] (2026-11-14T16:54:37Z)
- (step 1) `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order` → exit 0 · run.py: skipped 3 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 0a5ca79bcb76] [world c30dcdb9a4] (2026-11-14T16:54:37Z)
- (step 1) `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order test_concerns_repeat` → exit 0 · Ran 97 tests in 8.0s (14 jobs, 8 at a time; slowest: Verbs 3s, Release 3s, Hold 2s; cpu 15.6 s) / OK [ran] [tree a40780ef882c] [world c30dcdb9a4] (2026-11-14T17:13:03Z)
- (audit self) `concerns.py diff read from the main checkout (283 lines): links need a user-made capture (source user, intake, steer) or a brief naming the id on its first or a CONTEXT line; dropped or missing tasks are no link; num proofs run only surface commands through a capped, killed-on-timeout runner; cut or redacted proofs are not re-run; path proofs stay in the project; url proofs keep their host; the ledger rolls past 256 KB under a lock` → pass: builder ran the four concerns modules, selfcheck, queue_preview and the shape modules (592 tests) green, findings 1 and 2 red first [tree 6e84c416fbd3] (2026-11-14T17:22:37Z)
- (audit intent) `asked: six reviewer findings, tests first for 1 and 2, and a count of what finding 2 brings back` → pass: all six done; 7 concerns come back from dead tasks; one addition beyond the brief (steer counts as the user's words, as hooks.py already treats it) [tree 6e84c416fbd3] (2026-11-14T17:22:37Z)
- (audit edge) `ledger changed during a roll (signature re-check aborts), no flock on the filesystem, a project file named like a surface command, output over the cap, redirect to another host or to http` → pass with one limit: 72 concerns lose links that were agents' own captures or id mentions, so 299 of 441 now show as having no task; each real case was not reviewed [tree 6e84c416fbd3] (2026-11-14T17:22:37Z)
- (audit adversary) `num proofs: can an agent still prove a typed number: echo, python3 -c and test runs are refused; only an argv starting with a surface command or one of meta's surface_commands runs, no shell` → pass with one note: python3 <script> is read by its script name, so a project file named like a surface command counts as one [tree 6e84c416fbd3] (2026-11-14T17:22:38Z)
- `python3 plugin/tests/run.py test_concerns test_concerns_repeat` → ✗ exit 1 · Ran 98 tests in 222.5s (15 jobs, 8 at a time; slowest: Verbs 3s, Release 3s, Hold 2s; cpu 20.2 s; waited 198 s of 223 s wall for a slot (89%), 1583 s summed over jobs) / FAILED (8 classes: test_concerns_hold.Release, test_concerns_order.Verbs, test_concerns_repeat.Remeasure, test_concerns.Proof, test_concerns.Link, +3 more) (start tree + this task's tests) [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T19:54:39Z)
- `python3 plugin/tests/run.py test_concerns test_concerns_repeat` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 8 at a time; slowest: ; cpu 2.7 s); 98 more green in the cache / OK [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T19:54:39Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns test_concerns_hold test_concerns_order` → exit 0 · Ran 14 tests in 6.4s (3 jobs, 8 at a time; slowest: Release 1s, Hold 1s, WithTask 0s; cpu 7.2 s); 84 more green in the cache / OK [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T20:23:53Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns test_concerns_repeat` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T19:54:39Z [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T20:23:53Z)
- (audit intent) `merged in train l; concerns.py diff read whole before the train; findings 1 and 2 proved red on the start tree and green now (sampo task prove)` → all six reviewer findings done; 7 concerns come back from dead tasks, 72 lose agent-made links [tree f41398fb4e1f] (2026-11-14T20:23:53Z)
- (audit adversary) `merged in train l; concerns.py diff read whole before the train; findings 1 and 2 proved red on the start tree and green now (sampo task prove)` → a typed number can no longer prove itself (echo, python3 -c and test runs refused; only surface commands run, capped and killed on timeout) [tree f41398fb4e1f] (2026-11-14T20:23:53Z)
- (audit edge) `merged in train l; concerns.py diff read whole before the train; findings 1 and 2 proved red on the start tree and green now (sampo task prove)` → ledger changed during a roll aborts the roll; redirect to another host refused; 299 of 441 concerns now show as having no task, each real case not reviewed [tree f41398fb4e1f] (2026-11-14T20:23:53Z)
## Log
- 2026-11-14T16:29:31Z created
- 2026-11-14T16:50:24Z planned: it has criteria and steps
- 2026-11-14T16:50:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4663.builder.md
- 2026-11-14T16:50:43Z focused
- 2026-11-14T16:50:43Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T17:13:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T17:22:40Z after landing: the 'concerns not shown' count will rise (299 of 441 open with no task; 72 lost agent-made links, 7 back from dead tasks): triage them with a local model read rather than by hand
- 2026-11-14T19:37:38Z merged worktree-agent-a1de14cab80d6cc68 in merge train
- 2026-11-14T19:42:43Z verified: the full suite is green on bae39d072, which contains e9f8670b2
- 2026-11-14T19:43:12Z land: close refused: T-4663 not finished, nothing ran:; no red→green proof: sampo task prove T-4663 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4663 --run "<test cmd>", both times), or say why there is none (sampo task set T-4663 --section "Regression test" --text "none: <why>"); its lane is kept @ 37dcb62fe599 294782884 d726bf331669
- 2026-11-14T20:24:08Z done
- 2026-11-15T08:47:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1de14cab80d6cc68
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4188 [FEATURE L, planned, 4 steps] FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
- T-4200 [FEATURE M, done, 3 steps] FEATURE: concerns ledger (T-4188 part A): concerns folded from the steer meter's rows,… — lesson: Green tests on fake rows hid that no …
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: Concerns link only the user's own captures and a K-id only where a brief names it, a dropped task no longer hides a concern, `num:` proofs run only surface commands with capped output, path/git/url proofs are tighter, and concerns.jsonl is rolled (T-4663)
TITLE: Concerns ledger review fixes: links, dead tasks, proofs, roll (T-4663)
LESSON: A link rule keyed on "any event of the session" lets agents' own actions stand in for the user's; key links on who made the event, and drop links to tasks that no longer exist.
NUMBERS: concerns linked only to dropped/missing tasks brought back: 0 → 7 (real ledger, read-only fold old vs new); concerns unlinked from agent captures or id mentions: 72 of 441
DOCS: docs/map/files-lib-4.md (T-4663 line, linked-tasks wording)
WHY-NOT-CAUGHT: none: the original tests only drove user-made captures and live tasks, so no test pinned the source filter or a dropped task
## Measurements
concerns linked only to dropped/missing tasks brought back: 0 → 7 (real ledger, read-only fold old vs new); concerns unlinked from agent captures or id mentions: 72 of 441
## Why not caught
none: the original tests only drove user-made captures and live tasks, so no test pinned the source filter or a dropped task
## Lessons
- A link rule keyed on any event of the session lets the agent's own actions stand in for the user's; key links on who made the event, and drop links to tasks that no longer exist.
## Files touched
- plugin/tests/test_concerns.py
- plugin/tests/test_concerns_hold.py
- plugin/tests/test_concerns_order.py
- plugin/tests/test_concerns_repeat.py
- plugin/lib/sampo/concerns.py
- .fm-scratch/count.py
- docs/map/files-lib-4.md
