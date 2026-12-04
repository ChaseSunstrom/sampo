---
id: T-6665
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-3662, T-3731, T-3738, T-5001]
source: user
created: 2026-11-26T01:50:13Z
updated: 2026-12-03T12:50:16Z
asked: derived
batch: [T-3563, T-3740, T-5002, T-5003, T-5052, T-5053]
---
# Batch: SECURITY guard: an exported GIT_DIR / G…; Custom Board panels: a project (or the …; Custom panels on the live Bo…
## Raw request
> T-3563: SECURITY guard: an exported GIT_DIR / GIT_WORK_TREE / GIT_CONFIG_* set earlier on the line (export X=…; …; git <write verb>) is never seen: the guard reads only git_env inline on the git argv (fmguard.py ~3715), so a later git checkout/merge/reset can write into another tree than the guard judged. Treat any GIT_\w*= assignment or export earlier in the command as making every later git write's target unknown (refuse as tree write), with FORMS rows (T-3537 security review)
> T-3740: Custom Board panels: a project (or the user, globally) adds panels drawn by the panel kit's kinds and bound to its own data: a JSON file in the project or a 127.0.0.1 URL refreshed at a set cadence, or a command from the user's own config only (never from a repo file, which anyone can write); added from the Board's edit mode or sampo board panel add, previewed with sample data
> T-5002: Custom panels on the live Board: snapshot field and cadence refresh (slice of T-3740)
> T-5003: Board edit mode: add a custom panel with a kind picker and sample preview (slice of T-3740)
> T-5052: panel kinds metro, flame, rain, hourglass (slice of T-3737)
> T-5053: panel kinds treemap, radar, dtree, bloom (slice of T-3737)
## Interpretation
Reading 1: do T-3563, T-3740, T-5002, T-5003, T-5052, T-5053 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6665. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3563: SECURITY guard: an exported GIT_DIR / GIT_WORK_TREE / GIT_CONFIG_* set earlier on the… works
- [ ] T-3740: a custom panel of any kit kind bound to a JSON file or a local URL draws on the Board and updates at its cadence; a repo-defined command is refused and named, a user-config command runs niced with a timeout — verify with `python3 plugin/tests/run.py test_board test_live`
- [ ] T-5002: snapshot.board.custom carries each custom panel's svg at its cadence and the live server refreshes it — verify with `python3 plugin/tests/run.py test_live`
- [ ] T-5003: board.js mounts custom panels and edit mode adds one with a kind picker and sample-data preview — verify with `python3 plugin/tests/run.py test_board`
- [ ] T-5052: four kinds metro, flame, rain, hourglass render dark and light in three styles from a typed spec, are calling cards, pass check_spec and works check — verify with `python3 plugin/tests/run.py test_panels`
- [ ] T-5053: four kinds treemap, radar, dtree, bloom render dark and light in three styles from a typed spec, are calling cards, pass check_spec and works check — verify with `python3 plugin/tests/run.py test_panels`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3563: SECURITY guard: an exported GIT_DIR / GIT_WORK_TREE / GIT_CONFIG_* set earlier on the…  <- CURRENT
2. [ ] T-3740: failing tests
3. [ ] T-3740: panel source types and their refresh in live.py
4. [ ] T-3740: edit-mode add panel with a kind picker and sample-data preview
5. [ ] T-3740: QA screenshots
6. [ ] T-5002: failing test in plugin/tests/test_live.py
7. [ ] T-5002: live.py board() adds custom via custompanels
8. [ ] T-5003: failing test in plugin/tests/test_board.py
9. [ ] T-5003: board.js custom panels and edit mode
10. [ ] T-5052: failing tests for the four kinds
11. [ ] T-5052: four @kind entries in plugin/cards/_lib/panelkit.py and plugin/cards/panel-KIND cards
12. [ ] T-5052: contact sheet QA
13. [ ] T-5053: failing tests for the four kinds
14. [ ] T-5053: four @kind entries in plugin/cards/_lib/panelkit.py and plugin/cards/panel-KIND cards
15. [ ] T-5053: contact sheet QA
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:13Z created
- 2026-12-03T12:50:16Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
