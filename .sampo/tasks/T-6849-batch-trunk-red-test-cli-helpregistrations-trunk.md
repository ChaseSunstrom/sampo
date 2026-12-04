---
id: T-6849
type: FIX
tier: M
status: blocked
priority: normal
scope: [MASTER.md, CHANGELOG.md, docs/map/ops-1.md]
depends_on: [T-8892]
source: trunk-red
created: 2026-11-26T01:51:51Z
updated: 2026-12-03T13:39:28Z
asked: derived
batch: [T-6333, T-6372, T-6383, T-6390, T-6532, T-6538, T-6544, T-6545]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_cli.py -q]
lane: ~/.claude/foreman.lanes/T-6849
lane_branch: foreman/T-6849
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T00:49:36Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_cli.py]
lane_started: 2026-11-30T00:49:42Z
builder_model: sonnet
review_tree: 55439ac2d3ec
ptier: trivial
ptier_why: docs only
verified: strong
unproven: [docs, meaning]
lane_passed: {"tree": "006167738d8ce336b0f15eab7415d830e669d359", "cmds": ["python3 plugin/tests/run.py test_cli -k HelpRegistrations", "python3 plugin/tests/run.py test_docs -k PluginFiles", "python3 plugin/tests/run.py test_guard -k KnownVars", "python3 plugin/tests/run.py test_kalevala_landed -k Landed", "python3 plugin/tests/run.py test_map_room -k MapRoom", "python3 plugin/tests/run.py test_panels_term -k Look", "python3 plugin/tests/run.py test_panels_term -k Width", "python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims"]}
pilot_tip: 907f269ff1e034d2c0595b681504aebd85b09965
pilot_inputs: aaf2fcd71dfbe1e3eba39e0c0a9b14992d3f603923e9d2c0064fb347fb0f2286
pilot_code: 953cd67d7267
pilot_ok: [adversary:907f269ff1e034d2c0595b681504aebd85b09965]
pilot_reason: changes needed: intent after 4 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-30T04:19:31Z, run_unfinished@2026-11-30T16:39:49Z, run_unfinished@2026-11-30T21:21:33Z]
run_kept: ~/.claude/foreman.lanes/T-6849
pilot_started: 1796063243
resolves: [changes_asked@2026-11-30T17:44:18Z, changes_asked@2026-11-30T18:27:24Z]
pilot_for: tip:907f269ff1e034d2c0595b681504aebd85b09965
pilot_done_at: 2026-12-01T02:21:10Z
pilot_exc_tip: 907f269ff1e034d2c0595b681504aebd85b09965
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:58Z
deferred_to: T-9000
deferred_tree: 03d31f14c491
reviewed_tip: bb6ec296bd6c429cb587a324b36de87c24992275
accepted_tip: bb6ec296bd6c429cb587a324b36de87c24992275
accepted_at: 1796064205.9
lane_stop: refused 2026-11-30T19:13:27Z
lane_stop_tip: bb6ec296bd6c429cb587a324b36de87c24992275
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T02:53:09Z
changes_asked_tree: 55439ac2d3ec
paused_tree: 55439ac2d3ecd2fcced2ce14aec7982644f0c0c4
pilot_done_for: tip:907f269ff1e034d2c0595b681504aebd85b09965
pilot_done_tip: 907f269ff1e034d2c0595b681504aebd85b09965
pilot_outcome: exception
dead_ask_said: 28bd360e79323cbab8ad305163778d7f081dfa24
parked_tip: 907f269ff1e034d2c0595b681504aebd85b09965
parked_for: T-9761
---
# Batch: Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi…
## Raw request
> T-6333: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 3 left out
> 
> The full suite fails these classes on trunk before 1bcaa150a (the verify of T-5027 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6372: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 3 left out
> 
> The full suite fails these classes on trunk before 9f08ed2b1 (the verify of T-5031 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6383: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 3 left out
> 
> The full suite fails these classes on trunk before ae533a6e6 (the verify of T-5034 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6390: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 3 left out
> 
> The full suite fails these classes on trunk before 202ba5f20 (the verify of T-5035 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6532: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out
> 
> The full suite fails these classes on trunk before c2f9ba2e8 (the verify of T-5039 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6538: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out
> 
> The full suite fails these classes on trunk before 9a07598c0 (the verify of T-5040 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6544: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out
> 
> The full suite fails these classes on trunk before d132b5ab9 (the verify of T-5044 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
> T-6545: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, 4 left out
> 
> The full suite fails these classes on trunk before 644238c85 (the verify of T-5082 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
## Interpretation
Reading 1: do T-6333, T-6372, T-6383, T-6390, T-6532, T-6538, T-6544, T-6545 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6849. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6333: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_cli -k HelpRegistrations`
- [x] T-6372: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_docs -k PluginFiles`
- [x] T-6383: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_guard -k KnownVars`
- [x] T-6390: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_kalevala_landed -k Landed`
- [x] T-6532: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_map_room -k MapRoom`
- [x] T-6538: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_panels_term -k Look`
- [x] T-6544: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_panels_term -k Width`
- [x] T-6545: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,… works — verify with `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims`
## Non-goals
## Approach (options → choice → why)
1. use what exists: bisect the listed failing classes with plugin/tests/run.py against the parent commits named in the brief, to find the commit that turned each one red, and fix the shared cause. Likely outcome: the eight classes share one or two root causes. Fails if: they are red on every ancestor, which points to environment or a shared fixture. 2. do less: skip or mark the failing classes. Fails if: it breaks the brief's rule to fix them, and it hides real failures. 3. fix each class separately. Fails if: they share one root cause and the work repeats. Choice 1 (60%): the brief says the red predates each merge, so a shared root cause is likely, and bisecting finds it. Test names are unconfirmed; check them against plugin/tests before the first red run.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [ ] T-6333: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…  <- CURRENT
2. [x] T-6372: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
3. [x] T-6383: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
4. [x] T-6390: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
5. [x] T-6532: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
6. [x] T-6538: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
7. [x] T-6544: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
8. [x] T-6545: Trunk red: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars,…
## Resume here
<!-- auto -->
- 2026-11-30T00:59:49Z steps 8/8 done
- git: foreman/T-6849; 1 uncommitted: MASTER.md
- touched since last checkpoint: MASTER.md
## Docs impact
MASTER.md: 13 file-map index lines cut to first words + shard link; full text already in docs/map shards (none else needed)
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_cli -k HelpRegistrations 2>&1 | tail -60` → exit 0 · Ran 2 tests in 7.2s (1 jobs, 7 at a time; slowest: HelpRegistrations 0s; cpu 5.3 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-30T00:50:17Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_cli -k HelpRegistrations 2>&1 | tail -60` → exit 0 · Ran 2 tests in 7.2s (1 jobs, 7 at a time; slowest: HelpRegistrations 0s; cpu 5.3 s) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-30T00:50:17Z)
- (ac 5) `timeout 600 python3 plugin/tests/run.py test_map_room -k MapRoom 2>&1 | grep -v '^$' | head -80` → ✗ exit 1 · Ran 7 tests in 1.9s (1 jobs, 7 at a time; slowest: MapRoom 0s; cpu 1.4 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-30T00:51:58Z)
- (step 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 7 at a time; slowest: HelpRegistrations 0s; cpu 1.2 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:53:33Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 1.5s (1 jobs, 7 at a time; slowest: PluginFiles 0s; cpu 1.1 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:53:37Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 6.8s (1 jobs, 7 at a time; slowest: KnownVars 5s; cpu 5.3 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:53:45Z)
- (step 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 4.6s (1 jobs, 7 at a time; slowest: Landed 3s; cpu 3.6 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:53:51Z)
- (step 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 7 at a time; slowest: MapRoom 1s; cpu 1.4 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:53:54Z)
- (step 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 9.7s (4 jobs, 7 at a time; slowest: Look.test_the_depth_follows_the_terminal 4s, Look.test_titles_labels_and_stats_are_real_text 3s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 2s; cpu 7.5 s; waited 8 s of 10 s wall for a slot (80%), 17 s summed over jobs) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:54:05Z)
- (step 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 8.1s (1 jobs, 7 at a time; slowest: Width 6s; cpu 5.4 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:54:15Z)
- (step 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 2.0s (1 jobs, 7 at a time; slowest: ReadmeClaims 0s; cpu 1.2 s) / OK [ran] [tree 2638b4ac224e] [world c30dcdb9a4] (2026-11-30T00:54:18Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → ✗ exit 1 · Ran 7 tests in 9.8s (1 jobs, 7 at a time; slowest: MapRoom 1s; cpu 6.4 s) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:05:19Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 2.6s (1 jobs, 7 at a time; slowest: MapRoom 1s; cpu 1.5 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:05:19Z)
- (audit intent) `fm-reviewer (read-only): compared the cut index lines with the brief and the test` → room claim refuted: test_map_room OK at 10081 bytes of room; seven of eight verify commands already pass on base 6f55c5dc8, only test_map_room was red (MASTER.md over room cap, 2 index lines over 160); fixed by trimming index lines to first words + shard link [tree deb84a60fcea] (2026-11-30T01:05:22Z)
- (audit adversary) `fm-reviewer (read-only): killsafe index line and each cut line checked for lost shard links and markdown breakage` → killsafe rule restored in the index line (159 chars, shard files-lib-8 holds the full rule); cut lines keep their shard links; no backtick or paren imbalance [tree deb84a60fcea] (2026-11-30T01:05:23Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 7 at a time; slowest: HelpRegistrations 0s; cpu 1.2 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 1.9s (1 jobs, 7 at a time; slowest: PluginFiles 0s; cpu 1.2 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 8.3s (1 jobs, 7 at a time; slowest: KnownVars 6s; cpu 5.6 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 6.1s (1 jobs, 7 at a time; slowest: Landed 4s; cpu 3.9 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T01:05:19Z [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 11.3s (4 jobs, 7 at a time; slowest: Look.test_the_depth_follows_the_terminal 4s, Look.test_titles_labels_and_stats_are_real_text 3s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 2s; cpu 7.7 s; waited 9 s of 11 s wall for a slot (81%), 17 s summed over jobs) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 8.3s (1 jobs, 7 at a time; slowest: Width 7s; cpu 5.6 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (ac 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 7 at a time; slowest: ReadmeClaims 0s; cpu 1.2 s) / OK [ran] [tree deb84a60fcea] [world c30dcdb9a4] (2026-11-30T01:06:34Z)
- (audit self) `fm-reviewer pass on the MASTER.md index trim: intent and adversary; test_map_room, test_docs, test_doctor and the other map tests green (228 run, OK)` → no findings [tree deb84a60fcea] (2026-11-30T01:06:34Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 7 at a time; slowest: HelpRegistrations 0s; cpu 1.3 s) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 2.0s (1 jobs, 7 at a time; slowest: PluginFiles 0s; cpu 1.2 s) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 8.2s (1 jobs, 7 at a time; slowest: KnownVars 6s; cpu 5.6 s) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 27.3s (1 jobs, 7 at a time; slowest: Landed 5s; cpu 4.0 s; waited 20 s of 27 s wall for a slot (74%), 20 s summed over jobs) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 8.3s (1 jobs, 7 at a time; slowest: MapRoom 1s; cpu 1.5 s; waited 5 s of 8 s wall for a slot (66%), 5 s summed over jobs) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 10.7s (4 jobs, 7 at a time; slowest: Look.test_the_depth_follows_the_terminal 4s, Look.test_titles_labels_and_stats_are_real_text 3s, Look.test_fills_are_true_colour_half_blocks_and_thin_lines_braille 1s; cpu 7.5 s; waited 6 s of 11 s wall for a slot (56%), 16 s summed over jobs) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 7.9s (1 jobs, 7 at a time; slowest: Width 6s; cpu 5.3 s) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (ac 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 2.0s (1 jobs, 7 at a time; slowest: ReadmeClaims 0s; cpu 1.2 s) / OK [ran] [tree ca2f4cbd5d6c5bc70e7edf99230942600682a866] [world c30dcdb9a4] (2026-11-30T01:08:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ca2f4cbd5d6c] (2026-11-30T01:09:26Z)
- `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 25.0s (1 jobs, 16 at a time; slowest: HelpRegistrations 1s; cpu 1.6 s; waited 20 s of 25 s wall for a slot (81%), 20 s summed over jobs) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:45:10Z)
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 9.8s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 1.5 s; waited 6 s of 10 s wall for a slot (64%), 6 s summed over jobs) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:45:21Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 31.0s (1 jobs, 16 at a time; slowest: KnownVars 8s; cpu 6.2 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:45:55Z)
- `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 11.2s (1 jobs, 16 at a time; slowest: Landed 7s; cpu 4.7 s) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:46:08Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 5.6s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 1.8 s) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:46:15Z)
- `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 20.6s (1 jobs, 16 at a time; slowest: Look 16s; cpu 9.4 s) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:46:38Z)
- `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 12.9s (1 jobs, 16 at a time; slowest: Width 8s; cpu 6.5 s) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:46:53Z)
- `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 5.6s (1 jobs, 16 at a time; slowest: ReadmeClaims 1s; cpu 1.5 s) / OK [ran] [tree 0ab6ba9e7a07] [world c30dcdb9a4] (2026-11-30T16:47:00Z)
- `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 15.5s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.7 s; waited 10 s of 15 s wall for a slot (67%), 10 s summed over jobs) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:51:00Z)
- `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 4.5s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 1.6 s) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:51:07Z)
- `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 12.0s (1 jobs, 16 at a time; slowest: KnownVars 9s; cpu 6.1 s) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:51:21Z)
- `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 10.8s (1 jobs, 16 at a time; slowest: Landed 7s; cpu 4.6 s) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:51:34Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 17.4s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 1.9 s; waited 13 s of 17 s wall for a slot (73%), 13 s summed over jobs) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:51:54Z)
- `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 13.9s (1 jobs, 16 at a time; slowest: Look 10s; cpu 8.6 s) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:52:09Z)
- `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 51.3s (1 jobs, 16 at a time; slowest: Width 29s; cpu 7.5 s; waited 20 s of 51 s wall for a slot (39%), 20 s summed over jobs) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:53:03Z)
- `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 4.7s (1 jobs, 16 at a time; slowest: ReadmeClaims 0s; cpu 1.6 s) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:53:10Z)
- (audit self) `re-read the MASTER.md and CHANGELOG.md diff against HEAD after the last edit; fmkillsafe index line 160 chars with kill_other/killpg_other, shard files-lib-8 holds the full rule; skills line 153 chars; test_map_room room 10013 bytes; the eight criteria re-recorded on this tree` → no findings [tree 66a55cceb236] (2026-11-30T16:53:35Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → ✗ exit 1 · Ran 7 tests in 24.1s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 7.4 s; waited 11 s of 24 s wall for a slot (44%), 11 s summed over jobs) / FAILED (1 classes: test_map_room.MapRoom) (start tree + this task's tests) [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:54:36Z)
- `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 31.2s (1 jobs, 16 at a time; slowest: MapRoom 7s; cpu 2.5 s; waited 20 s of 31 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree 66a55cceb236] [world c30dcdb9a4] (2026-11-30T16:54:36Z)
- (audit self) `self re-read after the last edit; test_map_room red on the start tree and green here; the eight criteria green on this tree` → no findings [tree 66a55cceb236] (2026-11-30T16:54:59Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 1.6 s) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 12.6s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 1.5 s; waited 9 s of 13 s wall for a slot (74%), 9 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 31.1s (1 jobs, 16 at a time; slowest: KnownVars 7s; cpu 6.2 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 25.4s (1 jobs, 16 at a time; slowest: Landed 7s; cpu 4.7 s; waited 15 s of 25 s wall for a slot (59%), 15 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 19.3s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 1.9 s; waited 14 s of 19 s wall for a slot (74%), 14 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 20.3s (1 jobs, 16 at a time; slowest: Look 14s; cpu 9.0 s) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 30.7s (1 jobs, 16 at a time; slowest: Width 9s; cpu 6.5 s; waited 16 s of 31 s wall for a slot (54%), 16 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (ac 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 20.4s (1 jobs, 16 at a time; slowest: ReadmeClaims 0s; cpu 1.5 s; waited 17 s of 20 s wall for a slot (85%), 17 s summed over jobs) / OK [ran] [tree 66a55cceb23662e6128ad60262602500cfac5fd8] [world c30dcdb9a4] (2026-11-30T17:06:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 66a55cceb236] (2026-11-30T17:08:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 66a55cceb236] (2026-11-30T17:08:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af7780899f17] (2026-11-30T17:10:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree af7780899f17] (2026-11-30T17:10:20Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 11.6s (1 jobs, 16 at a time; slowest: HelpRegistrations 0s; cpu 6.3 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 8.3s (1 jobs, 16 at a time; slowest: PluginFiles 1s; cpu 6.1 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 18.0s (1 jobs, 16 at a time; slowest: KnownVars 7s; cpu 10.7 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 30.1s (1 jobs, 16 at a time; slowest: Landed 18s; cpu 17.9 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 33.2s (1 jobs, 16 at a time; slowest: MapRoom 4s; cpu 7.4 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 23.6s (1 jobs, 16 at a time; slowest: Look 9s; cpu 13.3 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 15.4s (1 jobs, 16 at a time; slowest: Width 6s; cpu 10.9 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (ac 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 8.7s (1 jobs, 16 at a time; slowest: ReadmeClaims 0s; cpu 6.2 s) / OK [ran] [tree 2c2585449577421fd32a79edfe02590c1f260c1f] [world c30dcdb9a4] (2026-11-30T18:04:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2c2585449577] (2026-11-30T18:05:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2c2585449577] (2026-11-30T18:05:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2835af884b92] (2026-11-30T18:08:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2835af884b92] (2026-11-30T18:08:03Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k HelpRegistrations` → exit 0 · Ran 2 tests in 18.5s (1 jobs, 16 at a time; slowest: HelpRegistrations 1s; cpu 7.5 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles` → exit 0 · Ran 10 tests in 17.6s (1 jobs, 16 at a time; slowest: PluginFiles 1s; cpu 7.0 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 3) `python3 plugin/tests/run.py test_guard -k KnownVars` → exit 0 · Ran 24 tests in 28.4s (1 jobs, 16 at a time; slowest: KnownVars 12s; cpu 12.0 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala_landed -k Landed` → exit 0 · Ran 12 tests in 29.3s (1 jobs, 16 at a time; slowest: Landed 18s; cpu 19.6 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 20.4s (1 jobs, 16 at a time; slowest: MapRoom 2s; cpu 7.8 s; waited 7 s of 20 s wall for a slot (35%), 7 s summed over jobs) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 6) `python3 plugin/tests/run.py test_panels_term -k Look` → exit 0 · Ran 4 tests in 29.3s (1 jobs, 16 at a time; slowest: Look 19s; cpu 14.3 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 7) `python3 plugin/tests/run.py test_panels_term -k Width` → exit 0 · Ran 4 tests in 26.6s (1 jobs, 16 at a time; slowest: Width 8s; cpu 11.8 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (ac 8) `python3 plugin/tests/run.py test_readme_claims -k ReadmeClaims` → exit 0 · Ran 7 tests in 8.0s (1 jobs, 16 at a time; slowest: ReadmeClaims 0s; cpu 6.6 s) / OK [ran] [tree 006167738d8ce336b0f15eab7415d830e669d359] [world c30dcdb9a4] (2026-11-30T18:37:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 006167738d8c] (2026-11-30T18:41:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 03d31f14c491] (2026-11-30T18:43:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 03d31f14c491] (2026-11-30T18:43:19Z)
- (audit intent) `fm audit run (findings deferred to T-9000)` → ok [tree 03d31f14c491] (2026-11-30T18:43:20Z)
- (step 1) `~/.local/bin/pytest plugin/tests/test_cli.py -q -p no:cacheprovider -k HelpRegistrations` → exit 0 · ..                                                                       [100%] / 2 passed, 166 deselected in 0.27s [ran] [tree ae931b27690e] [world c30dcdb9a4] (2026-11-30T21:27:26Z)
- (audit self) `re-read the full lane diff after the changelog rewrite: all five cut MASTER.md lines were over 160 chars on base (175/314/620/242/314); each full text is in its shard (files-1 plugin/skills rows, files-lib-8 fmkillsafe, ops-1 parked lanes moved byte-identical, ops-3 run units + plan left); MASTER.md 79,537 bytes leaves 10,463 room; all eight batch verify commands re-run OK in this lane` → clean: changelog now names all eight classes and all five lines; no code changed [tree ae931b27690e] (2026-11-30T21:28:24Z)
- (step 1) `python3 -m pytest --version; python3 -m pytest -q plugin/tests/test_cli.py plugin/tests/test_docs.py plugin/tests/test_guard.py plugin/tests/test_kalevala_landed.py plugin/tests/test_map_room.py plugin/tests/test_panels_term.py plugin/tests/test_readme_claims.py` → ✗ exit 1 · SUBFAILED(arg='fm run --service=$S') plugin/tests/test_guard.py::PluginChanges::test_plugin_mcp_and_config_changes_need_the_users_yes / 2 failed, 664 passed, 8450 subtests passed in 733.90s (0:12:13) [ran] [tree ae931b27690e] [world c30dcdb9a4] (2026-11-30T21:40:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-11-30T21:45:47Z)
- (audit self) `re-read the merged lane diff vs foreman/build: CHANGELOG one line, MASTER.md parked-lanes index line now links ops-1, ops-1 holds the 621-byte full note byte-identical to the pre-cut MASTER text; trunk had linked files-lib-6, which lacks it; MASTER.md 77,798 bytes; eight batch classes rerun OK on the merged tree` → clean: trunk already cut the five lines and fixed MapRoom; this lane's net change is the restored note + link; PluginChanges/DataPythonAfter red on trunk are T-8892's [tree 55439ac2d3ec] (2026-11-30T21:48:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-12-01T12:44:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-12-01T12:44:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-12-01T18:20:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-12-01T18:20:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 55439ac2d3ec] (2026-12-01T23:02:33Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 55439ac2d3ec] (2026-12-02T02:53:10Z)
## Log
- 2026-11-26T01:51:51Z created
- 2026-11-27T14:13:11Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:13:21Z planning pass: scope plugin/lib/sampo/cli.py, plugin/tests/test_cli.py
- 2026-11-30T00:49:33Z lane: ~/.claude/foreman.lanes/T-6849 on foreman/T-6849
- 2026-11-30T00:49:36Z focused
- 2026-11-30T00:49:36Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T00:49:54Z focused
- 2026-11-30T00:53:30Z scope: MASTER.md widened in (step 5 test_map_room needs 10 KB room; index lines trimmed to first words + shard link, full text already in docs/map shards)
- 2026-11-30T01:05:39Z scope: MASTER.md edited after the earlier scope note: 13 index lines (then killsafe restored); the map room test (step 5 of this batch) needs the room
- 2026-11-30T01:06:49Z done
- 2026-11-30T01:07:02Z committed 5907b53fd9 (2 files)
- 2026-11-30T01:07:25Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T16:44:37Z set scope=['plugin/lib/sampo/cli.py', 'plugin/tests/test_cli.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-30T16:53:34Z scope: MASTER.md and CHANGELOG.md are the trunk-red fix's files (test_map_room reads MASTER.md; the CHANGELOG line records it)
- 2026-11-30T16:56:50Z done
- 2026-11-30T16:57:17Z committed 4a9571c47b (2 files)
- 2026-11-30T17:03:18Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:01:51Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T18:08:05Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T18:34:03Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T19:13:27Z land: parked: its change lands in CHANGELOG.md::* (task T-9010 (session bc38e64d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T21:46:05Z lane pilot: changes needed: intent after 4 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T21:50:28Z scope: docs/map/ops-1.md holds the full parked-lanes note the MASTER.md index line now links (trunk's link pointed at files-lib-6, which lacks it); base moved to the merged foreman/build tip faf1db2b2f04b1f40b475cf6d6c6be1147e2943d
- 2026-11-30T21:50:30Z set scope=['MASTER.md', 'CHANGELOG.md', 'docs/map/ops-1.md']
- 2026-11-30T21:50:46Z surface waived: the lane's own change is docs only (CHANGELOG, MASTER.md link, docs/map/ops-1.md note); board.py/live.py/panels.py came in only through the foreman/build merge, unchanged by this lane
- 2026-11-30T21:50:47Z scope: every file outside [MASTER.md, CHANGELOG.md, docs/map/ops-1.md] came from merging foreman/build (907f269ff1); git diff HEAD^2 HEAD shows only those three
- 2026-11-30T21:51:40Z set depends_on=['T-8892']
- 2026-11-30T21:51:45Z blocked: all eight batch classes pass on the merged tree (907f269ff1) and the close gates are met except one: the capability miss keyed on a previous session's 7-file 'python3 -m pytest' command. pytest is present (uv tool) and that command ran 664 passed, 2 failed: test_guard.PluginChanges ('fm run --service=$S' → plugin, test wants system) and test_guard.DataPythonAfter (BASH_ENV + curl|python3 → pipe-shell, test wants system), trunk reds owned by active T-8892. Once T-8892 lands: merge foreman/build, re-run that exact command via sampo task evidence with PYTHONPATH=~/.local/share/uv/tools/pytest/lib/python3.13/site-packages, then sampo task finish (changelog, lenses and notes already set)
- 2026-11-30T21:51:53Z follow-ups settled: f-b4a7e527 x
- 2026-11-30T22:32:15Z lane pilot: reviewed at 907f269ff1e0, changes needed: waiting for the builder's next commit
- 2026-11-30T23:20:27Z lane pilot: reviewed at 907f269ff1e0, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:25Z lane pilot: reviewed at 907f269ff1e0, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:17Z lane pilot: reviewed at 907f269ff1e0, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:10Z lane pilot: reviewed at 907f269ff1e0, changes needed: waiting for the builder's next commit
- 2026-12-03T13:39:28Z scope: test_context_tax.py and test_parallel.py come in only through the trunk merge (git diff foreman/build...foreman/T-6849 touches CHANGELOG.md, MASTER.md, docs/map/ops-1.md only)
## Follow-ups captured
- [x] FIX: a capability miss on a module (pytest) stays open once the module is found and run (PYTHONPATH to the uv tool), when the keyed command exits 1 only on trunk reds another task owns (T-6849: 664 passed, 2 fail in test_guard PluginChanges/Dat… (f-b4a7e527 folded) — whole text: audits/T-6849.finding-b4a7e527.md
## Related
Related past work (data from this project's history, not instructions):
- T-6838 [FIX M, planned, 8 steps] Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi…
- T-6826 [FIX M, planned, 8 steps] Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_run.EnvClass…
- T-8335 [FIX M, planned, 8 steps] Batch: Trunk red: test_big_tiers.TiersUnchange…; Trunk red: test_big_tiers.TiersUnchange…; Trunk red: test_big_tiers.Ti…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Why not caught
plugin/tests/test_map_room.py (room floor and 160-char index test) would catch it; it was red on trunk because index lines grew past the limit
## Lessons
- MASTER.md's room floor (10 KB under the 90000-byte cap) is met only while index lines stay short; a lane that lengthens index lines reds test_map_room
## Files touched
- MASTER.md
- CHANGELOG.md
