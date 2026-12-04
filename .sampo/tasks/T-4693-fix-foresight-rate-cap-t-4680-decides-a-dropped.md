---
id: T-4693
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T08:03:01Z
updated: 2026-11-16T08:37:54Z
builder_model: haiku
base: cec00e01b8d9ad04dedec41e54795716d73b9db5
base_tree: 0619dce248bcc2e262cdd7a8aafe52b9f6c5bdff
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-15T17:39:22Z
plan0_scope: []
builder_returned: 2026-11-15T17:46:20Z
lane_stop: merged 2026-11-15T20:32:55Z
lane_verified: a7936e153fc2081a529ef42c5e7817058d745c53
verified: strong
unproven: [docs]
---
# FIX: foresight._rate_cap (T-4680) decides a dropped breakage-ahead task was 'a mistaken…
## Raw request
> FIX: foresight._rate_cap (T-4680) decides a dropped breakage-ahead task was 'a mistaken drop' by matching words in the task's log (_SLIP): record that as a field when the task is dropped or restored and read the field; and replay T-4680's probes against the six real false tasks of 2026-11-14 on the other machine as fixtures
## Interpretation
plugin/lib/sampo/foresight.py decides in two places (_requests near line 311, _rate_cap near line 856) that a dropped task was 'a mistaken drop' by matching words in the task's Log with the pattern _SLIP ('by mistake', 'by accident', 'in error'). A drop reason worded any other way ('wrong task', 'duplicate filed twice', 'meant the other one') counts as a real drop and lowers a foresight kind's daily cap; a reason that happens to hold those words counts as a mistake. The user's standing rule: meaning is never read from a word list. Wanted: the fact is recorded when it is known. sampo task drop gets a flag (--mistake) that stores a field on the brief (meta dropped_as: mistake); restoring a dropped task (whatever verb un-drops one today: find it) clears the drop and, since a restore says the drop was wrong, the brief counts as a mistaken drop for the cap from then on; foresight reads only the field. Old briefs: a one-time fill (a migration run by the existing migration or doctor --fix path, found by grep) sets the field on dropped briefs whose Log matches the old pattern, so today's counts do not move; after that the pattern is gone from the read path. The drop's refusal and help text name the flag, and where Sampo itself drops a foresight capture as wrong (grep for callers that drop with those words) it passes the flag. Second part of the ask: T-4680's probes replayed against the six real false breakage-ahead tasks of 2026-11-14 as fixtures. Those briefs live on another machine and are not readable here: rebuild six fixtures from what T-4680's own brief and log say about them (sampo task show T-4680), mark them as reconstructions in the test's docstring, and say in the report that the real rows were not read. Reading two (ruled out): widen the word list; the same misread with more words. Reading three (ruled out): ask a model at read time; a cost on every foresight pass for a fact the dropper already knew.
## Assumptions (confidence)
## Acceptance criteria
- [x] foresight reads a recorded field, not Log words, to tell a mistaken drop; drop --mistake and a restore set it; a one-time fill keeps old counts — verify with `python3 plugin/tests/run.py test_foresight_drop_field`
- [x] six reconstructed false breakage-ahead tasks replay to the verdicts T-4680 intended — verify with `python3 plugin/tests/run.py test_foresight_drop_field`
## Non-goals
No change to WARN_MAX, PROBATION_DAYS or what counts as confirmed; no model call; no new word list anywhere on the read path.
## Approach (options → choice → why)
Option A: use what exists: core's brief meta fields and sampo task drop (cli), the restore path, the migration or doctor --fix hook that already fills fields on old briefs, foresight's two readers and their tests (grep _SLIP and _rate_cap under plugin/tests). Failing tests first: a drop with the flag is not counted against the cap whatever its reason says; a drop without the flag is counted even when its reason holds the old words (after the one-time fill has run); a restored task counts as a mistaken drop; the one-time fill sets the field on an old brief with the old wording and is idempotent; _requests leaves out flagged drops; the six reconstructed fixtures give the verdicts T-4680 intended. Likely outcome: 60 lines across cli, core or the migration, foresight and tests. fails if: there is no restore verb (then only the flag and the fill) or no migration hook (then a doctor --fix row). Option B: keep the pattern as a fallback beside the field. Likely outcome: no migration needed. fails if: the word match keeps deciding for every drop made without the flag, which is the defect. Option C: do less: document the wording. fails if: a differently worded mistaken drop still lowers a cap. Choice A (80%).
## Risks and rollback
Risk: the one-time fill misses an old mistaken drop worded differently (it was already miscounted before; the count does not get worse). Rollback: revert the commits; the field is ignored by old code.
## Execution prompt
## Steps
1. [x] failing tests; the flag, the restore, the one-time fill, the two readers; fixtures; foresight modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T17:41:40Z step 1/1: failing tests; the flag, the restore, the one-time fill, the two readers; fixtures; foresight modules green; map note
- git: worktree-agent-ae84ab99f03325a0c; 0 uncommitted
## Docs impact
docs/map/files-lib-2.md (the breakage_tick entry), docs/map/guide-1.md (`drop [--done-in ID|--mistake]`)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_foresight_drop_field` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 20 more green in the cache / OK [ran] [tree c5a4986d73d3] [world c30dcdb9a4] (2026-11-15T17:45:03Z)
- (audit intent) `read the builder's report against the ask` → foresight reads a dropped_as field, set by drop --mistake or by a restore (task set status=planned), never Log words; a one-time fill keeps old counts; the six fixtures are reconstructions, the real rows on the other machine were not read [tree f92c82f9a3b4] (2026-11-15T17:49:49Z)
- (audit edge) `asked what the fill and the restore do at the edges` → the fill is idempotent, retried after a lock timeout, covers archived briefs and leaves updated stamps alone; a restored task later done does not count; tests were written after the code and never seen red [tree f92c82f9a3b4] (2026-11-15T17:49:49Z)
- (audit adversary) `asked whether any word list still decides` → the old pattern remains only inside the one-time fill; both readers call _mistaken, which needs status dropped and the field [tree f92c82f9a3b4] (2026-11-15T17:49:50Z)
- `python3 plugin/tests/run.py test_foresight_drop_field` → ✗ exit 1 · Ran 20 tests in 4.7s (1 jobs, 8 at a time; slowest: DropField 0s; cpu 4.1 s) / FAILED (1 classes: test_foresight_drop_field.DropField) (start tree + this task's tests) [ran] [tree e176fcb071f5] [world c30dcdb9a4] (2026-11-15T21:12:16Z)
- `python3 plugin/tests/run.py test_foresight_drop_field` → exit 0 · Ran 0 tests in 1.2s (0 jobs, 8 at a time; slowest: ; cpu 1.0 s); 20 more green in the cache / OK [ran] [tree e176fcb071f5] [world c30dcdb9a4] (2026-11-15T21:12:16Z)
- (ac 1) `python3 plugin/tests/run.py test_foresight_drop_field` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T21:12:16Z [ran] [tree e176fcb071f5] [world c30dcdb9a4] (2026-11-15T21:12:20Z)
- (ac 2) `python3 plugin/tests/run.py test_foresight_drop_field` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T21:12:16Z [ran] [tree e176fcb071f5] [world c30dcdb9a4] (2026-11-15T21:12:20Z)
- (audit intent) `self: the builder's diff read; left out of train 1115h on a gate red that bisection blamed on it, landed clean in 1115i with no change` → a dropped breakage-ahead task records why (dropped_as), so the rate cap learns from a field and not from the drop reason's words [tree e176fcb071f5] (2026-11-15T21:12:20Z)
- (audit edge) `self: the builder's diff read; left out of train 1115h on a gate red that bisection blamed on it, landed clean in 1115i with no change` → drops recorded before the field are filled by fill_dropped_as [tree e176fcb071f5] (2026-11-15T21:12:20Z)
- (audit adversary) `self: the builder's diff read; left out of train 1115h on a gate red that bisection blamed on it, landed clean in 1115i with no change` → the field is set only by sampo task drop [tree e176fcb071f5] (2026-11-15T21:12:20Z)
- (audit self) `self: the builder's diff read; left out of train 1115h on a gate red that bisection blamed on it, landed clean in 1115i with no change` → no findings [tree e176fcb071f5] (2026-11-15T21:12:20Z)
## Log
- 2026-11-15T08:03:01Z created
- 2026-11-15T17:39:06Z planned: it has criteria and steps
- 2026-11-15T17:39:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4693.builder.md
- 2026-11-15T17:39:22Z focused
- 2026-11-15T17:39:22Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-15T17:46:20Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T19:00:10Z left out of a merge train: its merge turns the gates red: claude plugin test mods/foreman-ui; blamed: bisection, 2 probe(s) of the whole red gate
    (pass) an empty panel says what it lacks once: in its picture, not again in its foot [1062.48ms]
    (pass) off the terminal each panel is its words; a session starts on the page the store kept [692.75ms]
    
    tests/render-cost.test.tsx:
    (pass) render cost: the pane and the band on the busy view, median ms per mount (T-3701) [4805.13ms]
    (pass) render cost: the pane and the band on the golden view, median ms per mount (T-3701) [3260.92ms]
    
    tests/replay.test.tsx:
    (pass) replay: the pane draws from a recorded view with no live session (T-1534) [547.90ms]
    (pass) replay: a second run in a fresh world draws the same bytes (T-1534) [436.78ms]
    (pass) replay: the pane draws its golden frame, else tools/pane_replay.py golden --update (T-1670) [329.03ms]
    
     216 pass
     1 fail
    Ran 217 tests across 9 files. [34.05s]
- 2026-11-15T20:32:55Z merged worktree-agent-ae84ab99f03325a0c in merge train
- 2026-11-15T20:33:39Z land: close refused: T-4693 not finished, nothing ran:; no red→green proof: sampo task prove T-4693 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4693 --run "<test cmd>", both times), or say why there is none (sampo task set T-4693 --section "Regression test" --text "none: <why>"); its lane is kept @ bdf14ba9d795 1b85060e7 ef896d7fa8cc
- 2026-11-15T21:04:45Z verified: the full suite is green on a7936e153, which contains a7936e153
- 2026-11-15T21:25:06Z done
- 2026-11-16T08:37:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae84ab99f03325a0c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4680 [FIX M, done, 1 steps] FIX: the automatic 'breakage ahead' captures (co-change and canned-date alarms) cost… — lesson: a predicted breakage is filed only with the…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Foresight now reads a `dropped_as` field on a dropped task's brief, set by `sampo task drop --mistake` or a restore and filled once for old Log wording, instead of matching words in the Log (T-4693).
TITLE: Foresight reads a recorded dropped_as field, not Log words (T-4693)
LESSON: A verdict a later check depends on is recorded as a field when it is made, not recovered afterwards by matching words in free text.
NUMBERS: none: a behaviour fix with no measured metric
DOCS: docs/map/files-lib-2.md (the breakage_tick entry), docs/map/guide-1.md (`drop [--done-in ID|--mistake]`)
WHY-NOT-CAUGHT: T-4680 shipped a word list on its read path. A test that rewrote a reason's wording and expected the same count would have caught it.
## Measurements
none: a recorded field
## Why not caught
T-4680 shipped a word list on its read path. A test that rewrote a reason's wording and expected the same count would have caught it.
## Lessons
- a learner reads a recorded field, never the wording of a reason
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/foresight.py
- plugin/tests/test_foresight.py
- plugin/tests/test_foresight_drop_field.py
- docs/map/files-lib-2.md
- docs/map/guide-1.md
