---
id: T-5879
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_cargo_lanes.py]
depends_on: []
source: user
created: 2026-11-22T16:08:22Z
updated: 2026-11-29T16:53:19Z
asked: derived
builder_model: haiku
base: 1a281cb199b842b6fae8d52480a5f3647ffb6b71
base_tree: fb23997ea2f720d70e767bd7cc123f01a2a739bb
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:09:00Z
plan0_scope: []
pilot_for: 2026-11-29T16:12:21Z
review_tree: 324178ba63be
reviewed_tip: 46e8f381aa32d4759f47d6ef071d74b7b5b7c295
ptier: risky
ptier_why: sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/lib/fmguard.py, 3 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/protocols.json, plugin/tests/killguard.py, 4 left out
plan_verify: [python3 -m pytest plugin/tests/test_fast_equiv.py -q, python3 -m pytest plugin/tests/test_cargo_lanes.py -q]
verified: strong
builder_returned: 2026-11-29T16:12:21Z
returned_tip: a25f14841099a0d0eb72b298a91a2241ef609413
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8089
deferred_tree: 324178ba63be
accepted_tip: 46e8f381aa32d4759f47d6ef071d74b7b5b7c295
accepted_at: 1795970621.5
pilot_done_for: 2026-11-29T16:12:21Z
pilot_done_tip: a25f14841099a0d0eb72b298a91a2241ef609413
pilot_done_at: 2026-11-29T16:43:42Z
lane_stop: merged 2026-11-29T16:53:06Z
---
# test_fast_equiv.Passthrough flakes when two checkouts run it at once (shared ~/.cache/sampo/cargo-target): the 09:23 train's shape cull blamed all 16 lanes for it and parked them after a 42-min gate
## Raw request
> test_fast_equiv.Passthrough flakes when two checkouts run it at once (shared ~/.cache/sampo/cargo-target): the 09:23 train's shape cull blamed all 16 lanes for it and parked them after a 42-min gate
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] two checkouts with different Python sources running test_fast_equiv.Passthrough at the same time both pass (each tests a binary stamped from its own sources); a test runs two such runs concurrently — verify with `python3 plugin/tests/run.py test_fast_equiv -k Concurrent`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce: run test_fast_equiv.Passthrough in the main checkout and in a worktree whose spawn.py differs, at once, 5 times; record which assert fails (stale-source defer, mirrored constants) and why (read fast_bin: one target dir, flock over build+copy; build.rs stamp inputs and rerun-if-changed)
2. [x] fix the cause: e.g. a target dir per checkout (hash of NATIVE path) or stamp inputs keyed by absolute path, keeping the shared cache's speed where safe
3. [x] evidence: T-5837's builder saw both asserts fail in its shared-target run (ledger tripwire 14:21Z); my run on trunk failed during the cull at 16:06Z and passed alone at 16:10Z
## Resume here
## Docs impact
docs/map/files-1.md (the native build line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → ✗ exit 1 · run.py: no test matches test_fast_equiv with -k Concurrent; did you mean -k test_concurrent_checkouts_each_run_a_binary_of_their_own_sources? [ran] [tree a379f1d87fda] [world c30dcdb9a4] (2026-11-22T16:17:45Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 8.0 s) / OK [ran] [tree 8efc3663e5e4] [world c30dcdb9a4] (2026-11-22T16:18:11Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 8.0 s) / OK [ran] [tree 8efc3663e5e4] [world c30dcdb9a4] [rewound] (2026-11-22T16:18:11Z)
- (ac 1) `env XX=1 python3 plugin/tests/run.py test_fast_equiv -k Concurrent 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 35.1s (1 jobs, 16 at a time; slowest: Concurrent 2s; cpu 5.5 s; waited 29 s of 35 s wall for a slot (83%), 29 s summed over jobs) / FAILED (1 classes: test_fast_equiv.Concurrent) [ran] [tree 557f098bc649] [world c30dcdb9a4] (2026-11-22T16:18:50Z)
- (ac 1) `env XX=1 python3 plugin/tests/run.py test_fast_equiv -k Concurrent 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 16.4s (1 jobs, 16 at a time; slowest: Concurrent 9s; cpu 5.7 s; left free slots to others: a priority run 1 s of 16 s wall) / FAILED (1 classes: test_fast_equiv.Concurrent) [ran] [tree b79a25de2db8] [world c30dcdb9a4] (2026-11-22T16:19:12Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv -k Passthrough` → exit 0 · Ran 7 tests in 13.0s (7 jobs, 16 at a time; slowest: Passthrough.test_watched_covers_every_file_the_hook_loads 10s, Passthrough.test_shim_with_binary_decides_and_a_stale_source_defers 1s, Passthrough.test_mirrored_python_is_unchanged 0s; cpu 12.1 s; waited 11 s of 13 s wall for a slot (86%), 26 s summed over jobs) / OK [ran] [tree a58d3caa389a] [world c30dcdb9a4] [rewound] (2026-11-22T16:20:06Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 8.0 s) / OK [ran] [tree a58d3caa389a] [world c30dcdb9a4] [rewound] (2026-11-22T16:20:13Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent -k Passthrough` → exit 0 · Ran 9 tests in 11.1s (8 jobs, 16 at a time; slowest: Passthrough.test_watched_covers_every_file_the_hook_loads 10s, Concurrent 4s, Passthrough.test_shim_with_binary_decides_and_a_stale_source_defers 1s; cpu 18.8 s; waited 9 s of 11 s wall for a slot (77%), 26 s summed over jobs) / OK [ran] [tree a58d3caa389a] [world c30dcdb9a4] [rewound] (2026-11-22T16:20:27Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 9.8s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 12.0 s) / OK (start tree + this task's tests) [ran] [tree a58d3caa389a] [world c30dcdb9a4] (2026-11-22T16:20:45Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 8.1 s) / OK [ran] [tree a58d3caa389a] [world c30dcdb9a4] (2026-11-22T16:20:45Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 16 at a time; slowest: Concurrent 4s; cpu 7.9 s) / OK [ran] [tree a58d3caa389a] [world c30dcdb9a4] (2026-11-22T16:20:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7e0b1040a176] (2026-11-25T23:46:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7e0b1040a176] (2026-11-25T23:46:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7e0b1040a176] (2026-11-25T23:46:51Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 7.1s (1 jobs, 16 at a time; slowest: Concurrent 2s; cpu 10.5 s) / OK (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:10Z)
- `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 3.3s (1 jobs, 16 at a time; slowest: Concurrent 2s; cpu 6.7 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:10Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 9.2s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 7s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:41:10Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 17.1s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 13s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 9.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:41:29Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 15.2s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 12s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 9.0 s; waited 13 s of 15 s wall for a slot (87%), 13 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:41:49Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 18.8s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 17s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 9.2 s; waited 6 s of 19 s wall for a slot (30%), 6 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:42:12Z)
- (audit self) `Read the merged test_fast_equiv diff (e8ccd4a16c vs its first parent): build_fast gives each native source tree its own cargo target folder under a lock, _seed copies the registry crates, _tidy removes idle folders; fast_bin defers to build_fast; the Concurrent class builds two trees at once and checks each binary decides only for its own files, and test_tidy checks the idle-folder cull keeps the recent and the current folder. Ran Concurrent: 2 tests OK, three times (AC, step 2, step 3).` → pass: no defect; one blank-line style nit in the new class, not a defect [tree 1a93bd215ca8] (2026-11-29T02:42:21Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 11.6s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 5s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 13.7 s) / OK (start tree + this task's tests) [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:06:45Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 7.2s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 6s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.6 s) / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:06:45Z)
- (step 1) `bash .t5879-repro.sh` → exit 0 · run 5: RED (mutant) / red on 3 of 5 runs with the shared slot [ran] [tree ee8cc360d610] [world c30dcdb9a4] (2026-11-29T16:08:37Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · ×5 runs: median 7.391s, spread ±0.652s (9%), min 6.521s, max 8.043s · Ran 2 tests in 7.6s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 6s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.6 s; waited 6 s of 8 s wall for a slot (76%), 6 s summed over jobs) / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:09:17Z)
- (step 2) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · ×5 runs: median 7.296s, spread ±0.289s (4%), min 7.007s, max 14.171s · Ran 2 tests in 6.6s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 5s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.4 s) / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:10:03Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · ×5 runs: median 6.087s, spread ±0.169s (3%), min 5.854s, max 6.696s · Ran 2 tests in 5.4s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 4s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.3 s) / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:10:35Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 5.4s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 4s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.2 s) / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:10:41Z)
- `python3 plugin/tests/run.py test_cargo_lanes` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 38 more green in the cache / OK [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:11:15Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T16:10:41Z [ran] [tree 10585fbf4d37] [world c30dcdb9a4] (2026-11-29T16:11:47Z)
- (audit self) `self: the diff against base is empty (the fix, 09f10a1694, is on trunk and was self-audited 2026-11-29 02:42). Re-read the Concurrent class: build_fast keys one folder per native_key (realpath, file bytes, stamp sizes and mtimes) under one lock; the test runs two checkouts' builds on threads and checks each binary decides only its own tree. Mutant check: with the shared slot put back the test is red on 3 of 5 runs (step 1); with the fix it is green on 5 of 5 (AC 1, steps 2 and 3). test_cargo_lanes: 38 green.` → no findings [tree 10585fbf4d37] (2026-11-29T16:11:47Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Concurrent` → exit 0 · Ran 2 tests in 9.0s (2 jobs, 16 at a time; slowest: Concurrent.test_checkouts_each_run_a_binary_of_their_own_sources 7s, Concurrent.test_tidy_removes_the_idle_build_folders_and_keeps_the_rest 0s; cpu 8.6 s) / OK [ran] [tree 076c5562a3349ad2c2639313d7e2348577d1918f] [world c30dcdb9a4] (2026-11-29T16:12:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 076c5562a334] (2026-11-29T16:24:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 076c5562a334] (2026-11-29T16:24:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 076c5562a334] (2026-11-29T16:24:02Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 076c5562a334] (2026-11-29T16:35:31Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 076c5562a334] (2026-11-29T16:35:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 076c5562a334] (2026-11-29T16:35:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 324178ba63be] (2026-11-29T16:43:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 324178ba63be] (2026-11-29T16:43:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 324178ba63be] (2026-11-29T16:43:35Z)
- (audit intent) `fm audit run (findings deferred to T-8089)` → ok [tree 324178ba63be] (2026-11-29T16:43:35Z)
- (audit operator) `fm audit run (findings deferred to T-8089)` → ok [tree 324178ba63be] (2026-11-29T16:43:36Z)
## Log
- 2026-11-22T16:08:22Z created
- 2026-11-22T16:08:38Z set priority=urgent
- 2026-11-22T16:08:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5879.builder.md
- 2026-11-22T16:09:00Z focused
- 2026-11-22T16:09:00Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:22:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T19:08:27Z merged worktree-agent-aef68415e5dd18b0d in merge train
- 2026-11-26T00:04:14Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 bdf0247cafc6
- 2026-11-26T01:06:35Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 acd0dbcb1f1c
- 2026-11-26T02:56:14Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 6f6c3a71510c
- 2026-11-26T04:08:11Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 067df1da45ef
- 2026-11-26T19:48:56Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 8924ac398def
- 2026-11-26T22:48:06Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 c87ee5187418
- 2026-11-27T04:37:43Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 2a4fe7fa0de1
- 2026-11-27T12:16:01Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 e4ef49da996b
- 2026-11-27T18:17:05Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 0f8355a7f083
- 2026-11-28T01:05:43Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 f9132d9a9ddc
- 2026-11-28T07:12:17Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a169 43f9a261cbc3
- 2026-11-28T13:00:41Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a1694 d47c19a5c16c
- 2026-11-28T14:05:39Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a1694 33d5ad23c5d6
- 2026-11-28T16:36:08Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a1694 f154969c294f
- 2026-11-28T17:44:45Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a1694 3cab5188a4ed
- 2026-11-28T21:52:12Z land: close refused: T-5879 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5879 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5879 --run "<test cmd>", both times), or say why there is none (sampo task set T-5879 --section "Regression test" --text "none: <why>"); its lane … @ 34fb0171e258 09f10a1694 5c08a89e8aef
- 2026-11-29T00:15:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aef68415e5dd18b0d
- 2026-11-29T02:42:22Z scope: the edits are the test harness that builds sampo-fast (test_fast_equiv.py) and its map line; the brief left scope globs empty
- 2026-11-29T10:06:30Z planning pass: scope plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_cargo_lanes.py
- 2026-11-29T16:05:22Z lane: ~/.claude/foreman.lanes/T-5879 on foreman/T-5879
- 2026-11-29T16:05:23Z focused
- 2026-11-29T16:05:32Z rewind: the working files (tree 10585fbf4d37) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-29T16:05:37Z focused
- 2026-11-29T16:11:43Z scope: .t5879-repro.sh was a throwaway reproduction script (step 1 evidence), copied in for --run-file and deleted; nothing committed
- 2026-11-29T16:11:51Z done
- 2026-11-29T16:12:03Z committed a25f148410 (1 file)
- 2026-11-29T16:12:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T16:53:06Z merged foreman/T-5879 in merge train
- 2026-11-29T16:53:19Z lane removed: ~/.claude/foreman.lanes/T-5879
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5880 [FIX S, planned, 3 steps] Shape cull blames every lane for a class that is red in every subset tree: 16 of 16 lanes parked for test_fast_equiv.Passthrough at 10:0…
- T-5853 [PERFORMANCE M, active, 3 steps] Live train's repo-shape cull runs only the red classes on each subset tree, one full run on the kept build
- T-4717 [PERFORMANCE M, done, 1 steps] PERF: a Rust project's builds fill the disk through Sampo: each builder worktree builds… — lesson: An env var the brief asks the bu…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: test_fast_equiv builds sampo-fast into a build folder per source state under the shared cache, so two checkouts running it at once, or a tree whose files are older than the last build, never run each other's binary (T-5879).
TITLE: test_fast_equiv builds into a folder per source state, not one shared target (T-5879)
LESSON: A shared cargo target dir gives two checkouts of one path crate a single fingerprint slot judged by mtime; key the build folder by everything the build reads (paths, bytes, stamps) instead of trusting the lock to serialize it.
NUMBERS: none: a flake fix; the old failure rate was not measured and each build folder is about 20 MB, tidied after 6 h.
DOCS: docs/map/files-1.md (the native build line)
## Regression test
none: the fix is on trunk since 09f10a1694 (2026-11-22), so the start tree already runs it and prove cannot go red there. The red is the shared-slot mutant: step 1 evidence, red on 3 of 5 runs with the slot put back; the fix is green 5 of 5 (step 2, AC 1).
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/fastbuild.py, plugin/tests/test_fast_equiv.py; re-ground the plan against them before editing
## Measurements
none: a flake fix; the old failure rate was not measured and each build folder is about 20 MB, tidied after 6 h.
## Lessons
- A shared cargo target dir gives two checkouts of one path crate a single fingerprint slot judged by mtime; key the build folder by everything the build reads (paths, bytes, stamps) instead of trusting the lock to serialize it.
## Files touched
- .t5879-repro.sh
