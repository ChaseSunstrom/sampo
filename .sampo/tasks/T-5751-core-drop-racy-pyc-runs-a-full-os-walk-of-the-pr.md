---
id: T-5751
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py]
depends_on: []
source: discovered
created: 2026-11-22T08:14:56Z
updated: 2026-12-02T05:05:24Z
planned_by: run-plan
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-02T01:54:28Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/tests/test_core.py]
builder_model: haiku
review_tree: fa1897265e04
ptier: normal
ptier_why: claimed M; 87 changed lines
verified: strong
dead_ask_said: d48b5b024b20f8e1284650ab27c3ae86d53cc75f
deferred_to: T-9878
deferred_tree: b3e06a56e65c
pilot_tip: 15a3e7f38720377954b7ab6c0457b372a167de68
pilot_inputs: b4a26ce80535f02fcb7a382aa4b479d45523225365bb4298c2248e497b1e26c0
pilot_code: 953cd67d7267
pilot_ok: [intent:15a3e7f38720377954b7ab6c0457b372a167de68, adversary:15a3e7f38720377954b7ab6c0457b372a167de68, edge:15a3e7f38720377954b7ab6c0457b372a167de68]
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-12-02T03:19:18Z]
reviewed_tip: b501fc88ca186638e04a00445909a0f46697fb74
accepted_tip: b501fc88ca186638e04a00445909a0f46697fb74
accepted_at: 1796182629.7
builder_returned: 2026-12-02T04:03:06Z
returned_tip: b501fc88ca186638e04a00445909a0f46697fb74
lane_stop: merged 2026-12-02T05:05:08Z
---
# core._drop_racy_pyc runs a full os.walk of the project root (target/ included) on every…
## Raw request
> core._drop_racy_pyc runs a full os.walk of the project root (target/ included) on every c.run_command, so every onwrite rule and hook command in a Rust project (kith: target/ holds hundreds of thousands of files) pays seconds outside its timeout; skip target/ and other build dirs, or cache the walk by mtime (T-5600 review)
## Interpretation
- Reading 1 (chosen): core._drop_racy_pyc (core.py ~2111) walks the whole project root on every run_command, target/ included, so a Rust project pays seconds per rule. Skip build directories such as target/ and cache nothing else in this step. - Reading 2 (ruled out): remove the walk. Ruled out: it drops racy .pyc files a run may have written, which the walk exists to find.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Rust project's target/ directory is not walked — verify with `python3 plugin/tests/run.py test_core`
- [x] a .pyc outside the skipped directories is still dropped — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
1. Option A (chosen, 80%): add target/ and the other generated build directories to the skip list next to the dot dirs, node_modules and site-packages. Likely outcome: a Rust project's walk covers only its source tree, so the seconds-per-rule cost drops in the common case. Fails if: a real source directory shares a build directory's name and a racy .pyc under it is missed. 2. Option B: cache the walk by root mtime. Deferred: the skip list removes the cost in the common case; cache it only if the walk stays slow. Fails if: writes into subdirectories do not change the root mtime, so a racy .pyc is missed. 3. Option C: walk only the directories the command names. Rejected: a command may write anywhere. Fails if: racy .pyc files outside the named directories are left behind. 4. use-what-exists: keep the skip list already in _drop_racy_pyc unchanged. Likely outcome: target/ is still walked and the cost remains. Fails if: the cost comes from target/, which this list does not cover. 5. do-less: skip target/ only, with no other build directories and no cache. This is option A's first half. Likely outcome: the Rust case is fixed, while other build trees such as build/ or dist/ still pay the cost. Fails if: a project keeps its generated output under another name and still pays seconds per rule. Choice 1 (80%): the skip list removes the cost where it occurs, keeps the full walk for source trees, and is a small edit that is easy to undo; the cache is deferred until the walk is shown to stay slow.
## Risks and rollback
A real .pyc under a skipped build directory would not be dropped; build directories hold no source. Rollback: remove the added names.
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py; past FIXes T-6677, T-6698, T-6745, T-6756, T-6768.
## Execution prompt
## Steps
1. [x] Red first: in plugin/tests/test_core.py add a test with a target/ directory holding a .pyc and a count of walked entries; it fails now because target/ is walked.
2. [x] In plugin/lib/sampo/core.py add target/ and the generated build directories to the skip list in _drop_racy_pyc.
3. [x] Run test_core and check the .pyc outside target/ is still dropped.
4. [x] Close with `sampo task finish` and the lens 'edge: a project whose source is under build/ still gets its .pyc dropped'.
## Resume here
## Docs impact
none: an internal sweep, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 231 tests in 252.6s (63 jobs, 14 at a time; slowest: ConfidenceRoutes 7s, LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, PlanAutoFill 5s; cpu 57.4 s; waited 224 s of 253 s wall for a slot (89%), 2329 s summed over jobs; left free slots to others: a priority run 23 s of 253 s wall); 9 more green in the cache / FAILED (1 classes: test_core.RacyPycWalk) [ran] [tree 89649665cebb] [world c30dcdb9a4] (2026-12-02T02:01:41Z)
- (step 3) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 69 tests in 136.7s (31 jobs, 14 at a time; slowest: SampoEnvNames 4s, Migrate 3s, RoundFirst 1s; cpu 44.0 s; waited 105 s of 137 s wall for a slot (77%), 1201 s summed over jobs; left free slots to others: a priority run 3 s of 137 s wall); 171 more green in the cache / OK [ran] [tree 26c8803abaeb] [world c30dcdb9a4] (2026-12-02T02:04:10Z)
- (step 2) `python3 -I ~/.cache/claude-ops/t5751-lens/bench_pyc_sweep.py` → python3 -I ~/.cache/claude-ops/t5751-lens/bench_pyc_sweep.py: 0.086s → 0.099s (5 runs each) · neither side's entry point is in the tree: both may time the same code [ran] [tree 26c8803abaeb] [world c30dcdb9a4] (2026-12-02T02:04:47Z)
- (step 3) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 223 tests in 222.8s (43 jobs, 14 at a time; slowest: ConfidenceRoutes 5s, PlanAutoFill 5s, BriefIndex 4s; cpu 52.6 s; waited 196 s of 223 s wall for a slot (88%), 1951 s summed over jobs; left free slots to others: a priority run 7 s of 223 s wall); 18 more green in the cache / OK [ran] [tree b755103c264e] [world c30dcdb9a4] (2026-12-02T02:11:28Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 3 tests in 3.5s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s) / OK [ran] [tree b755103c264e] [world c30dcdb9a4] (2026-12-02T02:11:39Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 3 tests in 6.5s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.4 s) / OK [ran] [tree b755103c264e] [world c30dcdb9a4] (2026-12-02T02:11:47Z)
- (step 3) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 223 tests in 291.3s (57 jobs, 14 at a time; slowest: SampoEnvNames 5s, PlanAutoFill 5s, Migrate 4s; cpu 58.9 s; waited 259 s of 291 s wall for a slot (89%), 2738 s summed over jobs; left free slots to others: a priority run 7 s of 291 s wall); 18 more green in the cache / OK [ran] [tree 5d75d616a660] [world c30dcdb9a4] (2026-12-02T02:18:36Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s) / OK [ran] [tree 5d75d616a660] [world c30dcdb9a4] (2026-12-02T02:18:41Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s) / OK [ran] [tree 5d75d616a660] [world c30dcdb9a4] (2026-12-02T02:18:45Z)
- (step 3) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 234 tests in 233.6s (68 jobs, 14 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, PlanAutoFill 4s, Migrate 4s; cpu 57.7 s; waited 208 s of 234 s wall for a slot (89%), 2177 s summed over jobs; left free slots to others: a priority run 12 s of 234 s wall) / OK [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:25:16Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s) / OK [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:25:19Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 4 tests in 10.7s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s; waited 9 s of 11 s wall for a slot (83%), 9 s summed over jobs) / OK [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:25:31Z)
- (audit intent) `sampo:fm-reviewer pass on the final diff` → approve: the skip is cargo's target/ only (CACHEDIR.TAG with cargo's signature); untagged target/, build/ and dist/ stay walked, by decision (build/ can hold source); timing 18.4 ms -> 0.3 ms per sweep on a 40k-file target/ [tree 346aea30b837] (2026-12-02T02:25:47Z)
- (audit adversary) `sampo:fm-reviewer pass on the final diff` → a forged CACHEDIR.TAG skipping a package named target/ was found and fixed (signature + no link, with a test); a Python pkg/target/ with a racy pyc is still dropped (test); no other sinks touched [tree 346aea30b837] (2026-12-02T02:25:48Z)
- (audit edge) `scratch check + tests` → verified: a racy .pyc under build/ still dropped (True); target/ without a cargo signature still walked (test); a Rust target/ skipped (test) [tree 346aea30b837] (2026-12-02T02:25:49Z)
- (step 4) `python3 plugin/tests/run.py test_core -k RacyPycWalk` → exit 0 · Ran 4 tests in 5.4s (1 jobs, 14 at a time; slowest: RacyPycWalk 0s; cpu 1.3 s) / OK [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:26:14Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:25:16Z [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:26:38Z)
- (ac 2) `python3 plugin/tests/run.py test_core` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:25:16Z [ran] [tree 346aea30b837] [world c30dcdb9a4] (2026-12-02T02:26:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 09ac1e49f250] (2026-12-02T02:43:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d7cddb7d0c0d] (2026-12-02T02:45:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d7cddb7d0c0d] (2026-12-02T02:45:46Z)
- (audit intent) `fm audit run (findings deferred to T-9862)` → ok [tree d7cddb7d0c0d] (2026-12-02T02:45:47Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 235 tests in 412.7s (67 jobs, 14 at a time; slowest: LockDefaultCase.test_a_raised_default_waits_past_the_old_five_seconds 6s, PlanAutoFill 5s, BriefIndex 4s; cpu 72.2 s; waited 375 s of 413 s wall for a slot (91%), 4588 s summed over jobs; left free slots to others: a priority run 26 s of 413 s wall) / OK [ran] [tree d7cddb7d0c0dbf0b90c2b40b2ecc91ec71c10c30] [world c30dcdb9a4] (2026-12-02T03:08:01Z)
- (ac 2) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 9 tests in 83.0s (9 jobs, 14 at a time; slowest: Migrate 4s, PreToolUse 1s, AffectedHubs 1s; cpu 26.4 s; waited 55 s of 83 s wall for a slot (66%), 208 s summed over jobs); 226 more green in the cache / OK [ran] [tree d7cddb7d0c0dbf0b90c2b40b2ecc91ec71c10c30] [world c30dcdb9a4] (2026-12-02T03:08:01Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree d7cddb7d0c0d] (2026-12-02T03:08:57Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree d7cddb7d0c0d] (2026-12-02T03:08:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b3e06a56e65c] (2026-12-02T03:11:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3e06a56e65c] (2026-12-02T03:11:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b3e06a56e65c] (2026-12-02T03:11:11Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 227 tests in 262.9s (74 jobs, 14 at a time; slowest: BriefIndex 19s, Migrate 6s, SampoEnvNames 5s; cpu 65.2 s; waited 202 s of 263 s wall for a slot (77%), 1992 s summed over jobs; left free slots to others: a priority run 14 s of 263 s wall); 9 more green in the cache / OK [ran] [tree b3e06a56e65c30ce8418910379a662cd048aeb4c] [world c30dcdb9a4] (2026-12-02T03:17:22Z)
- (ac 2) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 9 tests in 125.8s (9 jobs, 14 at a time; slowest: AffectedHubs 7s, PreToolUse 6s, Migrate 5s; cpu 27.7 s; waited 85 s of 126 s wall for a slot (67%), 386 s summed over jobs; left free slots to others: a priority run 6 s of 126 s wall); 227 more green in the cache / OK [ran] [tree b3e06a56e65c30ce8418910379a662cd048aeb4c] [world c30dcdb9a4] (2026-12-02T03:17:22Z)
- (audit intent) `fm audit run (findings deferred to T-9878)` → ok [tree b3e06a56e65c] (2026-12-02T03:20:07Z)
- (audit adversary) `fm audit run (findings deferred to T-9878)` → ok [tree b3e06a56e65c] (2026-12-02T03:20:11Z)
- (audit edge) `fm audit run (findings deferred to T-9878)` → ok [tree b3e06a56e65c] (2026-12-02T03:20:12Z)
- (step 3) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 9 tests in 88.0s (9 jobs, 14 at a time; slowest: Migrate 4s, PreToolUse 2s, AffectedHubs 1s; cpu 26.9 s; waited 59 s of 88 s wall for a slot (68%), 303 s summed over jobs; left free slots to others: a priority run 2 s of 88 s wall); 228 more green in the cache / OK [ran] [tree 17369e7f52d0] [world c30dcdb9a4] (2026-12-02T03:29:05Z)
- (audit adversary) `sampo:fm-reviewer ae02504b076839e6b` → approve with nits, 0 findings [tree 17369e7f52d0] (2026-12-02T03:30:49Z)
- (audit edge) `sampo:fm-reviewer ae02504b076839e6b` → approve with nits, 1 finding [tree 17369e7f52d0] (2026-12-02T03:30:49Z)
- (audit intent) `fm-reviewer pass on the tip; perf measured (27.4 ms -> 0.3 ms median)` → ok: AC met; build/ and dist/ root-only by logged decision; untagged target/ and other build dirs (_build, out, Maven target) stay walked, reported to the user [tree 3db57986db7f] (2026-12-02T03:31:33Z)
- (audit adversary) `fm-reviewer pass on the tip; destructive sinks cleared (kill_group inputs, _cargo_target open flags)` → ok: no new kill or delete; FIFO, link and directory tags refused; a repo-planted tag only affects stale-bytecode sweeping [tree 3db57986db7f] (2026-12-02T03:31:33Z)
- (audit edge) `fm-reviewer pass on the tip; missing, linked, FIFO, directory tag and no O_NOFOLLOW cases read` → ok: all refused tags fall back to walking; known limit: a test-folder sweep root applies the root-only build/ rule (captured T-9883) [tree 3db57986db7f] (2026-12-02T03:31:34Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on b8ad31a940; test_core full run exit 0 (228 tests); RacyPycWalk 7/7; perf measured base 27.4 ms vs 0.3 ms median` → test-folder sweep root applies root-only build/ rule (T-9883) [tree 3db57986db7f] (2026-12-02T03:31:57Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge) on b8ad31a940; test_core full run exit 0 (228 tests); RacyPycWalk 7/7; perf measured base 27.4 ms vs 0.3 ms median` → other build dirs (_build, out, Maven target) still walked by decision [tree 3db57986db7f] (2026-12-02T03:31:57Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fa1897265e04] (2026-12-02T03:36:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fa1897265e04] (2026-12-02T03:36:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fa1897265e04] (2026-12-02T03:36:50Z)
- (ac 1) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 66 tests in 197.1s (30 jobs, 14 at a time; slowest: Migrate 4s, RoundFirst 1s, ConfidenceRoutes.test_research_or_a_closed_spike_clears_it_once_the_cold_reader_agrees 1s; cpu 43.1 s; waited 168 s of 197 s wall for a slot (85%), 1825 s summed over jobs; left free slots to others: a priority run 2 s of 197 s wall); 171 more green in the cache / OK [ran] [tree fa1897265e047101164854b16e48c39729d14954] [world c30dcdb9a4] (2026-12-02T04:07:52Z)
- (ac 2) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 9 tests in 84.9s (9 jobs, 14 at a time; slowest: Migrate 4s, PreToolUse 1s, AffectedHubs 1s; cpu 27.4 s; waited 54 s of 85 s wall for a slot (63%), 304 s summed over jobs; left free slots to others: a priority run 3 s of 85 s wall); 228 more green in the cache / OK [ran] [tree fa1897265e047101164854b16e48c39729d14954] [world c30dcdb9a4] (2026-12-02T04:07:52Z)
## Log
- 2026-11-22T08:14:56Z created
- 2026-12-01T03:51:21Z set scope=['plugin/lib/sampo/core.py', 'plugin/tests/test_core.py']
- 2026-12-01T03:51:36Z planning pass: wrote approach from one model call
- 2026-12-02T01:54:25Z lane: ~/.claude/foreman.lanes/T-5751 on foreman/T-5751
- 2026-12-02T01:54:28Z focused
- 2026-12-02T01:54:28Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-02T02:26:57Z done
- 2026-12-02T02:27:11Z committed d48b5b024b (3 files)
- 2026-12-02T02:59:41Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T03:29:11Z scope: CHANGELOG.md widened: the changelog line names the root build/ and dist/ skip; the original commit already edited it
- 2026-12-02T03:31:12Z measured: base e6dead9ee5 sweep median 27.4 ms (min 15.9), new 0.3 ms (min 0.3) on the 40k-file Rust target/ fixture (time_pyc_sweep.py, 7 runs)
- 2026-12-02T03:31:51Z scope: CHANGELOG.md, after its last edit: the racy-.pyc changelog line names the root build/ and dist/ skip and the measured 27 ms -> 0.3 ms median
- 2026-12-02T03:32:23Z done
- 2026-12-02T03:32:36Z committed b501fc88ca (1 file)
- 2026-12-02T04:03:06Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:08Z merged foreman/T-5751 in merge train
- 2026-12-02T05:05:24Z lane removed: ~/.claude/foreman.lanes/T-5751
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8691 [FIX M, done, 5 steps] FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits… — lesson: A cache rule has to match the names Sam…
- T-8457 [FEATURE M, active, 3 steps] Batch: Flake quarantine: a class red once and …; Lens false-positive ledger: each refute…
- T-5730 [FIX M, blocked, 3 steps] PreToolUse hooks time out and block commands under load: measure the hook's p50/p99 at…
- decision 2026-11-30: [check: python3 plugin/tests/run.py test_guard] A path built at run time is resolved to the files it names (the command's NAME=value assignments, th…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/core.py, plugin/tests/test_core.py; re-ground the plan against them before editing
## Measurements
_drop_racy_pyc sweep on a 40k-file target/: 18.4 ms → 0.3 ms (median of 7 in-process runs, base vs final tree)
## Lessons
- A skip list keyed on a bare directory name also hits a package of that name: gate a tool's build-output skip on the tool's own marker (its signature), not the name or a sibling file
## Plan gaps
- failed first: step 1 Red first: in plugin/tests/test_core.py add a test with a target/ directory holding a .pyc and a co…
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- CHANGELOG.md
