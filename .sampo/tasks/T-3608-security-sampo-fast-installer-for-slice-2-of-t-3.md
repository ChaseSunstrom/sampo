---
id: T-3608
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-07T04:28:03Z
updated: 2026-11-18T08:39:21Z
builder_model: haiku
base: af0a7308d51e0fb59c598e00699c16deef454979
base_tree: b7b87bc9db55e637fcf6022cbd272db45f84c83c
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-16T09:31:20Z
plan0_scope: []
builder_returned: 2026-11-16T20:04:24Z
lane_stop: merged 2026-11-16T20:45:14Z
verified: strong
unproven: [docs, infra]
lane_verified: 3fecc1a558553c7b7f32f9f60db83a0886067b72
---
# SECURITY: sampo-fast installer for slice 2 of T-3571: scrubbed env (no…
## Raw request
> SECURITY: sampo-fast installer for slice 2 of T-3571: scrubbed env (no RUSTC_WRAPPER/RUSTFLAGS/CARGO_* overrides, no .cargo/config above the tree), cargo build --release --locked --offline from the committed plugin/native, verify the built file, install it 0755 owned by the user into plugin/native/sampo-fast and write sampo-fast.sha256 beside it (the sum hooks/fast checks); doctor --repair reruns it after a merge leaves the binary stale
## Interpretation
plugin/hooks/fast is the PreToolUse entry that runs the native binary plugin/native/sampo-fast when it is present and its checksum matches, and falls back to the Python hook (about 32 ms a call, T-4780's measurement) when not. No installer was ever written (this task, captured 2026-11-07), so on this machine the binary is absent and every tool call takes the Python path (T-4791, found 2026-11-16). Reading 1 (taken): add the build-and-install step as a sampo verb path (doctor --repair, and install.sh calling the same code), exactly as the request says: scrubbed environment (no RUSTC_WRAPPER, RUSTFLAGS, CARGO_* overrides; refuse when a .cargo/config(.toml) exists above the tree), cargo build --release --locked --offline from the committed plugin/native, verify the built file (it runs, answers a fixed probe the same as the Python hook), install 0755 owned by the user into plugin/native/sampo-fast with sampo-fast.sha256 beside it (the sum hooks/fast checks), atomically (write beside, fsync, rename); sampo doctor says 'native fast path: missing | stale | ok' and why, and --repair rebuilds when a merge left it stale. Reading 2 (ruled out): commit a prebuilt binary; a binary in the repository cannot be reviewed. This binary answers guard decisions, so the bar is: it is used only when test_fast_equiv's equivalence holds for the built file, and any doubt (no cargo, offline build fails, probe differs, sum mismatch) leaves the Python path in place and says so. Read hooks/fast and the existing tests (test_fast_equiv, test_firewall, test_guard) first to learn what the hook already checks; do not weaken any of it.
## Assumptions (confidence)
## Acceptance criteria
- [x] the build runs with a scrubbed environment and refuses a parent cargo config; a built file that differs from the Python hook on the probe set is not installed; the install is atomic with its sum; doctor names missing, stale and ok, and --repair rebuilds; with no cargo or a failed build the Python path stays and the line says why — verify with `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor`
## Non-goals
No change to what the native binary decides or to the Python guard. No network fetch. No prebuilt binary in the repository. Do not install the binary on this machine from the lane: installing here happens after the merge, by doctor --repair.
## Approach (options → choice → why)
1) A module function build_fast(root) used by doctor --repair and install.sh: scrub env, refuse on a parent cargo config, build into a private target folder under Sampo's cache (the per-lane cargo folder rule, T-4764), probe the built file against the Python hook on a small fixed set of inputs from test_fast_equiv, then install by rename and write the sum; doctor reports missing/stale (stale = sources newer than the recorded source hash, stored beside the sum) and never builds without --repair. likely outcome: about 150 lines plus tests that use a fake cargo (a script on PATH) for the env-scrub, refusal and atomic-install cases and the real cargo for one build test when it is present. fails if: the offline build cannot succeed because vendored crates are not committed (then say so in doctor's line and in the report: do not fetch from the network). 2) Build on every hook start when missing; likely outcome: no installer step. fails if: a hook that compiles for minutes blocks every tool call, and a hook writing its own binary is the swap risk the README names. 3) use what exists: hooks/fast's checksum check, test_fast_equiv's corpus, the cargo env scrub and cache-folder code from T-4764 (cargo.py). likely outcome: the build step is mostly calls into existing code; fails if: cargo.py's scrub keeps a variable this task must drop (then scrub here and say which). 4) do less: only the doctor line saying it is missing; fails if: every call keeps paying the Python path. Choice 1 with 3 (80%).
## Risks and rollback
Risk: a poisoned build environment produces a binary that allows what the guard refuses: scrubbed env, refusal on parent cargo config, --locked --offline, and the equivalence probe before install; a probe mismatch leaves nothing installed. Risk: a half-written binary: write beside and rename. Risk: stale binary after a hook change answers differently from Python: doctor's stale reading and hooks/fast's sum check; verify the stale case falls back to Python in a test. Rollback: remove the binary and its sum; the Python path takes over.
Blast radius (sampo graph blast): co-changes INSTALL.md, plugin/tests/test_rename_scan.py, README.md, plugin/tests/test_doctor.py, plugin/tests/test_docs.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] read hooks/fast and its tests; failing tests with a fake cargo; build_fast and the doctor line; install.sh calls it; one real build test when cargo is present; report build time, binary size and hook time with and without it; map note
## Resume here
<!-- auto -->
- 2026-11-16T18:37:10Z steps 1/1 done
- git: worktree-agent-af17d4a39b5c20f9b; 1 uncommitted: plugin/tests/test_guard.py
- touched since last checkpoint: README.md, install.sh, .fm-scratch/third.py, plugin/lib/fmguard.py, plugin/tests/test_doctor.py, .fm-scratch/dry6.py, plugin/lib/sampo/doctor.py, plugin/tests/test_guard.py
## Docs impact
MASTER.md bullet and docs/map/files-lib-2.md line for fmfastbuild, install.sh step 7 comment
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 207 tests in 50.6s (65 jobs, 8 at a time; slowest: Installer 17s, ViewsRepair 11s, Outward.test_schedulers_and_guarded_tools_defer 6s; cpu 82.4 s; waited 42 s of 51 s wall for a slot (83%), 248 s summed over jobs); 7 more green in the cache / OK [ran] [tree d542ba89f83a] [world c30dcdb9a4] (2026-11-16T09:46:16Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 207 tests in 50.6s (65 jobs, 8 at a time; slowest: Installer 17s, ViewsRepair 11s, Outward.test_schedulers_and_guarded_tools_defer 6s; cpu 82.4 s; waited 42 s of 51 s wall for a slot (83%), 248 s summed over jobs); 7 more green in the cache / OK [ran] [tree d542ba89f83a] [world c30dcdb9a4] (2026-11-16T09:46:16Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 47 tests in 24.2s (30 jobs, 8 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, LockProbe 4s, NightTimers 2s; cpu 23.6 s; waited 10 s of 24 s wall for a slot (43%), 67 s summed over jobs); 168 more green in the cache / OK [ran] [tree d542ba89f83a] [world c30dcdb9a4] (2026-11-16T09:46:42Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 220 tests in 105.6s (95 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 17s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 7s, ViewsRepair 6s; cpu 99.7 s; waited 98 s of 106 s wall for a slot (93%), 652 s summed over jobs); 14 more green in the cache / OK [ran] [tree ae2898119b57] [world c30dcdb9a4] (2026-11-16T10:07:27Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 67 tests in 155.2s (59 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 19s, LockProbe 7s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 7s; cpu 81.1 s; waited 147 s of 155 s wall for a slot (95%), 1019 s summed over jobs); 167 more green in the cache / OK [ran] [tree ae2898119b57] [world c30dcdb9a4] (2026-11-16T10:10:04Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k NativeBuild` → exit 0 · Ran 11 tests in 1.3s (1 jobs, 8 at a time; slowest: NativeBuild 0s; cpu 0.9 s) / OK [ran] [tree 6bbbf4d38f76] [world c30dcdb9a4] (2026-11-16T16:18:15Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 201 tests in 25.4s (89 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 21s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 8s, Outward.test_schedulers_and_guarded_tools_defer 7s; cpu 101.6 s; waited 18 s of 25 s wall for a slot (69%), 35 s summed over jobs); 35 more green in the cache / OK [ran] [tree 6bbbf4d38f76] [world c30dcdb9a4] (2026-11-16T16:30:39Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 162 tests in 92.6s (84 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 25s, Outward.test_schedulers_and_guarded_tools_defer 11s, ViewsRepair 8s; cpu 114.4 s; waited 86 s of 93 s wall for a slot (93%), 504 s summed over jobs); 72 more green in the cache / OK [ran] [tree 160f1035deab] [world c30dcdb9a4] (2026-11-16T16:51:11Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 207 tests in 25.4s (95 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 20s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 8s, Outward 8s; cpu 110.3 s; waited 18 s of 25 s wall for a slot (69%), 35 s summed over jobs); 32 more green in the cache / OK [ran] [tree 5ce933ebcae6] [world c30dcdb9a4] (2026-11-16T17:25:29Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 78 tests in 109.3s (65 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 20s, LockProbe 8s, Installer.test_the_probe_runs_in_a_home_of_its_own 6s; cpu 85.1 s; waited 98 s of 109 s wall for a slot (90%), 565 s summed over jobs); 167 more green in the cache / OK [ran] [tree e811be03bfe6] [world c30dcdb9a4] (2026-11-16T18:02:33Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 93 tests in 37.2s (73 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 23s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 7s, Outward.test_schedulers_and_guarded_tools_defer 6s; cpu 96.3 s; waited 22 s of 37 s wall for a slot (60%), 77 s summed over jobs); 140 more green in the cache / OK [ran] [tree 82a83a03d55e] [world c30dcdb9a4] (2026-11-16T18:25:42Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k installer` → exit 0 · Ran 4 tests in 1.0s (1 jobs, 8 at a time; slowest: NativeBuild 0s; cpu 0.8 s) / OK [ran] [tree 6cd7076c18e7] [world c30dcdb9a4] (2026-11-16T18:47:07Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv test_firewall test_doctor` → exit 0 · Ran 16 tests in 23.0s (13 jobs, 8 at a time; slowest: ViewsRepair 15s, NoClaude 1s, OutlineFirst 1s; cpu 24.7 s; waited 18 s of 23 s wall for a slot (77%), 116 s summed over jobs); 369 more green in the cache / OK [ran] [tree 7ed834f06d92] [world c30dcdb9a4] (2026-11-16T20:46:07Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7ed834f06d92] [world c30dcdb9a4] (2026-11-16T20:46:07Z)
- (audit intent) `self: one reviewer over seven rounds (security lens); rounds 1-6 found the PATH-poisoning route to the build, the installer reachable through interpreters and heredocs, and doctor --full building through install.sh; round 7 approved with LOW nits (captured as T-4827: getattr(os,'system') with quoted words, call-shape for the substring list, the lexical long tail, the refusal sentence, _ASK naming sampo ask); train 1116g's gate passed with it merged` → the native fast hook is built only from the committed source in a scrubbed environment (private CARGO_HOME, root-owned system cc, ~/.cargo/bin last on PATH, RUSTC pinned, the target linker named, a parent cargo config refused before and after the build), and a binary that answers differently from the Python hook on the probe set is never installed [tree 7ed834f06d92] (2026-11-16T20:46:07Z)
- (audit adversary) `self: one reviewer over seven rounds (security lens); rounds 1-6 found the PATH-poisoning route to the build, the installer reachable through interpreters and heredocs, and doctor --full building through install.sh; round 7 approved with LOW nits (captured as T-4827: getattr(os,'system') with quoted words, call-shape for the substring list, the lexical long tail, the refusal sentence, _ASK naming sampo ask); train 1116g's gate passed with it merged` → an agent cannot start the installer to swap the guard: any line that names an installer file and can run code (shell, interpreter -c or heredoc, exec/spawn/subprocess/system/popen words) is refused as core, which only the user grants; piped data reads through python3 -c stay allowed (the installer words have their own list) [tree 7ed834f06d92] (2026-11-16T20:46:07Z)
- (audit edge) `self: one reviewer over seven rounds (security lens); rounds 1-6 found the PATH-poisoning route to the build, the installer reachable through interpreters and heredocs, and doctor --full building through install.sh; round 7 approved with LOW nits (captured as T-4827: getattr(os,'system') with quoted words, call-shape for the substring list, the lexical long tail, the refusal sentence, _ASK naming sampo ask); train 1116g's gate passed with it merged` → sampo doctor --full still builds through install.sh with an allow-listed environment; install.sh --no-native skips the build; on a machine without cargo the Python hook stays in place; a corpus replay of past commands refuses 3 of 436 lines that name an installer, one of them ordinary prose [tree 7ed834f06d92] (2026-11-16T20:46:07Z)
## Log
- 2026-11-07T04:28:03Z created
- 2026-11-16T09:31:04Z planned: it has criteria and steps
- 2026-11-16T09:31:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3608.builder.md
- 2026-11-16T09:31:20Z focused
- 2026-11-16T09:31:20Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-16T09:48:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T09:52:02Z review round 1: changes needed; blockers: the build inherits PATH/HOME/RUSTUP_HOME from the caller (an agent could have any file built and installed), and extracted registry sources are trusted without the lock's checksum; returned with nine items
- 2026-11-16T09:52:05Z focused
- 2026-11-16T10:14:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:32:34Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:55:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T17:26:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:09:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:25:59Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:47:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T19:41:55Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 549 affected test module(s), failing test_suite_hygiene.DeadFunctions; blamed: bisection, 1 probe(s) of only test_suite_hygiene.DeadFunctions
    'sampo/fastbuild.py:644 default_target'
    
    - ['sampo/fastbuild.py:644 default_target']
    + []
    
    ----------------------------------------------------------------------
    Ran 1 test in 2.665s
    
    FAILED (failures=1)
    
      failed class: test_suite_hygiene.DeadFunctions
    
    Ran 11062 tests in 1013.3s (3790 jobs, 8 at a time; slowest: Compare 109s, KeptArmPairs 83s, Rendered 73s; cpu 5126.9 s; waited 994 s of 1013 s wall for a slot (98%), 2357 s summed over jobs; left free slots to others: fair share 64 s of 1013 s wall); 214 more green in the cache
    
    FAILED (1 classes: test_suite_hygiene.DeadFunctions)
- 2026-11-16T20:04:24Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T20:45:14Z merged worktree-agent-af17d4a39b5c20f9b in merge train
- 2026-11-16T20:46:21Z done
- 2026-11-16T21:02:47Z verified: the full suite is green on 8e144151e, which contains 3fecc1a55
- 2026-11-18T08:39:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af17d4a39b5c20f9b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3607 [SECURITY M, done, 3 steps] SECURITY: guard rules for writes into plugin/native by cargo (T-3571 review): treat… — lesson: Judge a path-bearing config by resolvin…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-3571 [FEATURE L, done, 4 steps] PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster… — lesson: A native fast path stays safe only i…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: Sampo can build and install the native sampo-fast guard binary after an offline locked build and a probe against the Python hook, from `sampo doctor --repair` or install.sh, and any doubt leaves the Python hook in charge (T-3608)
TITLE: Install the native sampo-fast binary only after an offline locked build and a probe (T-3608)
LESSON: A probe that compares a fast path with the reference must run in a scratch home of its own, or the real state's markers make both sides behave differently from what is being tested.
NUMBERS: hook time per call: 21.5 ms → 3.3 ms median (40 calls through hooks/fast in a scratch plug); build 4 s warm, binary 607 KiB
DOCS: MASTER.md bullet and docs/map/files-lib-2.md line for fmfastbuild, install.sh step 7 comment
WHY-NOT-CAUGHT: none: new feature, no prior installer existed
## Measurements
hook time per call: 21.5 ms → 3.3 ms median (40 calls through hooks/fast in a scratch plug); build 4 s warm, binary 607 KiB
## Why not caught
none: new feature, no prior installer existed
## Lessons
- A probe that compares a fast path with the reference must run in a scratch home of its own, or the real state's markers make both sides behave differently from what is being tested.
## Files touched
- plugin/lib/sampo/fastbuild.py
- plugin/tests/test_fast_equiv.py
- .fm-scratch/dbg.py
- plugin/lib/sampo/doctor.py
- plugin/tests/test_doctor.py
- install.sh
- plugin/lib/fmfastbuild.py
- .gitignore
- MASTER.md
- docs/map/files-lib-2.md
- .fm-scratch/measure.py
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- .fm-scratch/corpus.py
- .fm-scratch/tok.py
- .fm-scratch/edits1.json
- .fm-scratch/edits2.json
- .fm-scratch/edits3.json
- .fm-scratch/dry.py
- plugin/tests/test_setup.py
- README.md
- INSTALL.md
- .fm-scratch/spy.py
- .fm-scratch/hd.py
- docs/map/ops-1.md
- .fm-scratch/third.py
- .fm-scratch/dry6.py
- .fm-scratch/edits7.json
- .fm-scratch/edits7b.json
