---
id: T-6663
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/editverdict.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/session.py, plugin/lib/sampo/edit.py, plugin/tests/test_session.py, plugin/tests/test_pilotsig.py, plugin/tests/test_bus.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:12Z
updated: 2026-12-02T16:34:38Z
asked: derived
batch: [T-3559, T-6202, T-6362, T-6384]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_session, python3 plugin/tests/run.py test_pilotsig]
rival_at: 2026-12-02T11:17:55Z
rival_split: true
---
# Batch: In full autonomy, an edit from a main-c…; Leases die with their session: a headle…; Pilot fix round and a resume…
## Raw request
> T-3559: In full autonomy, an edit from a main-checkout session into a .claude/worktrees/X path with no active task runs _first_brief (hooks.py ~2137, lane_hint is empty when p.lane is unset), making a new task in the main checkout for a lane's edit — against fmguard.py ~305's 'never a new one in the main checkout': when the refused path is inside a lane, skip _first_brief and give the lane hint (T-3534 review)
> T-6202: Leases die with their session: a headless pilot fix session that ended (T-6164's, last edit 23:34) held lanepilot.py::pilot for its full 20 min, and T-6194's builder sat blocked on it; release a session's leases when its process ends (the pilot's fix/resolver sessions on exit, others when the lease check finds no live process for the holder)
> (a follow-up captured on T-6164)
> T-6362: Pilot fix round and a resumed builder write one lane at once (seen on T-6313: the pilot's fixer committed d9c7e5696 while the resumed builder worked, re-adding commit-subject matching the lead's steer had ruled out; the builder's edit was then refused by the fixer's lease). Fix for every lane: a pilot fix round skips when the lane has a live builder or another session's lease on its files; the fixer's brief carries the task's logged steers and non-goals so it never re-adds what a steer removed
> T-6384: Leases on lane-local files (ANDON.md, lane-root scratch) block other sessions: T-6354's builder writing its own ANDON.md took ANDON.md::* and refused session 0f3816a6's own lane ANDON.md. Never lease per-lane files; and 'sampo lease drop FILE' says 'Dropped 0' for a lease of this session under a non-active task (needed --force)
## Interpretation
Reading 1 (chosen): the four members (T-3559, T-6202, T-6362, T-6384) as one plan and one gate run, because they share the lease code (plugin/lib/sampo/editverdict.py:212 release, pilotsig.py:424 _release) and the pilot fix round (lanepilot.py:1811 fix_round). T-3559: an edit into a .claude/worktrees path from a main-checkout session with no active task runs _first_brief (plugin/lib/sampo/hooks.py:1689, called at :5479), which makes a new task for a lane's edit; the lane hint should replace it when the path is inside a lane. T-6202: a pilot fix session that ended keeps its lease on lanepilot.py::pilot until the lease times out; its leases should go when its process ends. T-6362: a pilot fix round runs while a live builder or another session's lease holds the lane's files. T-6384: the lease drop message at plugin/lib/sampo/bus.py:1153 is the 'Dropped N lease(s)' line, and lane-local files (ANDON.md, lane-root scratch) should never be leased. Reading 2 (ruled out): each member alone. Ruled out because one plan read and one gate run serve all four, and the lease seams overlap.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3559: an edit into a lane worktree path from a main-checkout session with no active task skips the new-task brief and gives the lane hint — verify with `python3 plugin/tests/run.py test_session -k WorktreeLaneHint`
- [ ] T-6202: a lease held by a pilot fix session is released when that session's process ends — verify with `python3 plugin/tests/run.py test_pilotsig -k LeaseReleaseOnExit`
- [ ] T-6362: a pilot fix round skips a lane that has a live builder or another session's lease on its files — verify with `python3 plugin/tests/run.py test_pilotsig -k PilotFixSkipsLiveLane`
- [ ] T-6384: lane-local files (ANDON.md, lane-root scratch) are never leased, and a lease drop releases a lease of this session under a non-active task — verify with `python3 plugin/tests/run.py test_bus -k LaneLocalLeases`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: extend the current brief, lease and pilot code in place (hooks.py:1689, editverdict.py:212, pilotsig.py:424, lanepilot.py:1811, bus.py:1153), with one new test class per member written before any code change; likely outcome: each member's narrow run is red first and green after its fix, and one member may need a second pass after the batch review. Option 2: do less: fix T-3559 and T-6384 now (the path rule and the lease scope) and defer T-6202 and T-6362 to their own tasks; likely outcome: two members close in this plan and two captured tasks carry the pilot members. Option 3: new lease-lifecycle module: fails if: it duplicates the lease handling in bus.py and the pilot code, so two sources disagree on who holds a lease; likely outcome: a wider change than the four briefs ask for and a longer review. Choice 1 (60%): the four members share the lease code, and the seams were checked: hooks.py:1689 and :5479, editverdict.py:212, pilotsig.py:424, lanepilot.py:1811, bus.py:1047 and :1153. The ANDON.md lease seam is not yet located, so T-6384 starts with that search and becomes a captured task if it is not in the lease code.
## Risks and rollback
A lease released when a pilot session ends could free a file a live builder still writes: release only when the holder's process is gone. Lane-local files could hide a real cross-lane write: only per-lane scratch files are exempt, never the shared scope. T-6384's drop path may already be fixed in part (bus.py:1047 carries a T-3371 note on a lane's bare drop), so its red test must hit the case still wrong, or the member closes as covered with that run as evidence. T-3559's lane hint must keep the refusal itself: only the brief is skipped. Rollback: revert the commits per member.
## Execution prompt
## Steps
1. [ ] Red first: write WorktreeLaneHint in test_session, LeaseReleaseOnExit and PilotFixSkipsLiveLane in test_pilotsig, and LaneLocalLeases in test_bus; run each with its -k and confirm each fails. A member whose test passes on arrival is closed with that run as evidence, not fixed.  <- CURRENT
2. [ ] T-3559 and T-6384: in plugin/lib/sampo/hooks.py, when a refused path is inside a lane, the lane hint replaces _first_brief (:1689, called at :5479) for it; in plugin/lib/sampo/bus.py, lane-local files are never leased and the drop at :1153 releases this session's lease under a non-active task. Run python3 plugin/tests/run.py test_session -k WorktreeLaneHint and python3 plugin/tests/run.py test_bus -k LaneLocalLeases until they pass.
3. [ ] T-6202 and T-6362: plugin/lib/sampo/editverdict.py release (:212) and pilotsig.py _release (:424) free a pilot session's leases at exit; plugin/lib/sampo/lanepilot.py fix_round (:1811) skips a lane with a live builder or a foreign lease, and the fixer's brief carries the task's logged steers and non-goals. Run python3 plugin/tests/run.py test_pilotsig -k LeaseReleaseOnExit and python3 plugin/tests/run.py test_pilotsig -k PilotFixSkipsLiveLane until they pass.
4. [ ] Run the four classes together, then python3 plugin/tests/run.py test_session and python3 plugin/tests/run.py test_pilotsig for regressions; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:12Z created
- 2026-11-29T14:32:50Z planning pass: fill refused: verify `python3 -m pytest -q -k T3559` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:03:33Z planning pass: fill refused: verify `python3 -m pytest -q -k 'T3559 or lane_hint_first_brief'` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:34:44Z planning pass: fill refused: verify `python -I -m pytest -q -k t3559` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:18:40Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:18:47Z planning pass: scope plugin/lib/sampo/session.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/edit.py, plugin/lib/sampo/editverdict.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/hooks.py
- 2026-12-01T05:44:33Z set scope=['plugin/lib/sampo/session.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/edit.py', 'plugin/lib/sampo/editverdict.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_serve.py']
- 2026-12-01T08:38:00Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/editverdict.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/session.py', 'plugin/lib/sampo/edit.py', 'plugin/tests/test_session.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_bus.py', 'plugin/tests/test_serve.py']
- 2026-12-02T16:34:38Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Four independent fixes to the lease/lane subsystem, to be built as separate changes, likeliest first. T-3559 changes `hooks.py` `_first_brief` (~2137) so an edit whose path is under `.claude/worktrees/X` with no active task skips task creation and gives the lane hint. This matches `fmguard.py` ~305…
- T-6202 and T-6384 are both about lease lifetime and scope. T-6202 releases a session's leases when its process ends. T-6384 stops leasing per-lane files such as `ANDON.md` and lane-root scratch, and fixes `sampo lease drop FILE` returning "Dropped 0" for the session's own lease under a non-active t…
- T-6362 is a pilot-side guard. A fix round skips when the lane has a live builder or another session's lease on its files, and the fixer brief carries the task's logged steers and non-goals. This is the only item that touches brief content.
- Less likely reading: the four tickets are one theme, "lane and lease ownership is wrong", and want a shared helper (an "is this path lane-local or in a lane" predicate) used by T-3559, T-6384 and T-6362. I'd still build them separately and extract the helper only if two call sites need the same pre…
Approaches:
- T-3559: in `hooks.py` near `_first_brief`, detect that the refused path resolves inside `<repo>/.claude/worktrees/<lane>/` before calling it. Return the lane hint, derived from the path's lane name rather than `p.lane`, since `p.lane` is unset in this case. The alternative is to fix `lane_hint` to …
- T-6202: add release-on-exit in the pilot's fix and resolver session runners (`lanepilot.py`), using try/finally so a crash also releases. For other sessions, add a liveness check to the lease check path (in `lanes.py` or `core.py`) that treats a lease whose holder PID is gone as free and reaps it. …
- T-6384: add an exclusion in the lease-acquire path so lane-local names (`ANDON.md`, lane-root scratch) never produce a lease, including the `ANDON.md::*` wildcard form. Separately, in the `sampo lease drop` handler in `cli.py`, match leases by holder session regardless of task status, not only the …
- T-6362: gate the fix round in `lanepilot.py` with a check for a live builder on the lane or a foreign-session lease on the lane's files, and skip with a logged reason. Build the fixer brief by appending the task's steer and non-goal log entries, read from the task files under `.sampo/tasks/`.
Failure modes:
- T-3559: path matching is by string prefix, so a symlinked or relative path, `..` segments, or a worktree of a different repo slips through or is falsely matched. Resolve the path before comparing. Also confirm the `fmguard.py` ~305 refusal and the hook hint agree, or the user sees two different mes…
- T-6202: the PID-based "no live process" check releases a lease that is still held. PID reuse, a builder running in a different container or namespace, or a session that is resumed under a new PID (as in T-6362's resumed builder) all cause this, and the result is two writers on one file, which is th…
- T-6384: the lane-local exclusion is too broad, so a real shared file with the same basename in another directory goes unleased. Match on the lane-root location, not on the bare name. Existing `ANDON.md::*` lease rows already on disk would also stay stale and keep blocking until they are reaped.
- T-6362: the "live builder" test races. The builder may start just after the check passes, so the fixer commits anyway. Without the lease being taken atomically at fix-round start, the skip guard only narrows the window. A skipped round that is never retried also leaves the lane's review findings un…
## Dissent
- [x] rival reading: Four independent fixes to the lease/lane subsystem, to be built as separate changes, likeliest first. T-3559 changes `hooks.py` `_first_brief` (~2137) so an edit whose path is under `.claude/worktrees/X` with no active task skips task creation and gives the lane hint. This matches `fmguard.py` ~305… — answered: rejected: the four members share the lease code (editverdict.py release, pilotsig.py _release) and the pilot fix round (lanepilot.py fix_round), so one plan read and one gate run catch a seam change.…
- [x] rival reading: Less likely reading: the four tickets are one theme, "lane and lease ownership is wrong", and want a shared helper (an "is this path lane-local or in a lane" predicate) used by T-3559, T-6384 and T-6362. I'd still build them separately and extract the helper only if two call sites need the same pre… — answered: adopted: no shared helper is written up front. A helper for 'is this path lane-local' is extracted only if two call sites need the same predicate, as the plan's steps allow. For: rival reading: the f…
- [x] rival approach: T-3559: in `hooks.py` near `_first_brief`, detect that the refused path resolves inside `<repo>/.claude/worktrees/<lane>/` before calling it. Return the lane hint, derived from the path's lane name rather than `p.lane`, since `p.lane` is unset in this case. The alternative is to fix `lane_hint` to … — answered: adopted: T-3559 detects that the refused path resolves inside the repo's .claude/worktrees/<lane>/ before calling _first_brief, and derives the lane name from the path, since p.lane is unset in this …
- [x] rival approach: T-6202: add release-on-exit in the pilot's fix and resolver session runners (`lanepilot.py`), using try/finally so a crash also releases. For other sessions, add a liveness check to the lease check path (in `lanes.py` or `core.py`) that treats a lease whose holder PID is gone as free and reaps it. … — answered: adopted: the pilot fix and resolver sessions release their leases at exit with try/finally, so a crash also releases them. The liveness check that frees a lease whose holder process is gone is adopte…
- [x] rival approach: T-6384: add an exclusion in the lease-acquire path so lane-local names (`ANDON.md`, lane-root scratch) never produce a lease, including the `ANDON.md::*` wildcard form. Separately, in the `sampo lease drop` handler in `cli.py`, match leases by holder session regardless of task status, not only the … — answered: adopted: lane-local names (ANDON.md and its ANDON.md::* wildcard form, lane-root scratch) never produce a lease in the acquire path, and the sampo lease drop handler matches this session's leases wha…
