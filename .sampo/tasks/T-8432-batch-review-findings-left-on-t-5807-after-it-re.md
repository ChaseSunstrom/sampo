---
id: T-8432
type: FIX
tier: M
status: planned
priority: normal
scope: [MASTER.md, docs/map/files-lib-2.md, plugin/cards/_lib/panelkit.py, plugin/cards/panel-layers/check.py, plugin/cards/panel-layers/gen.py, plugin/hooks/hooks.json, plugin/lib/fmlevels.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/kalevala_levels.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/levels.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/smith.py, plugin/tests/bench_hooks.py, plugin/tests/run.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_code_tui.py, plugin/tests/test_doctor.py, plugin/tests/test_friction.py, plugin/tests/test_hooks.py, plugin/tests/test_kalevala_levels.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_levels.py, plugin/tests/test_local_builder_resume.py, plugin/tests/test_panels.py, plugin/tests/test_run.py, plugin/tests/test_run_join.py, plugin/tests/test_ship_waits_for_ship.py, plugin/tests/test_site_sampo.py, plugin/tests/test_site_sections.py, plugin/tests/test_train.py, release.py, site/build.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:07Z
updated: 2026-12-01T03:28:45Z
asked: derived
batch: [T-7611, T-7651, T-7659, T-7660, T-7792, T-7868, T-7872]
inferred_deps: [T-5041, T-5730, T-6748]
inferred_why: T-5041: named in its request; T-5730: named in its request; T-6748: named in its request
---
# Batch: Review findings left on T-5807 after it…; Review findings left on T-5906 after it…; Review findings left on T-61…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7611: an ANDON.md that is a hardlink is refused and an ignored note goes through the secret scan — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-7651: a resumed local lane honours an explicit --model and the S-only guard, and the LESSON trailer redacts the first red verb — verify with `python3 plugin/tests/run.py test_local_builder_resume`
- [ ] T-7659: the MASTER.md line for sampo run --service names the retired verb or is removed — verify with `python3 plugin/tests/run.py test_site_sampo`
- [ ] T-7660: friction pairs a retry by agent id, counts the lane worktree tree, and applies the mid-edit test to edit tools only — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] T-7792: status blocked does not pass the drive gate on the pilot marker alone — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] T-7868: levels select returns not-enough-signal on a tie and when one setup clears the floor (levels.py not tracked: gap) — verify with `python3 plugin/tests/run.py test_hooks`
- [ ] T-7872: the read-only fast path runs for a late read-only command and the guard timing is stamped on every refusal (fast path code not tracked: gap) — verify with `python3 plugin/tests/run.py test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Touches the lane andon note read (every lane close with a note), the lane resume path (every resumed local lane), the smith run journal and LESSON trailer (every run that fails a check), the sentinel land check (the land watchdog), the PreToolUse drive gate (every tool call, a safety path), friction digest (sampo friction), and two map docs. Affected: lane close and resume, smith, land watchdog, guard, friction. The journal change must restore first_red from older journals as none, so resume of old journals stays valid. Rollback: revert the merge commit; no state format change beyond one journal field.
## Execution prompt
## Steps
2. [ ] Record T-7868 and the fast-path part of T-7872 as gaps; do not edit files that are not tracked.
3. [ ] Fix T-7611 in lanes._andon_note and _open_note, and the ignored-note secret scan at 10442.
4. [ ] Fix T-7651 in lanes keep_local and smith first_red and the LESSON trailer.
6. [ ] Fix T-7660 in friction.py (key, lane tree, edit-only mid-edit test).
7. [ ] Fix the MASTER.md and CHANGELOG lines for T-7659 and the wording members; run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:07Z created
## Follow-ups captured
