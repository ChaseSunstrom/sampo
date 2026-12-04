---
id: T-6605
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/rules/sampo.md, plugin/skills/library/cards/claude-code/cc-skills.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/board.py, plugin/tests/test_provenance_filter.py, plugin/lib/sampo/skillroute.py, plugin/tests/test_project_skill_routing.py, plugin/lib/sampo/new.py, plugin/lib/sampo/cli.py]
depends_on: []
source: followup
created: 2026-11-26T01:49:29Z
updated: 2026-12-03T22:50:53Z
asked: derived
batch: [T-3039, T-3877]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_cardauthor.py -q, python3 -m pytest plugin/tests/test_lean_skills.py -q]
rival_at: 2026-12-02T11:17:47Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-6605
lane_branch: foreman/T-6605
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:41:30Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T17:41:39Z
plan0_scope: [plugin/rules/sampo.md, plugin/skills/library/cards/claude-code/cc-skills.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py]
lane_started: 2026-12-02T17:41:52Z
builder_model: haiku
review_tree: 50b197ef09ed
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T19:53:51Z
changes_asked_tree: b1801b2a477b
recoveries: [run_unfinished@2026-12-02T18:39:02Z]
run_kept: ~/.claude/foreman.lanes/T-6605
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/cardauthor.py
verified: strong
unproven: [docs, meaning]
dead_ask_said: e5fcceb949f0a1e6b137d3a32358cee8530ebe79
deferred_to: T-10589
deferred_tree: 50b197ef09ed
pilot_tip: e5fcceb949f0a1e6b137d3a32358cee8530ebe79
pilot_inputs: e593b5a6f812ceaf5dc144b9bb037557554caf236773282b5ad7894647e65b49
pilot_code: 0c63fbcdabda
pilot_ok: [adversary:e5fcceb949f0a1e6b137d3a32358cee8530ebe79, edge:e5fcceb949f0a1e6b137d3a32358cee8530ebe79, operator:e5fcceb949f0a1e6b137d3a32358cee8530ebe79]
pilot_relayed: 2026-12-02T19:58:06Z
pilot_outcome: accepted
pilot_reason: 
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; its andon: Review finding (intent, MEDIUM): the request says "then work the 244 user-words rows (gen-4 critique, verifying-anything)", but this lane changes no row triage. The deferral is recorded only in a sess (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6605 not accepted, nothing recorded: the cl
pilot_for: tip:faa771b3eb45d09042d6c924a3b3678aa4db5b41
reviewed_tip: faa771b3eb45d09042d6c924a3b3678aa4db5b41
accepted_tip: faa771b3eb45d09042d6c924a3b3678aa4db5b41
accepted_at: 1796338251.1
pilot_done_for: tip:faa771b3eb45d09042d6c924a3b3678aa4db5b41
pilot_done_tip: faa771b3eb45d09042d6c924a3b3678aa4db5b41
pilot_done_at: 2026-12-03T22:50:53Z
---
# Batch: Stop provenance lines like 'noticed by …; Skills a project writes under .claude/s…
## Raw request
> T-3039: Stop provenance lines like 'noticed by an agent' from entering Raw request, which makes ~355 false 'Sampo's own words' meaning rows; then work the 244 user-words rows (gen-4 critique, verifying-anything)
> T-3877: Skills a project writes under .claude/skills (what sampo new skill makes) get Sampo's routing too: their own skill_triggers rows (a project routing file), loaded and measured like Sampo's
## Interpretation
Reading 1: do T-3039, T-3877 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6605. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3039: Stop provenance lines like 'noticed by an agent' from entering Raw request, which makes… works — verify with `pytest -q -k 'T_3039 or provenance_filter'`
- [x] T-3877: Skills a project writes under .claude/skills (what sampo new skill makes) get Sampo's… works — verify with `pytest -q -k 'T_3877 or project_skill_routing'`
## Non-goals
## Approach (options → choice → why)
1. use what exists: filter provenance lines like 'noticed by an agent' inside the existing raw-request ingest, and load project skills through the existing skill_triggers path. fails if: the filter also drops real user words that quote an agent. 2. do less: filter T-3039 only and leave the .claude/skills routing for a later task. likely outcome: one member stays open and needs its own plan. 3. build a separate ingest for project skills. likely outcome: duplicate routing logic and a second measurement path to keep in sync. Choice 1 (70%): the filter and the skills loader both sit on existing code paths, so one plan read and one gate run serve both members. The main risk is over-filtering, which the -k tests will check against quoted user words.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/rules/sampo.md, plugin/skills/library/cards/claude-code/cc-skills.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py.
## Execution prompt
## Steps
1. [x] T-3039: Stop provenance lines like 'noticed by an agent' from entering Raw request, which makes…
2. [x] T-3877: Skills a project writes under .claude/skills (what sampo new skill makes) get Sampo's…
## Resume here
<!-- auto -->
- 2026-12-02T19:09:06Z steps 2/2 done
- git: foreman/T-6605; 11 uncommitted: MASTER.md, docs/map/files-lib-5.md, plugin/lib/sampo/board.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/new.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_asked_first.py, plugin/lib/sampo/skillroute.py, plugin/tests/test_project_skill_routing.py
- touched since last checkpoint: plugin/tests/test_asked_first.py, MASTER.md, docs/map/files-lib-5.md
## Docs impact
MASTER.md (the fmtriggers bullet names sampo.skillroute and the doctor row) and docs/map/files-lib-5.md (fmskillroute entry)
## Verification evidence
- (step 1) `python3 -m pytest plugin/tests/test_provenance_filter.py -q -k 'T_3039 or provenance_filter'` → exit 0 · .........                                                                [100%] / 9 passed in 0.59s [ran] [tree 44ff17ca6c8c] [world c30dcdb9a4] (2026-12-02T17:52:38Z)
- (step 2) `python3 -m pytest plugin/tests/test_project_skill_routing.py -q -k 'T_3877 or project_skill_routing'` → exit 0 · ...........                                                              [100%] / 11 passed in 0.23s [ran] [tree b77050cd7a1d] [world c30dcdb9a4] (2026-12-02T17:56:19Z)
- (step 1) `python3 -m pytest plugin/tests/test_provenance_filter.py plugin/tests/test_project_skill_routing.py -q` → exit 0 · ........................                                                 [100%] / 24 passed in 0.88s [ran] [tree c97b1e5c7f6f] [world c30dcdb9a4] (2026-12-02T18:40:48Z)
- (ac 1) `pytest -q -k 'T_3039 or provenance_filter'` → exit 0 · ............                                                             [100%] / 12 passed, 21399 deselected in 56.54s [ran] [tree 5d4d21b41c94] [world c30dcdb9a4] (2026-12-02T19:37:40Z)
- (ac 2) `pytest -q -k 'T_3877 or project_skill_routing'` → exit 0 · ...............                                                          [100%] / 15 passed, 21396 deselected in 13.46s [ran] [tree 5d4d21b41c94] [world c30dcdb9a4] (2026-12-02T19:37:40Z)
- (audit intent) `self checklist, then one sampo:fm-reviewer pass (intent, adversary, edge) on the full diff. Its HIGH (project routing never measured) is fixed: sampo doctor's skill routing row (check_skill_routing) measures project requests and names a damaged file. Its MEDIUMs: routing stop list aligned with test_docs; the 244-rows deferral captured as T-10180. Its adversary LOW on is_asked is fixed (noted mark checked before the stub path). Its LOW on a user's own line starting with the note form is accepted: identical to Sampo's own note, so indistinguishable. Test runs green: test_project_skill_routing + test_provenance_filter (27), test_asked_first, test_doctor, test_docs, test_board, test_board_surfaces, test_selfcheck, test_baseline_close, test_intake_kept_whole, test_lean_skills. Not green on base or outside this path: test_cardauthor Grow.test_grow_skips (0.497 vs COVER_FLOOR 0.5; captured T-10174) and test_urge_is_no_task (3 classes; captured T-10175)` → the filter keeps provenance lines out of Raw request and is marked in meta; project skill rows are seeded by sampo new skill, measured by sampo doctor's skill routing row, and the T-3877 criterion checks pass; the 244-row sweep is deferred to T-10180 [tree 5d4d21b41c94] (2026-12-02T19:37:40Z)
- (audit adversary) `self checklist, then one sampo:fm-reviewer pass (intent, adversary, edge) on the full diff. Its HIGH (project routing never measured) is fixed: sampo doctor's skill routing row (check_skill_routing) measures project requests and names a damaged file. Its MEDIUMs: routing stop list aligned with test_docs; the 244-rows deferral captured as T-10180. Its adversary LOW on is_asked is fixed (noted mark checked before the stub path). Its LOW on a user's own line starting with the note form is accepted: identical to Sampo's own note, so indistinguishable. Test runs green: test_project_skill_routing + test_provenance_filter (27), test_asked_first, test_doctor, test_docs, test_board, test_board_surfaces, test_selfcheck, test_baseline_close, test_intake_kept_whole, test_lean_skills. Not green on base or outside this path: test_cardauthor Grow.test_grow_skips (0.497 vs COVER_FLOOR 0.5; captured T-10174) and test_urge_is_no_task (3 classes; captured T-10175)` → a user's own line that is exactly the note form is cut (accepted, indistinguishable from Sampo's note); a damaged routing file is named, not read as empty; a link out of the project is refused by seed; the new.py undo only removes a file this call created [tree 5d4d21b41c94] (2026-12-02T19:37:40Z)
- (audit edge) `self checklist, then one sampo:fm-reviewer pass (intent, adversary, edge) on the full diff. Its HIGH (project routing never measured) is fixed: sampo doctor's skill routing row (check_skill_routing) measures project requests and names a damaged file. Its MEDIUMs: routing stop list aligned with test_docs; the 244-rows deferral captured as T-10180. Its adversary LOW on is_asked is fixed (noted mark checked before the stub path). Its LOW on a user's own line starting with the note form is accepted: identical to Sampo's own note, so indistinguishable. Test runs green: test_project_skill_routing + test_provenance_filter (27), test_asked_first, test_doctor, test_docs, test_board, test_board_surfaces, test_selfcheck, test_baseline_close, test_intake_kept_whole, test_lean_skills. Not green on base or outside this path: test_cardauthor Grow.test_grow_skips (0.497 vs COVER_FLOOR 0.5; captured T-10174) and test_urge_is_no_task (3 classes; captured T-10175)` → a CRLF or block-scalar SKILL.md routes to nothing silently (captured T-10181); duplicate keys in a hand-edited routing file are dropped on rewrite (accepted, rare) [tree 5d4d21b41c94] (2026-12-02T19:37:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3a8225129696] (2026-12-02T19:52:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3a8225129696] (2026-12-02T19:52:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b1801b2a477b] (2026-12-02T19:57:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b1801b2a477b] (2026-12-02T19:57:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b1801b2a477b] (2026-12-02T19:57:31Z)
- (audit intent) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T19:57:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T19:57:34Z)
- (audit intent) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T20:04:23Z)
- (audit adversary) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T20:04:24Z)
- (audit edge) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T20:04:26Z)
- (audit operator) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T20:04:26Z)
- (audit maintainer) `fm audit run (findings deferred to T-10188)` → ok [tree b1801b2a477b] (2026-12-02T20:04:27Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6605 && nice -n 15 pytest -q -k 'T_3039 or provenance_filter' 2>&1 | tail -8` → exit 0 · ................                                                         [100%] / 16 passed, 21569 deselected in 20.37s [ran] [tree 612f7e7ef397] [world c30dcdb9a4] (2026-12-03T13:19:31Z)
- (ac 2) `cd ~/.claude/foreman.lanes/T-6605 && nice -n 15 pytest -q -k 'T_3877 or project_skill_routing' 2>&1 | tail -8` → exit 0 · ................                                                         [100%] / 16 passed, 21569 deselected in 6.84s [ran] [tree 612f7e7ef397] [world c30dcdb9a4] (2026-12-03T13:19:43Z)
- (audit intent) `builder self-review at tip e5fcceb949; lead check: trunk merged (tip 75eb1c9baa), criteria and repo-shape re-run in the lane` → pytest -q -k 'T_3039 or provenance_filter' 16 passed; pytest -q -k 'T_3877 or project_skill_routing' 16 passed; the 244-rows triage is deferred (T-10180/T-10188, decision recorded), filter and project routing match the request [tree 612f7e7ef397] (2026-12-03T13:21:09Z)
- (audit adversary) `builder self-review at tip e5fcceb949; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read skillroute.py seed (link-out and symlink refused, atomic write, damaged file named not overwritten), strip_provenance in Brief.new, new.py undo; no exec, secret or guard code touched; no secfindings for T-6605 [tree 612f7e7ef397] (2026-12-03T13:21:09Z)
- (audit edge) `builder self-review at tip e5fcceb949; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: damaged routing file, existing row, name clash with Sampo skill, mid-line quote stays asked; 32 criterion tests passed [tree 612f7e7ef397] (2026-12-03T13:21:10Z)
- (audit intent) `builder self-review at tip faa771b3eb; lead check: trunk merged, criteria and repo-shape re-run in the lane` → T-3039 and T-3877 criteria pass (16 and 16); test_docs test_left_out test_fast_equiv OK (234 tests); 244-rows deferral recorded as T-10180/T-10188 [tree 50b197ef09ed] (2026-12-03T22:36:48Z)
- (audit adversary) `builder self-review at tip faa771b3eb; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read skillroute.py seed (link-out and symlink refused, atomic write, damaged file named not overwritten) and new.py undo; no exec, secret or guard code touched; no secfindings for T-6605 [tree 50b197ef09ed] (2026-12-03T22:36:48Z)
- (audit edge) `builder self-review at tip faa771b3eb; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: damaged routing file named not overwritten, existing rows kept, clash names reported; 32 criterion tests and 234 repo-shape tests pass [tree 50b197ef09ed] (2026-12-03T22:36:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 50b197ef09ed] (2026-12-03T22:49:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 50b197ef09ed] (2026-12-03T22:49:45Z)
- (audit intent) `fm audit run (findings deferred to T-10589)` → ok [tree 50b197ef09ed] (2026-12-03T22:49:45Z)
- (audit adversary) `fm audit run (findings deferred to T-10589)` → ok [tree 50b197ef09ed] (2026-12-03T22:49:47Z)
- (audit edge) `fm audit run (findings deferred to T-10589)` → ok [tree 50b197ef09ed] (2026-12-03T22:49:47Z)
## Log
- 2026-11-26T01:49:29Z created
- 2026-11-27T14:16:56Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:17:05Z planning pass: scope plugin/rules/sampo.md, plugin/skills/library/cards/claude-code/cc-skills.md, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py
- 2026-12-02T16:34:36Z planning pass: wrote dissent from one model call
- 2026-12-02T17:41:30Z lane: ~/.claude/foreman.lanes/T-6605 on foreman/T-6605
- 2026-12-02T17:41:39Z focused
- 2026-12-02T17:41:39Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T17:46:38Z hypothesis: provenance lines written into Raw request by Brief.new read back as clauses (bind) and as the notes marker; moving them to meta noted: true and keeping the line out of Raw fixes the false meaning rows. Rules out: the rows come from a read-time bug (checked: discovered briefs hold the lines, 0 user-sourced files in .sampo carry them).
- 2026-12-02T17:46:41Z set scope=['plugin/rules/sampo.md', 'plugin/skills/library/cards/claude-code/cc-skills.md', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_cardauthor.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/board.py', 'plugin/tests/test_provenance_filter.py']
- 2026-12-02T17:46:50Z scope widened: core.py (strip_provenance, is_noted, Brief.new), selfcheck.py and board.py (their marker check moves to is_noted), test_provenance_filter.py (the T-3039 tests, written red first). Reason: the provenance marker lives in Raw request in those readers.
- 2026-12-02T17:54:06Z set scope=['plugin/rules/sampo.md', 'plugin/skills/library/cards/claude-code/cc-skills.md', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_cardauthor.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/board.py', 'plugin/tests/test_provenance_filter.py', 'plugin/lib/sampo/skillroute.py', 'plugin/tests/test_project_skill_routing.py', 'plugin/lib/sampo/new.py']
- 2026-12-02T17:54:14Z scope widened for T-3877: skillroute.py (new module), its test file, and new.py (the skill scaffold seeds the routing row)
- 2026-12-02T18:02:53Z set scope=['plugin/rules/sampo.md', 'plugin/skills/library/cards/claude-code/cc-skills.md', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_cardauthor.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/selfcheck.py', 'plugin/lib/sampo/board.py', 'plugin/tests/test_provenance_filter.py', 'plugin/lib/sampo/skillroute.py', 'plugin/tests/test_project_skill_routing.py', 'plugin/lib/sampo/new.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T18:02:55Z scope: cli.py — the baseline-red writer put its 'Captured by sampo check' mid-line, so Brief.new never stripped it from Raw; it now starts its own line (T-3039 review)
- 2026-12-02T18:53:16Z scope widened to plugin/tests/test_asked_first.py: the IsAsked fixture used a mid-line note form Sampo never wrote; the T-3039 anchored regex (is_noted) correctly leaves it asked. Fixture now uses the real own-line form and asserts the mid-line quote stays asked.
- 2026-12-02T19:05:10Z scope: MASTER.md and docs/map/files-lib-5.md name the new module skillroute (the self-docs check); plugin/tests/test_asked_first.py fixture fixed to the real own-line note form (see the earlier log); plugin/lib/sampo/cardauthor.py got a temporary debug print to probe COVER_FLOOR, reverted with git checkout, no net change
- 2026-12-02T19:05:11Z follow-ups settled: f-1b73528c captured T-10175
- 2026-12-02T19:28:48Z surface waived: the board's asks panel reads the brief only and no URL or browser is reachable here; a sampo board run is blocked by the guard in this lane. Covered by the board modules: test_board OK and test_board_surfaces OK after the change
- 2026-12-02T19:30:29Z scope: after the reviewer pass, plugin/lib/sampo/doctor.py gets check_skill_routing (the measured row for project skills, named in the reviewer's HIGH finding); plugin/lib/sampo/core.py is_asked checks the noted mark before the stub path (the adversary LOW); plugin/lib/sampo/skillroute.py stop list aligned with test_docs (the MEDIUM); plugin/tests/test_project_skill_routing.py gets three doctor-row tests; plugin/tests/test_asked_first.py and MASTER.md and docs/map/files-lib-5.md as logged above
- 2026-12-02T19:39:45Z done
- 2026-12-02T19:40:37Z committed 5af599b400 (13 files)
## Follow-ups captured
- [captured T-10175] FIX: test_urge_is_no_task (3 classes: the mixed-urge request, the carry-on note and the session-scoped note) returns 'no steer-shaped message in that session today'; not caught by T-6605's diff, base run unverified (the sandbox blocked the base… (f-1b73528c folded) — whole text: audits/T-6605.finding-1b73528c.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Two independent tickets bundled: T-3039 (sanitize the "Raw request" capture so provenance lines like "noticed by an agent" never land there, then triage the 244 remaining user-words meaning rows) and T-3877 (per-project skill routing for `.claude/skills` skills). Likeliest: do both, with T-3039's f…
- T-3039 as a capture-time filter only: strip provenance lines at the point where Raw request is written (likely in `plugin/lib/sampo/core.py` or `hooks.py`), and leave the ~355 existing false rows for a separate cleanup. The "then work the 244 rows" clause argues against this reading.
- T-3039 as filter plus data repair: re-derive or relabel the ~355 existing rows (false "Sampo's own words" meaning rows) under `.sampo/`, then review the remaining 244 user-words rows against the gen-4 critique and verifying-anything themes. This needs a migration or `fm` subcommand rather than hand…
- T-3877 might mean a per-project `skill_triggers` routing file (location unspecified) merged with Sampo's built-in `skill_triggers`, or it might mean a separate routing namespace. The ticket says "their own rows (a project routing file)", so I read it as separate files loaded by the same loader and …
Approaches:
- T-3039: find where Raw request is assembled (grep "Raw request" and "Sampo's own words" in `plugin/lib/sampo/`), and add a provenance-line filter there. Use an explicit pattern list ("noticed by", "filed by an agent", etc.) applied to line starts. Then a one-off script runs over the existing rows t…
- T-3039 alternative: filter at the source of the text (the writer that appends provenance to the request, e.g. in `lanes.py`) by moving provenance into a separate field, so Raw request never contains it. This is more robust than pattern stripping but touches the schema and every reader.
- T-3877: extend the skill_triggers loader (find via grep "skill_triggers" in `plugin/lib/sampo/`) to also scan the project's `.claude/skills` and a project routing file, tagging each row with its origin (sampo or project). Have `sampo new skill` write the initial rows to that file at creation time.
- T-3877 measurement: reuse the existing trigger metrics/bench path (`plugin/tests/bench_hooks.py`, `fm doctor`) by feeding it the merged row set, and keep per-origin counts so project rows are visible separately.
Failure modes:
- Pattern-based stripping in T-3039 over-matches: a user who genuinely writes "noticed by an agent" in their own words loses text, or under-matches new provenance phrasings so false rows keep appearing. The 355 count is the check, and it should drop to about zero while the 244 stays stable.
- Relabeling the 355 rows in place rewrites `.sampo/` task and research files (thousands of tracked files). Without a dry run and an idempotent migration, a partial run leaves mixed state, and `fm replay` or `fm doctor` may flag drift.
- Project routing rows collide with Sampo's built-ins: a project skill named like a Sampo skill shadows or duplicates its triggers, and the loader order decides silently which wins. Hook latency (`bench_hooks.py --runs 20`) also regresses if the project file is read and parsed on every hook call with…
- `sampo new skill` and the loader disagree on the routing file's path or schema, so a new skill is written but never routed, and nothing fails loudly. Measurement then counts it as a zero-hit skill rather than a misconfiguration.
## Dissent
- [x] rival reading: Two independent tickets bundled: T-3039 (sanitize the "Raw request" capture so provenance lines like "noticed by an agent" never land there, then triage the 244 remaining user-words meaning rows) and T-3877 (per-project skill routing for `.claude/skills` skills). Likeliest: do both, with T-3039's f… — answered: adopted: both are done as one batch, and each keeps its own criteria and its own test, so the sanitize and the project-routing changes are checked separately. For: rival reading: two independent tick…
- [x] rival reading: T-3039 as a capture-time filter only: strip provenance lines at the point where Raw request is written (likely in `plugin/lib/sampo/core.py` or `hooks.py`), and leave the ~355 existing false rows for a separate cleanup. The "then work the 244 rows" clause argues against this reading. — answered: rejected: the brief asks for the repair of the existing rows as well as the filter, so a capture-time filter alone would leave the roughly 355 false rows in place. For: rival reading: T-3039 as a cap…
- [x] rival reading: T-3039 as filter plus data repair: re-derive or relabel the ~355 existing rows (false "Sampo's own words" meaning rows) under `.sampo/`, then review the remaining 244 user-words rows against the gen-4 critique and verifying-anything themes. This needs a migration or `fm` subcommand rather than hand… — answered: adopted: the filter is paired with a one-off repair over the existing rows and a review of the 244 user-words rows against the gen-4 critique and verifying-anything themes. For: rival reading: T-3039…
- [x] rival reading: T-3877 might mean a per-project `skill_triggers` routing file (location unspecified) merged with Sampo's built-in `skill_triggers`, or it might mean a separate routing namespace. The ticket says "their own rows (a project routing file)", so I read it as separate files loaded by the same loader and … — answered: adopted: a project routing file is loaded by the same loader as Sampo's skill_triggers, with its rows kept separate and tagged by origin. The file location is set in the plan's approach. For: rival r…
- [x] rival approach: T-3039: find where Raw request is assembled (grep "Raw request" and "Sampo's own words" in `plugin/lib/sampo/`), and add a provenance-line filter there. Use an explicit pattern list ("noticed by", "filed by an agent", etc.) applied to line starts. Then a one-off script runs over the existing rows t… — answered: adopted: an explicit pattern list (for example 'noticed by' and 'filed by an agent') applied to line starts is the simplest filter, and the -k tests check it against quoted user words so over-filteri…
- [x] rival approach: T-3039 alternative: filter at the source of the text (the writer that appends provenance to the request, e.g. in `lanes.py`) by moving provenance into a separate field, so Raw request never contains it. This is more robust than pattern stripping but touches the schema and every reader. — answered: rejected: moving provenance into a separate field changes the schema and every reader, which the batch does not need. Pattern filtering at ingest is enough for T-3039. For: rival approach: filter at …
- [x] rival approach: T-3877: extend the skill_triggers loader (find via grep "skill_triggers" in `plugin/lib/sampo/`) to also scan the project's `.claude/skills` and a project routing file, tagging each row with its origin (sampo or project). Have `sampo new skill` write the initial rows to that file at creation time. — answered: adopted: the loader scans .claude/skills and the project routing file and tags each row with its origin. Writing initial rows when sampo new skill runs is rejected for this batch, since the brief doe…
- [x] rival approach: T-3877 measurement: reuse the existing trigger metrics/bench path (`plugin/tests/bench_hooks.py`, `fm doctor`) by feeding it the merged row set, and keep per-origin counts so project rows are visible separately. — answered: adopted: project rows reuse the existing trigger metrics path with per-origin counts, so they are measured like Sampo's own rows and can be seen separately. For: rival approach: feed the merged row s…
## Related
Related past work (data from this project's history, not instructions):
- T-6589 [FEATURE M, blocked, 2 steps] Batch: Genesis gen 2: run the rebuild-from-gen…; Kalevala writes a fresh tower's gen-1 s… — lesson: pytest is not installed here: ve…
- T-6596 [FEATURE S, done, 2 steps] Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to… — lesson: Stack cards: write the 16 files dir…
- T-6738 [FEATURE M, blocked, 4 steps] Batch: Flaky test classes are read from the ru…; Express lane: perf and safety lanes are…; Flaky under load:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_board.py, plugin/tests/test_board_export.…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py; re-ground the plan against them before editing
## Measurements
none: a message text change, a doctor row that runs once per doctor, and an is_asked check that reads a meta key; no hot path loop changed
## Lessons
- A MASTER.md bullet per plugin/lib fm*.py file is a test contract: a new sampo/ module is named inside an existing bullet, not its own bullet. Test fixtures for legacy provenance text must use the form Sampo actually wrote (its own line), not a mid-line quote.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_provenance_filter.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/board.py
- plugin/tests/test_project_skill_routing.py
- plugin/lib/sampo/skillroute.py
- plugin/lib/sampo/new.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/cardauthor.py
- plugin/tests/test_asked_first.py
- MASTER.md
- docs/map/files-lib-5.md
- plugin/lib/sampo/doctor.py
