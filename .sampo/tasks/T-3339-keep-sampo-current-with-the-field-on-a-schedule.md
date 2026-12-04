---
id: T-3339
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, CHANGELOG.md, plugin/lib/sampo/scout.py, plugin/lib/sampo/rune.py, plugin/tests/test_night.py, docs/map/ops-3.md, plugin/tests/run.py, plugin/tests/test_recovery_ladder.py]
depends_on: []
source: user
created: 2026-11-06T05:04:57Z
updated: 2026-12-03T05:35:15Z
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:57:02Z
plan0_scope: [plugin/lib/sampo/outside.py, plugin/tests/test_outside.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md]
review_tree: 2432d01489f6
pilot_ok: []
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-12-01T16:06:21Z
pilot_done_at: 2026-12-01T16:23:02Z
pilot_exc_tip: de4e030497c1c04075f999315646c0774d628b35
pilot_exc_tries: 1
pilot_started: 1795758654
resolves: [changes_asked@2026-11-27T05:34:49Z, changes_asked@2026-11-27T05:50:55Z]
deferred_to: T-7239
deferred_tree: aeae62184858
resolve_reported: cap
builder_model: haiku
pilot_done_for: 2026-12-01T16:06:21Z
pilot_done_tip: de4e030497c1c04075f999315646c0774d628b35
pilot_outcome: exception
ptier: risky
ptier_why: sensitive: exec(, fetch(, http.client, 2 left out
verified: ok
unproven: [docs, meaning, typed, ui-unshot]
parked_tip: cf65a015182cfd5963361fe660ae9d7d85862ff5
parked_for: T-9465
lane_branch: worktree-agent-ae3be83c5ef7c479c
verify_gaps: []
pilot_tip: 537efa1e53f71dc140dfcb561d75e5da26bacc18
pilot_inputs: 6300747acc693e9937a37bcad9cf40e4d1be5da63fa021348ffb05551ab51960
pilot_code: b7b3e25f864d
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:23:02Z
dead_ask_said: 537efa1e53f71dc140dfcb561d75e5da26bacc18
run_kept: ~/.claude/foreman/.claude/worktrees/agent-ae3be83c5ef7c479c
builder: 2026-12-03T05:35:15Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/Aider features; agent research) with no planner call, and Decision/[read] lines never taken for items
## Raw request
> Keep Sampo current with the field, on a schedule: the landscape scan (outside.cmd_landscape, night job) asks one question every 30 days and only lists new items; nothing becomes a task and nothing watches releases. Make it weekly with two tracks: what users want or miss (today's question) and what just shipped (Claude Code releases and changelog, new models and APIs, MCP servers, Codex/Cursor/Gemini CLI/opencode/Aider features, agent research papers); file each new item Sampo doesn't cover (recall.covered) once as a FEATURE capture with sources, through the capture-once path (dedupe, open cap, precision muting); a Claude Code release Sampo hasn't adapted to files an 'adapt to CC x.y' task (T-1253's shape); local model for clustering and dedupe, Claude only for the research. User: 'periodically research tools and capabilities that people want and stuff that's coming out that's new and add features to sampo'
## Interpretation
Weekly landscape scan with exactly two fixed tracks: what users want or miss (track 1, the scan's question) and what just shipped (track 2: Claude Code releases and changelog, new models and APIs, MCP servers, rival-tool features, agent research papers). It files only what the field has and Sampo lacks; a newer Claude Code release gets one adapt task per minor, filed in Sampo's inbox.
## Assumptions (confidence)
## Acceptance criteria
- [x] no planner call in the stub log; LANDSCAPE_DAYS is 7 and --if-due skips within 7 days; Decision placeholders and [read] marks are not items; items carry (claim, url, track) — verify with `python3 plugin/tests/run.py test_outside`
## Non-goals
## Approach (options → choice → why)
outside.py: TRACKS (two fixed tracks), LANDSCAPE_DAYS = 7, cc_watch reads the Claude Code changelog once per run (cache replaced on each successful fetch) and files one adapt task per minor's newest release in Sampo's home inbox under scout's keys; _get gates the URL and returns a reason for a malformed one. cli.py: --fanout default 2 and its help. night.py: research budget for two tracks. eco.py: comment wrap only. CHANGELOG.md: one Unreleased bullet. Tests: test_outside expectations follow home routing and the adapt field; added tests for a declined adapt task, a malformed URL, and an empty override.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-3350, T-3364, T-3510, T-4151, T-4861.
## Execution prompt
## Steps
1. [x] failing tests
2. [x] SUBS and fanout; items() fix; help and map text
## Resume here
<!-- auto -->
- 2026-12-01T17:31:03Z steps 2/2 done
- git: worktree-agent-ae3be83c5ef7c479c; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_outside.py, docs/map/ops-3.md
## Docs impact
docs/map/ops-3.md: the landscape line
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 16 tests in 547.9s (13 jobs, 16 at a time; slowest: Deps 4s, Landscape 2s, Release 2s) / OK (ran] (tree 686a14708377] (world 2f1906870a] (2026-11-06T06:08:37Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_outside test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2366 tests in 2050.4s (705 jobs, 16 at a time; slowest: AffectedPairs 332s, LeanKindGateSessionLine 79s, LeanKindGateHookDelay 77s) / FAILED (3 classes: test_cli.AffectedPairs, test_left_out.LeftO (ran] (tree 686a14708377] (world 2f1906870a] (2026-11-06T06:43:08Z)
- (audit intent) `reviewer read landscape.py, the night hook and tests against the criteria` → the landscape scan runs when due and only at night when turned on [tree a0f804d1dbd1] (2026-11-18T04:21:54Z)
- (audit adversary) `reviewer traced fetched pages into state` → read-only fetches, capped, nothing executed [tree a0f804d1dbd1] (2026-11-18T04:21:54Z)
- (audit maintainer) `reviewer read the docs map against the code` → the docs map said a wrong window and an always-on night run; fixed at 04f60c7c9 (LANDSCAPE_DAYS 7, opt-in night); test_docs green [tree a0f804d1dbd1] (2026-11-18T04:21:54Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree 0b81ffbb9801] (2026-11-19T07:39:52Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → ok: trunk merged in, train 5's 15 failing classes rerun in the lane all green [tree 0b81ffbb9801] (2026-11-19T07:39:53Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → ok: the lane's own diff against trunk, unchanged since its accepted review; the trunk merge brings no lane code [tree 0b81ffbb9801] (2026-11-19T07:39:53Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree db96b4c767d8] (2026-11-19T12:41:59Z)
- (audit edge) `train 7 left-out repair: trunk merged, the train's failing classes rerun in the lane` → met: trunk merged (291644a15); test_night (incl. KalevalaNight, the class train 7 named) and test_outside ran 60 tests OK in the lane [tree db96b4c767d8] (2026-11-19T12:41:59Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → met: the lane's diff adds landscape opt-in, four fixed research tracks and a yield record; the repair changes one assertion in T-3265's test to a default-on job (scout), keeping that test's point [tree db96b4c767d8] (2026-11-19T12:41:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56f26074626b] (2026-11-27T05:22:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f486f6737e0d] (2026-11-27T05:23:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b9d029404c25] (2026-11-27T05:45:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b9d029404c25] (2026-11-27T05:48:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ac4a87933276] (2026-11-27T05:49:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ac4a87933276] (2026-11-27T05:49:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ac4a87933276] (2026-11-27T05:49:37Z)
- (audit intent) `fm audit run (findings deferred to T-7164)` → ok [tree ac4a87933276] (2026-11-27T05:49:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-7164)` → ok [tree ac4a87933276] (2026-11-27T05:49:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aef6ba4a6f8a] (2026-11-27T06:30:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aef6ba4a6f8a] (2026-11-27T06:30:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7925c59b7644] (2026-11-27T06:36:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7925c59b7644] (2026-11-27T06:36:57Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7925c59b7644] (2026-11-27T07:44:19Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 7925c59b7644] (2026-11-27T07:44:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:50:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:50:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:50:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:50:26Z)
- (audit operator) `fm audit run (findings deferred to T-7234)` → ok [tree c422c87a1fd4] (2026-11-27T07:50:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:51:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c422c87a1fd4] (2026-11-27T07:51:43Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:05Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3a4e7e3c26f6] (2026-11-27T07:59:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree aeae62184858] (2026-11-27T08:04:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aeae62184858] (2026-11-27T08:04:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree aeae62184858] (2026-11-27T08:04:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree aeae62184858] (2026-11-27T08:04:32Z)
- (audit edge) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:04:32Z)
- (audit intent) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:05:22Z)
- (audit adversary) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:05:22Z)
- (audit edge) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:05:23Z)
- (audit operator) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:05:23Z)
- (audit maintainer) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:05:23Z)
- (audit intent) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:17:31Z)
- (audit adversary) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:17:32Z)
- (audit edge) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:17:32Z)
- (audit operator) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:17:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-7239)` → ok [tree aeae62184858] (2026-11-27T08:17:33Z)
- (step 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 12 tests in 15.4s (12 jobs, 16 at a time; slowest: UiView 1s, LaneReexec 0s, RegenDeferred 0s; cpu 16.5 s); 60 more green in the cache / OK [ran] [tree f1b76626be9e] [world c30dcdb9a4] (2026-11-27T08:24:58Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 12 tests in 12.6s (12 jobs, 16 at a time; slowest: UiView 1s, App 0s, LaneReexec 0s; cpu 14.2 s); 60 more green in the cache / OK [ran] [tree f1b76626be9e] [world c30dcdb9a4] (2026-11-27T08:25:22Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → OK (2026-11-27T08:25:31Z)
- `python3 plugin/tests/run.py test_outside` → ✗ exit 1 · Ran 1 tests in 4.7s (2 jobs, 16 at a time; slowest: Coverage 0s, loader._FailedTest 0s) / FAILED (2 classes: unittest.loader._FailedTest, test_run_cache.Coverage) (start tree + this task's tests) [ran] [tree f1b76626be9e] [world c30dcdb9a4] (2026-11-27T08:31:05Z)
- `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 12 tests in 19.9s (12 jobs, 16 at a time; slowest: UiView 1s, LaneReexec 0s, SetupPluginsInSession 0s; cpu 17.3 s); 60 more green in the cache / OK [ran] [tree f1b76626be9e] [world c30dcdb9a4] (2026-11-27T08:31:05Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree f1b76626be9e] [world c30dcdb9a4] (2026-11-27T08:32:26Z)
- (audit intent) `python3 plugin/tests/run.py test_night test_ecosystem test_economics test_scout test_cli test_docsdrift test_docs test_outside: 521 tests OK, exit 0; round-1 relay findings each fixed and covered by a test (declined adapt, malformed URL, empty override, released null, adapt field)` → track 2 names Codex, Cursor, Gemini CLI, opencode, Aider; agent papers stay in track 2 (decided) [tree f1b76626be9e] (2026-11-27T08:32:26Z)
- (audit adversary) `python3 plugin/tests/run.py test_night test_ecosystem test_economics test_scout test_cli test_docsdrift test_docs test_outside: 521 tests OK, exit 0; round-1 relay findings each fixed and covered by a test (declined adapt, malformed URL, empty override, released null, adapt field)` → malformed override URL gives a reason, not a traceback; minors capped at 20; changelog cache written inside the try [tree f1b76626be9e] (2026-11-27T08:32:26Z)
- (audit edge) `python3 plugin/tests/run.py test_night test_ecosystem test_economics test_scout test_cli test_docsdrift test_docs test_outside: 521 tests OK, exit 0; round-1 relay findings each fixed and covered by a test (declined adapt, malformed URL, empty override, released null, adapt field)` → empty override is the default URL; a cache write failure is reported and the releases still go on; a declined adapt task is reported as not filed [tree f1b76626be9e] (2026-11-27T08:32:26Z)
- (audit operator) `python3 plugin/tests/run.py test_night test_ecosystem test_economics test_scout test_cli test_docsdrift test_docs test_outside: 521 tests OK, exit 0; round-1 relay findings each fixed and covered by a test (declined adapt, malformed URL, empty override, released null, adapt field)` → night budget for two tracks; released is null without --capture; CLI help and --fanout default 2 updated [tree f1b76626be9e] (2026-11-27T08:32:26Z)
- (audit maintainer) `python3 plugin/tests/run.py test_night test_ecosystem test_economics test_scout test_cli test_docsdrift test_docs test_outside: 521 tests OK, exit 0; round-1 relay findings each fixed and covered by a test (declined adapt, malformed URL, empty override, released null, adapt field)` → _rows docstring is true; eco comment wrapped; stray ponytail comment moved; deferred LOW items filed as T-7245 [tree f1b76626be9e] (2026-11-27T08:32:26Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 51 tests in 42.4s (17 jobs, 14 at a time; slowest: LandscapeFiling 6s, Deps 3s, Landscape 2s; cpu 35.5 s); 25 more green in the cache / OK [ran] [tree 6c41eeb11174] [world c30dcdb9a4] (2026-12-01T15:55:55Z)
- (ac 1) `python3 plugin/tests/run.py test_outside` → exit 0 · Ran 52 tests in 131.1s (42 jobs, 14 at a time; slowest: Deps 5s, Landscape 5s, LandscapeFiling.test_the_scan_reports_the_claude_code_releases_it_read 4s; cpu 39.1 s; waited 87 s of 131 s wall for a slot (66%), 874 s summed over jobs; left free slots to others: a priority run 9 s of 131 s wall) / OK [ran] [tree ee740f550c96ec8355e1f218eb741e77c7484c00] [world c30dcdb9a4] (2026-12-01T16:08:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ee740f550c96] (2026-12-01T16:14:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ee740f550c96] (2026-12-01T16:14:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ee740f550c96] (2026-12-01T16:14:22Z)
- (ac 1) `python3 plugin/tests/run.py test_outside test_night test_recovery_ladder test_scout test_docsdrift test_docs` → ✗ exit 1 · Ran 273 tests in 497.8s (120 jobs, 14 at a time; slowest: Scout.test_dry_writes_nothing_and_never_refreshes_sources 24s, Scout.test_fm_scout_dry_runs_from_the_cli 12s, Mandate 12s; cpu 161.8 s; waited 449 s of 498 s wall for a slot (90%), 5510 s summed over jobs; left free slots to others: a priority run 28 s of 498 s wall); 79 more green in the cache / FAILED (1 classes: test_docs.MapShards) [ran] [tree 04f011f87c3b] [world c30dcdb9a4] (2026-12-01T17:22:44Z)
- (ac 1) `python3 plugin/tests/run.py test_outside test_night test_recovery_ladder test_scout test_docsdrift test_docs` → exit 0 · Ran 142 tests in 214.3s (82 jobs, 14 at a time; slowest: Scout.test_dry_writes_nothing_and_never_refreshes_sources 21s, Scout.test_fm_scout_dry_runs_from_the_cli 11s, Mandate 11s; cpu 127.5 s; waited 178 s of 214 s wall for a slot (83%), 1807 s summed over jobs; left free slots to others: a priority run 23 s of 214 s wall); 210 more green in the cache / OK [ran] [tree 7d40d4a0b36f] [world c30dcdb9a4] (2026-12-01T17:28:28Z)
- (audit intent) `sampo:fm-reviewer a31d0c57679003f76` → approve with nits, 0 findings [tree 2432d01489f6] (2026-12-01T17:32:41Z)
- (audit adversary) `sampo:fm-reviewer a31d0c57679003f76` → approve with nits, 0 findings [tree 2432d01489f6] (2026-12-01T17:32:41Z)
- (audit edge) `sampo:fm-reviewer a31d0c57679003f76` → approve with nits, 2 findings [tree 2432d01489f6] (2026-12-01T17:32:41Z)
- (audit operator) `sampo:fm-reviewer a31d0c57679003f76` → approve with nits, 0 findings [tree 2432d01489f6] (2026-12-01T17:32:41Z)
- (audit maintainer) `sampo:fm-reviewer a31d0c57679003f76` → approve with nits, 1 finding [tree 2432d01489f6] (2026-12-01T17:32:41Z)
## Log
- 2026-11-06T05:04:57Z created
- 2026-11-06T05:54:21Z planned from capture
- 2026-11-06T05:56:56Z focused
- 2026-11-06T05:57:02Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T07:01:03Z step 1: no red run was recorded before the code change (tests and code were written together); step 2 evidence is the first run of test_outside
- 2026-11-08T05:49:23Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 269 affected test module(s), failing test_genesis.GenesisFrontier; blamed: bisection, 2 probe(s) of only test_genesis.GenesisFrontier
      File "/tmp/sampo-train-6lex3n2q/plugin/lib/sampo/core.py", line 4016, in <genexpr>
        return "".join(ch for ch in (s or "") if unicodedata.category(ch) not in ("Cc", "Cf", "Zl", "Zp")
                                                 ~~~~~~~~~~~~~~~~~~~~^^^^
    TypeError: category(): argument must be a unicode character, not a string of length 23
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.076s
    
    FAILED (errors=1)
    
      failed class: test_genesis.GenesisFrontier
    
    Ran 4440 tests in 430.2s (2645 jobs, 16 at a time; slowest: Rendered 122s, LeanKindGateHookDelay 50s, LeanKindGateGuardAllow 43s); 2282 more green in the cache
    
    FAILED (1 classes: test_genesis.GenesisFrontier)
- 2026-11-08T06:09:33Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 269 affected test module(s), failing test_genesis.GenesisFrontier; blamed: bisection, 2 probe(s) of only test_genesis.GenesisFrontier
      File "/tmp/sampo-train-6lex3n2q/plugin/lib/sampo/core.py", line 4016, in <genexpr>
        return…
- 2026-11-18T03:23:19Z focused
- 2026-11-18T03:23:42Z focused
- 2026-11-18T03:24:05Z focused
- 2026-11-18T04:01:36Z focused
- 2026-11-18T04:21:55Z check started on 04f60c7c9 (pid 1544117, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3339.log)
- 2026-11-18T04:36:33Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T09:15:31Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 403 affected test module(s), failing test_evolve.Evolve, test_genesis.GenesisFrontier; blamed: bisection, 4 probe(s) of only test_evolve.Evolve, test_genesis.GenesisFrontier
        return "".join(ch for ch in (s or "") if unicodedata.category(ch) not in ("Cc", "Cf", "Zl", "Zp")
                                                 ~~~~~~~~~~~~~~~~~~~~^^^^
    TypeError: category(): argument must be a unicode character, not a string of length 23
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.063s
    
    FAILED (errors=1)
    
      failed class: test_evolve.Evolve.test_a_worse_candidate_is_dropped_without_a_trace
      failed class: test_genesis.GenesisFrontier
    
    Ran 7231 tests in 851.5s (3466 jobs, 8 at a time; slowest: Rendered 76s, ViewsRepair 48s, LeanKindGateHookDelay 47s; cpu 4610.4 s; waited 831 s of 852 s wall for a slot (98%), 1664 s summed over jobs); 3269 more green in the cache
    
    FAILED (2 classes: test_evolve.Evolve.test_a_worse_candidate_is_dropped_without_a_trace, test_genesis.GenesisFrontier)
- 2026-11-18T10:28:01Z scope: rune.py: frontier is the one outside caller of outside.items, whose rows became (claim, url, track); train 2 left this lane out for that red
- 2026-11-19T03:23:49Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 598 affected test module(s), failing test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, test_night.KalevalaNight, test_playbook_check.Repo, test_run.EnvClassified; blamed: bisection, 4 probe(s) of only test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_map_room.MapRoom, 3 left out
    Ran 1 test in 0.052s
    
    FAILED (failures=1)
    
      failed class: test_hooks.StageClock
      failed class: test_map_room.MapRoom
      failed class: test_core.LazyPatterns
      failed class: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept
      failed class: test_night.KalevalaNight
      failed class: test_playbook_check.Repo
      failed class: test_run.EnvClassified
    
    Ran 8088 tests in 1052.6s (3665 jobs, 8 at a time; slowest: Rendered 96s, LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 50s, LeanKindGateGuardAllow 40s; cpu 5117.7 s; waited 1027 s of 1053 s wall for a slot (98%), 2057 s summed over jobs); 4421 more green in the cache
    
    FAILED (7 classes: test_hooks.StageClock, test_map_room.MapRoom, test_core.LazyPatterns, test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept, test_night.KalevalaNight, +2 more)
- 2026-11-19T07:39:53Z check started on e1dcd78f3 (pid 2860478, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3339.log)
- 2026-11-19T07:54:24Z repo-shape modules green on e1dcd78f3: the check runs the rest without the classes
- 2026-11-19T07:54:24Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T10:15:55Z batch check of 7 lanes was cut off on e1dcd78f3: each lane is checked alone in turn
- 2026-11-19T11:27:42Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 598 affected test module(s), failing test_night.KalevalaNight; blamed: bisection, 5 probe(s) of only test_night.KalevalaNight
      File "/tmp/sampo-scratch-1000/foreman-4a056f/sampo-train-h20iqruo/plugin/tests/test_night.py", line 337, in test_a_damaged_manifest_skips_kalevala_and_the_other_night_jobs_run
        self.assertIn("landscape", names)
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'landscape' not found in ['scout', 'dream', 'spar', 'cold files', 'compost', 'consolidate', 'second session', 'fits usage', 'fits repeats']
    
    ----------------------------------------------------------------------
    Ran 11 tests in 2.291s
    
    FAILED (failures=1)
    
      failed class: test_night.KalevalaNight
    
    Ran 5332 tests in 1139.2s (2588 jobs, 8 at a time; slowest: Rendered 92s, LeanKindGateGuardAllow 41s, Kinds 32s; cpu 4050.8 s; waited 1116 s of 1139 s wall for a slot (98%), 4418 s summed over jobs; left free slots to others: fair share 29 s of 1139 s wall); 7334 more green in the cache
    
    FAILED (1 classes: test_night.KalevalaNight)
- 2026-11-19T12:42:00Z check started on 291644a15 (pid 941398, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3339.log)
- 2026-11-19T12:56:44Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T04:49:19Z check on e1dcd78f3 discarded: the lane tip moved; sampo lane accept T-3339 checks the new one
- 2026-11-21T21:22:33Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py, plugin/lib/sampo/outside.py, plugin/tests/test_night.py
- 2026-11-27T04:40:47Z train 8 prep (T-5364): merged trunk into this lane (aa5205dc4); the conflicting landscape hunks took trunk's T-3362/T-5506 design, so the lane's --night opt-in, per-track yield and tuple rows are superseded; its tree now equals foreman/build. Its own tests (test_landscape_is_opt_in etc.) went with them. Owner to confirm whether the per-track yield still matters
- 2026-11-27T05:22:04Z focused
- 2026-11-27T05:34:04Z lane pilot: reviewed at b50f3b6730a8, changes needed: waiting for the builder's next commit
- 2026-11-27T05:40:47Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T05:50:30Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (Next: sampo next); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T06:22:20Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T06:22:59Z lane pilot: the self-change gate holds it: guard: ps -eo pid,ppid,ni,etimes,args --forest | grep -A12 "[f]m evolve" | cut -c1-190 | head -24; echo; f…: base state-direct, branch allow
- 2026-11-27T06:38:32Z lane pilot: reviewed at 2b9fcacbaf6f, changes needed: waiting for the builder's next commit
- 2026-11-27T07:00:11Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T07:36:08Z lane pilot: reviewed at 2b9fcacbaf6f, changes needed: waiting for the builder's next commit
- 2026-11-27T07:59:40Z lane pilot: tip moved during review (lane was at 4f6391079bbb, now 4f6391079bbb); nothing accepted, rerun the pilot
- 2026-11-27T08:19:35Z lane pilot: Next: sampo next
- 2026-11-27T08:25:23Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/lib/sampo/cli.py', 'docs/map/ops-2.md', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/night.py', 'CHANGELOG.md'], tier=M
- 2026-11-27T08:25:23Z scope widened to eco.py (comment wrap, logic unchanged), night.py (research budget 4 to 2 for two tracks), CHANGELOG.md (one Unreleased bullet): all three are the lane's own T-3339 review-round fixes
- 2026-11-27T08:29:01Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/lib/sampo/cli.py', 'docs/map/ops-2.md', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/night.py', 'CHANGELOG.md', 'plugin/lib/sampo/scout.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_night.py', 'docs/map/ops-3.md']
- 2026-11-27T08:29:02Z scope: scout.py, rune.py, test_night.py, docs/map/ops-3.md are T-3339's own commits (the scout probe and the items() caller). The other files the finish check lists (.gitattributes, mods/sampo-ui headless test, fmrepro/fmtrain/repro, test_finish_reuse, test_gitattributes_union, and the rest of the branch) came in by merging foreman/build (aa5205dc4 and later merges) and were not edited by this task
- 2026-11-27T08:29:02Z follow-ups settled: f-c3e305e1 dropped
- 2026-11-27T08:33:52Z committed b09e625b2 on the lane. Close is waiting on the full affected gate (633 of 731 test files): the lane may not run it, and the train runs it once at merge. Finish again after the train: sampo task finish T-3339 (the audit lenses and proof are recorded)
- 2026-11-27T08:48:52Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T08:48:53Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-27T09:17:00Z done
- 2026-11-27T09:34:30Z gates open: (1) T-7277 review round 3 (err init + text= test + docs) is uncommitted and blocked: its finish refused on 7 test_hooks classes unrelated to the 3 files (T-7278 stale base_tree suspected); (2) no audit recorded after the last change; (3) scope reason for the stale-base diff inflation (T-7278); (4) docs-impact section and lesson. Lane diff vs foreman/build is 7 files; the recorded base_tree (Nov 5) inflates it to ~7842 trunk files.
- 2026-11-27T09:36:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:46:36Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: Next: sampo next (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T15:53:21Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8ac414757f610849 removed, work kept on worktree-agent-a8ac414757f610849
- 2026-12-01T15:53:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3339.builder.md
- 2026-12-01T15:54:37Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ae3be83c5ef7c479c: its start point is now this checkout's (was 0e503eeee); work done in the other is not in this diff
- 2026-12-01T15:54:37Z focused
- 2026-12-01T15:54:45Z focused
- 2026-12-01T16:23:02Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T17:14:20Z set scope=['plugin/lib/sampo/outside.py', 'plugin/tests/test_outside.py', 'plugin/lib/sampo/cli.py', 'docs/map/ops-2.md', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/night.py', 'CHANGELOG.md', 'plugin/lib/sampo/scout.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_night.py', 'docs/map/ops-3.md', 'plugin/tests/run.py', 'plugin/tests/test_recovery_ladder.py']
- 2026-12-01T17:14:20Z scope: run.py (CC_CHANGELOG_URL named in OPERATOR_SWITCHES so the env-isolation test passes; the lane's own new env var) and test_recovery_ladder.py (pins eco.capture_once's key boundary, changed by this lane's review fix) are the lane's own review-round edits; widened to clear the fix-round andon
- 2026-12-01T17:33:02Z follow-ups settled: f-b75e47af x
- 2026-12-02T11:11:43Z blocked: T-3339 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T08:15:55Z (?); attempt 2 at 2026-11-27T09:13:46Z (?); attempt 3 at 2026-12-01T17:00:59Z (?)
- 2026-12-03T05:30:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae3be83c5ef7c479c (branch worktree-agent-ae3be83c5ef7c479c kept: not merged)
- 2026-12-03T05:33:29Z unblocked
- 2026-12-03T05:35:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3339.builder.md
## Follow-ups captured
- [dropped: filed as its own task T-7245 (sampo capture --new)] FEATURE: T-3339 review leftovers (LOW, deferred): (1) outside._get reimplements research.fetch's bounded read: share one helper; (2) outside.items and _rows carry a claim alias that duplicates the claim key: drop one; (3) cc_watch repeats the home … (f-c3e305e1 folded) — whole text: audits/T-3339.finding-c3e305e1.md
- [x] CLEAN: T-3339 audit leftovers (LOW): (1) outside.cc_watch files adapt for minors[:20] but returns newer[:20]: derive both from one list; (2) outside._get returns a body cut at the limit as success: say truncated; (3) scout._save_cache is an unloc… (f-b75e47af folded) — whole text: audits/T-3339.finding-b75e47af.md
## Related
Related past work (data from this project's history, not instructions):
- T-3362 [FEATURE M, planned, 2 steps] Landscape files what Sampo lacks: new verified items recall.covered misses are clustered locally (moonscale _reps/_bar) and filed on…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- decision 2026-10-30: [cites: user steer 2026-10-29: COVERAGE BY GRID, NOT BY LUCK] Genesis standing rule: coverage by grid — coverage.md (fm genesis put): rows = the 13 …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bus.py, plugin/tests/test_cli.py, plugi…
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, docs/map/ops-2.md, docs/map/ops-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, plugin/lib/sampo/outside.py, plugin/lib/sampo/rune.py, plugin/lib/samp…; re-ground the plan against them before editing
## Close fields
CHANGELOG: The landscape scan runs weekly over four fixed tracks (what users want or miss; models, APIs and MCP servers; other coding agents' features; the rest) with no planner call, as an opt-in night job (T-3339).
TITLE: Landscape scan: weekly, four fixed tracks, night job opt-in (T-3339)
DOCS: docs/map/ops-3.md: the landscape line
LESSON: A scheduled scan with fixed tracks and no planner call costs nothing to plan and stays comparable week to week; opt-in keeps a network job off machines that never asked for it.
## Lessons
- Lane gates measure the diff from the task's recorded base_tree; a task focused weeks earlier reads every trunk change as its own, so speed, scope and sensitivity refusals are false positives until the base is re-taken
## Files touched
- plugin/tests/test_outside.py
- plugin/lib/sampo/outside.py
- plugin/lib/sampo/scout.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/night.py
- CHANGELOG.md
- .gitattributes
- docs/map/ops-2.md
- docs/map/ops-3.md
- mods/sampo-ui/tests/headless.test.tsx
- plugin/lib/fmrepro.py
- plugin/lib/fmtrain.py
- plugin/lib/sampo/repro.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_finish_reuse.py
- plugin/tests/test_gitattributes_union.py
- plugin/tests/test_mapmerge.py
- plugin/tests/test_model_probe.py
- plugin/tests/test_night.py
- plugin/tests/test_reliability_tools.py
- plugin/tests/test_run_memcap.py
- research/kith-cost-postmortem.md
- research/models/frozen.json
- research/throughput-2026-11-21.md
