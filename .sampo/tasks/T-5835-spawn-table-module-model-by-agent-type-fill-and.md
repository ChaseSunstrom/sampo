---
id: T-5835
type: FEATURE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/spawn.py, plugin/tests/test_spawn.py, docs/map/]
depends_on: []
source: user
created: 2026-11-22T11:53:12Z
updated: 2026-11-22T20:00:44Z
asked: derived
builder_model: haiku
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:00:41Z
plan0_scope: [plugin/lib/sampo/spawn.py, plugin/tests/test_spawn.py, docs/map/]
pilot_for: 2026-11-22T12:06:56Z
builder_returned: 2026-11-22T12:06:56Z
reviewed_tip: f500581224c7e8924b0b0a84f38da687a0aa18ef
accepted_at: 1795356956.8
lane_stop_tip: 300553da3b74c6c98d4fed3be2d754043164bef2
lane_stop: merged 2026-11-22T15:10:10Z
ptier: normal
ptier_why: claimed M; 6 files; 405 changed lines; no linked test for plugin/lib/fmspawn.py, plugin/lib/sampo/spawn.py
verified: strong
unproven: [docs]
---
# Spawn table module: model by agent type, fill and lookup rules (part 1 of T-5768)
## Raw request
> Spawn table module: model by agent type, fill and lookup rules (part 1 of T-5768)
## Interpretation
Reading 1: a pure module plugin/lib/sampo/spawn.py holds the one table (agent type to model) and the two pure rules (fill a missing model, refuse an untyped lookup), with no I/O and no hook, so the Claude Code Agent hook (part 2), the headless claude -p builders and the cost view (part 3) all read one place. Reading 2: put the table and rules inside hooks.py next to the Agent branch. Chosen: Reading 1, because the user's steer (2026-11-22 02:30) says the table is Sampo's, not Claude Code's, and hooks.py (8167 lines) only runs under Claude Code.
## Assumptions (confidence)
- The type arrives as tool_input.subagent_type, bare (fm-scout) or namespaced (sampo:fm-scout, foreman:fm-scout); c.ns_names(name) already lists every namespace, so matching on the bare name after stripping a known prefix is enough (90%)
- A lookup prompt is recognised by a short regex on its first 300 characters (where is, which files, find, locate, grep for, what does X say); a false negative only costs the default spend, a false positive costs one retry that the refusal text spells out (75%)
- fm-resolver gets sonnet from the table as the parent plan says, although plugin/agents/fm-resolver.md says haiku today; the table, not the frontmatter, is the one place the plan names, and part 2 applies it only when no model was passed (70%)
- SAMPO_SPAWN_TABLE=off is read through the same env mirror as other SAMPO_ switches (core.mirror_env), so the FOREMAN_ spelling works too (85%)
## Acceptance criteria
- [x] spawn.fill gives a spawn with no model its type's table model (fm-scout, Explore and claude-code-guide haiku; fm-builder, fm-reviewer, fm-recon, fm-resolver, fm-fixer, fm-reproducer and Plan sonnet), leaves an explicit model alone, reads sampo: and foreman: namespaced types, and SAMPO_SPAWN_TABLE=off returns the input untouched — verify with `python3 plugin/tests/run.py test_spawn -k fill`
- [x] spawn.lookup_refusal names the typed agent for a general-purpose or untyped spawn whose prompt is a lookup (where is, which files, find), returns None for a build or research prompt or any typed agent, and never raises on a malformed input — verify with `python3 plugin/tests/run.py test_spawn -k lookup`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the agent frontmatter model: lines in plugin/agents/*.md. Outcome: no new code for Sampo's own agents. Fails because a built-in type (general-purpose, Explore, Plan) has no frontmatter, a call that passes the session model overrides it, and nothing is shared with the headless builders. 2) do less: keep the table as a dict inside hooks.py. Outcome: one file fewer. Fails because the headless claude -p builders and sampo cost would import the 8167-line hooks module to read nine lines. 3) a pure spawn.py: TABLE, model_for(type), fill(tool_input) returning the rewritten input or None, lookup_refusal(tool_input) returning the refusal text or None, enabled(). Outcome: the hook, serve.py and cost.py import one tiny module that is unit-tested without a hook payload. Fails if the regex for a lookup is too loose, which part 2's hook test and the off switch bound. Choice 3 (85%): one table, pure and cheap to test, matching the steer that every spawn path reads one Sampo module.
## Risks and rollback
A wrong table row moves one type to a weaker or dearer model; the table is nine lines and covered by one test per row. A loose lookup regex refuses a real build; the refusal names the typed agent and the off switch. The module has no callers until part 2 lands, so it cannot change behaviour alone. Rollback: git revert the commit (a new file and its test), or SAMPO_SPAWN_TABLE=off once wired.
## Execution prompt
## Steps
1. [x] Write plugin/tests/test_spawn.py first: the table per type incl. namespaced names, an explicit model standing, the off switch, malformed tool_input, lookup prompts refused naming fm-scout, a build and a research prompt passing; run it red
2. [x] Add plugin/lib/sampo/spawn.py: TABLE, model_for(type), fill(tool_input), lookup_refusal(tool_input), enabled(); pure, no I/O, so the hook, the headless builders and the cost view read one table; run test_spawn green
3. [x] Add the docs/map line and MASTER.md entry for the new module; run test_docs
## Resume here
## Docs impact
MASTER.md fmspawn bullet, docs/map/files-lib-8.md entry
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_spawn` → ✗ exit 1 · Ran 1 tests in 13.7s (2 jobs, 16 at a time; slowest: Spawn 0s, loader._FailedTest 0s; cpu 12.4 s); 1 more green in the cache / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 3a692e8b8d75] [world c30dcdb9a4] (2026-11-22T12:01:48Z)
- (step 2) `python3 plugin/tests/run.py test_spawn` → ✗ exit 1 (never ran: the test module test_spawn couldn't import) · Ran 2 tests in 3.4s (2 jobs, 16 at a time; slowest: Fill 0s, Lookup 0s; cpu 3.2 s); 2 more green in the cache / FAILED (2 classes: test_spawn.Fill, test_spawn.Lookup) [ran] [tree d3b1eca9a13c] [world c30dcdb9a4] (2026-11-22T12:02:18Z)
- (step 2) `python3 plugin/tests/run.py test_spawn` → exit 0 · Ran 16 tests in 9.0s (2 jobs, 16 at a time; slowest: Lookup 0s, Fill 0s; cpu 6.2 s); 2 more green in the cache / OK [ran] [tree c526097493af] [world c30dcdb9a4] (2026-11-22T12:02:37Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 96 tests in 24.5s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 2s, Site 2s; cpu 28.7 s); 32 more green in the cache / OK [ran] [tree f2045fd82453] [world c30dcdb9a4] (2026-11-22T12:03:21Z)
- (step 2) `python3 plugin/tests/run.py test_spawn.py` → exit 0 · Ran 22 tests in 11.7s (3 jobs, 16 at a time; slowest: AgentFiles 0s, Lookup 0s, Fill 0s; cpu 8.8 s); 2 more green in the cache / OK [ran] [tree fd1b00703bc3] [world c30dcdb9a4] (2026-11-22T12:05:53Z)
- (audit intent) `ac 1-2: test_spawn fill 8 and lookup 7 OK; 24 tests after the one-source fix` → pass: one pure module fills a spawn's missing model and refuses a lookup sent to a general agent [tree 49c399d3a046] (2026-11-22T12:07:14Z)
- (audit adversary) `checked an explicit model and malformed input` → pass: an explicit model stands; fill never mutates its input; neither rule raises; SAMPO_SPAWN_TABLE=off returns the input [tree 49c399d3a046] (2026-11-22T12:07:15Z)
- (audit edge) `checked a missing, unreadable or odd agents folder and files` → pass: falls back to the built-in table without raising; binary, empty or directory .md files skipped [tree 49c399d3a046] (2026-11-22T12:07:15Z)
- (audit operator) `checked I/O per call` → pass: agent files read once per process and cached; os.listdir once across calls (tested) [tree 49c399d3a046] (2026-11-22T12:07:15Z)
- (audit maintainer) `read spawn.py and the map entry` → pass: plugin/agents frontmatter is the one source for sampo types; TABLE keeps built-ins only; SPAWN_TABLE in OPERATOR_SWITCHES [tree 49c399d3a046] (2026-11-22T12:07:15Z)
- (audit intent) `ac 1-2: test_spawn fill 8 and lookup 7 OK; 24 tests after the one-source fix; recovery fixed the train's PluginIds red: spawn.py takes c.NAMESPACES and the test builds the old id with c.ns_names; whole repo-shape set 467 OK, test_spawn 23 OK` → pass: one pure module fills a spawn's missing model and refuses a lookup sent to a general agent [tree bbc46f6c41af] (2026-11-22T14:15:54Z)
- (audit adversary) `checked an explicit model and malformed input` → pass: an explicit model stands; fill never mutates its input; neither rule raises; SAMPO_SPAWN_TABLE=off returns the input [tree bbc46f6c41af] (2026-11-22T14:15:54Z)
- (audit edge) `checked a missing, unreadable or odd agents folder and files` → pass: falls back to the built-in table without raising; binary, empty or directory .md files skipped [tree bbc46f6c41af] (2026-11-22T14:15:54Z)
- (audit operator) `checked I/O per call` → pass: agent files read once per process and cached; os.listdir once across calls (tested) [tree bbc46f6c41af] (2026-11-22T14:15:55Z)
- (audit maintainer) `read spawn.py and the map entry` → pass: plugin/agents frontmatter is the one source for sampo types; TABLE keeps built-ins only; SPAWN_TABLE in OPERATOR_SWITCHES [tree bbc46f6c41af] (2026-11-22T14:15:55Z)
- (ac 1) `python3 plugin/tests/run.py test_spawn -k fill` → exit 0 · Ran 16 tests in 1.7s (3 jobs, 16 at a time; slowest: SpawnChokepoint 0s, AgentFiles 0s, Fill 0s; cpu 1.4 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:38:15Z)
- (ac 2) `python3 plugin/tests/run.py test_spawn -k lookup` → exit 0 · Ran 14 tests in 2.0s (2 jobs, 16 at a time; slowest: SpawnChokepoint 1s, Lookup 0s; cpu 1.6 s) / OK [ran] [tree 87ee164b5c68] [world c30dcdb9a4] (2026-11-22T19:38:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f50058122)` → as recorded before the merge, after lane tip f50058122 [tree 87ee164b5c68] (2026-11-22T19:38:15Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f50058122)` → as recorded before the merge, after lane tip f50058122 [tree 87ee164b5c68] (2026-11-22T19:38:15Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f50058122)` → as recorded before the merge, after lane tip f50058122 [tree 87ee164b5c68] (2026-11-22T19:38:15Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f50058122)` → as recorded before the merge, after lane tip f50058122 [tree 87ee164b5c68] (2026-11-22T19:38:15Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f50058122)` → as recorded before the merge, after lane tip f50058122 [tree 87ee164b5c68] (2026-11-22T19:38:15Z)
## Log
- 2026-11-22T11:53:12Z created
- 2026-11-22T11:53:16Z set priority=urgent
- 2026-11-22T11:56:37Z set priority=urgent
- 2026-11-22T11:56:38Z part of T-5768
- 2026-11-22T11:59:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5835.builder.md
- 2026-11-22T12:00:41Z focused
- 2026-11-22T12:00:41Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:04:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T14:02:52Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-11-22T14:05:45Z land: parked: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-11-22T14:07:12Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a415325f374ea8257 removed, work kept on worktree-agent-a415325f374ea8257 (forced: accepted lane parked by the running land at 08:05 (trunk conflict or a repo-shape red on the merged tree); its builder returned long ago; recover cannot see the park until the land ends (T-5852 not landed yet))
- 2026-11-22T14:07:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5835.builder.md
- 2026-11-22T14:07:58Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aee26175b2bbe0753: its start point is now this checkout's (was 433d38da1); work done in the other is not in this diff
- 2026-11-22T14:07:58Z focused
- 2026-11-22T14:14:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:10Z merged worktree-agent-aee26175b2bbe0753 in merge train
- 2026-11-22T19:37:08Z scope: widened by the lane diff reviewed and merged at tip f50058122 (land)
- 2026-11-22T19:38:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:38:47Z done
- 2026-11-22T19:38:47Z land: close commit pending
- 2026-11-22T20:00:41Z committed c27b43887 (1 file)
- 2026-11-22T20:00:44Z land: close committed
- 2026-11-22T20:00:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aee26175b2bbe0753
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5837 [FEATURE M, planned, 3 steps] Agent PreToolUse spawn chokepoint: fill the model by updatedInput, refuse a lookup, log type and model (part 2 of T-5768)
- T-5838 [FEATURE M, planned, 3 steps] Headless builders and sampo cost --agents read the spawn table (part 3 of T-5768)
- T-5768 [PERFORMANCE L, planned, 3 steps] One spawn chokepoint for the Agent tool. A PreToolUse rule fills a missing model from…
- decision 2026-10-30: [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] Genesis standing rule: coverage by grid — coverage.md (fm genesis put): rows = the 13 …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Close fields
CHANGELOG: A pure spawn module holds the one agent-type to model table, fills a spawn's missing model from it and refuses a lookup sent to a general agent, for the Agent hook, headless builders and cost view to share (T-5835).
TITLE: Spawn table module: model by agent type, fill and lookup rules (T-5835)
LESSON: A new SAMPO_ env switch must be added to run.OPERATOR_SWITCHES in the same change, or test_run.EnvClassified fails.
NUMBERS: none: a new pure module with no runtime caller yet
DOCS: MASTER.md fmspawn bullet, docs/map/files-lib-8.md entry
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/files-lib-2.md, docs/map/files-lib-8.md, docs/map/ops-1.md, docs/map/ops-2.md, docs/map/ops-5.md; re-ground the plan against them before editing
## Measurements
none: a new pure module with no runtime caller yet
## Lessons
- A new SAMPO_ env switch must be added to run.OPERATOR_SWITCHES in the same change, or test_run.EnvClassified fails.
## Plan gaps
- failed first: step 1 Write plugin/tests/test_spawn.py first: the table per type incl. namespaced names, an explicit mode…
- failed first: step 2 Add plugin/lib/sampo/spawn.py: TABLE, model_for(type), fill(tool_input), lookup_refusal(tool_input)…
## Files touched
- plugin/tests/test_spawn.py
- plugin/lib/sampo/spawn.py
- plugin/lib/fmspawn.py
- MASTER.md
- docs/map/files-lib-8.md
- plugin/tests/run.py
