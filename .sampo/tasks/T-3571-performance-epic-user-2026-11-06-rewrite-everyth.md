---
id: T-3571
type: FEATURE
tier: L
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, .gitignore, MASTER.md, docs/map/files-1.md, plugin/hooks/fast, plugin/hooks/hooks.json, plugin/native/Cargo.lock, plugin/native/Cargo.toml, plugin/native/crates/sampo-fast/Cargo.toml, plugin/native/crates/sampo-fast/build.rs, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/run.py, plugin/tests/test_board_posture.py, plugin/tests/test_docs.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_firewall.py, plugin/tests/test_guard.py]
depends_on: []
source: user
created: 2026-11-07T02:24:27Z
updated: 2026-11-19T15:31:35Z
rival_at: 2026-11-07T03:40:37Z
rival_split: true
base: 29c650fc72b0c50125e8f8887ba1975d52f0f26a
base_tree: 25a081cfa434a3ee3d2d0cb5c1a0624a212eecf8
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T03:42:26Z
plan0_scope: []
lane_stop: merged 2026-11-07T10:52:46Z
lane_verified: 05789586736ae7ea22d1724ba53efdec61331fd1
verified: strong
unproven: [docs, infra, meaning]
---
# PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster…
## Raw request
> PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or something, way faster and more efficient'): a native Rust fast path for Sampo's per-call hot paths behind the same black-box tests, Python kept for the long tail (strangler, not big-bang). Measured per call: PreToolUse hook 63 ms CPU, sampo next 275 ms, fm ui --json 575 ms, sampo --version 82 ms (python itself 9 ms). Phases: profile+design (where the ms go; interface; fallback when no binary so nothing breaks; per-platform release builds), state index, hook+guard in Rust with differential tests vs Python on the guard FORMS corpus and recorded hook events, then statusline/ui/next
## Interpretation
Reading 1 (chosen): slice 1 of the epic only: a cargo workspace (native/, crate sampo-fast) whose binary answers the PreToolUse calls it can prove Python allows silently (Read with no credential-like path and no outline due, Agent/Task under the budget pace bar, outward tools on a read action or with no sensitive project) by appending the same hook_ms line (plus fast: true) and exiting 0, and hands every other call to the unchanged hooks/hook with the same argv, env and stdin bytes; hooks.json's PreToolUse entries go through a /bin/sh shim hooks/fast that runs Python alone when plugin/native/sampo-fast isn't there. Reading 2 (ruled out): port the whole hook and guard to Rust now; ruled out because the design measured a naive Rust guard as no faster (regex compile 70-86 ms) and equivalence must be proven slice by slice.
## Assumptions (confidence)
## Acceptance criteria
- [x] Python hooks/hook and sampo-fast give identical exit code, stdout, stderr and state-file effects (events lines minus ts/ms/load/fast) on every payload: guard fixtures, hand-built Read/Agent/Task/outward cases and sampled recorded tool inputs; the native path decides the cases it should — verify with `nice -n 10 python3 plugin/tests/run.py test_fast_equiv`
- [x] hooks/fast runs hooks/hook unchanged with no binary, and a deferred call reaches hooks/hook with identical argv and stdin bytes (small and over 64 KB); plugin/native is protected core — verify with `nice -n 10 python3 plugin/tests/run.py test_fast_equiv test_guard.Core`
- [x] Fallback when no binary so nothing breaks: without plugin/native/sampo-fast (or without cargo) hooks/fast runs hooks/hook with the same argv and stdin and the same result — verify with `nice -n 10 python3 plugin/tests/run.py test_fast_equiv`
## Non-goals
Phases: profile+design (where the ms go; interface) are done: research rust-fast-path-design. Later slices of T-3571: the hot.json index reader (crate index, after T-3573), the Bash fast-allow tokenizer (crate ward-fast), PostToolUse for read-only tools, statusline/ui/next, sampo-fast --decide with hooks.decide_only and the 170k-command corpus diff, per-platform release builds/SHA256SUMS/install.sh/doctor --repair installing the binary, and a rebuild trigger after merges (until then a stale binary defers).
## Approach (options → choice → why)
1) Python hooks/hook execs the binary first; fails if: every call still pays the ~11 ms interpreter start the binary exists to remove. 2) hooks.json -> /bin/sh shim hooks/fast -> sampo-fast, which execs hooks/hook on defer (design section 5); likely outcome: ~1-2 ms per native call, one extra sh start (~1 ms) without a binary; fails if: a deferred call's stdin or argv differs (tested byte for byte). 3) use what exists: the forkcli warm-fork model the tests already use as a resident forkserver; fails if: it must re-exec on every lib edit, runs one per checkout at ~80 MB, and keeps the state reads (design section 3: 37-119 ms). 4) do less: no native code, only the Python fixes T-3577/T-3573; fails if: the ~40 ms interpreter+import floor per hook stays, short of the 100-agent CPU target. Choice 2 (80%): lowest floor, no lifecycle, and a forkserver can still sit behind defer later; equivalence by mirroring only state-free branches and deferring on anything else (env test knobs, stale sources by size+mtime, non-UTF-8, odd JSON shapes, credential paths, outline due, pace near the bar, any sensitive or unreadable project meta).
## Risks and rollback
Fail-open: native allows a call Python would refuse (a credential Read, a paced Agent, an outward call in a sensitive repo) -> it defers on every such branch and the differential test fails on any difference; plugin/native is protected core so no agent can swap the binary. Stale binary after a lib edit -> size+mtime of the mirrored sources embedded at build, any mismatch defers. A panic -> catch_unwind, then defer. Rollback: delete plugin/native/sampo-fast (the shim then runs Python alone), or point hooks.json back at hooks/hook.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/native/sampo-fast, plugin/tests/test_fast_equiv.py.
## Execution prompt
## Steps
1. [x] Failing differential test plugin/tests/test_fast_equiv.py (builds native/ with cargo, skips when cargo is absent)
2. [x] Cargo workspace native/ with crate sampo-fast: Read/Agent/Task/outward native allow, defer by exec otherwise
3. [x] hooks/fast shim, hooks.json PreToolUse wiring, plugin/native as core in the guard, gitignore
4. [x] Numbers: per-call CPU Python vs native for those PreToolUse events, incremental rebuild of a one-file change
## Resume here
## Docs impact
MASTER.md, docs/map/files-1.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv test_guard.Core` → ✗ exit 1 · Ran 22 tests in 32.8s (6 jobs, 16 at a time; slowest: Core 0s, Passthrough 0s, Reads 0s) / FAILED (6 classes: test_guard.Core, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Agent [ran] [tree 7a44faaa4a4b] [world 2f1906870a] (2026-11-07T03:47:43Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 13 tests in 49.3s (8 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 12s, Reads.test_read_cases 3s, Recorded 2s) / OK [ran] [tree e519e8285448] [world 2f1906870a] (2026-11-07T04:06:20Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv.Passthrough test_guard.Core test_board_posture.BoardPostureBench test_doctor -k hook` → ✗ exit 1 · run.py: no test matches test_guard.Core, test_board_posture.BoardPostureBench with -k hook [ran] [tree e519e8285448] [world 2f1906870a] (2026-11-07T04:06:24Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv.Passthrough test_guard.Core test_board_posture.BoardPostureBench` → exit 0 · Ran 18 tests in 47.5s (5 jobs, 16 at a time; slowest: BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 6s, BoardPostureBench.test_duel_vs_none_adds_an_arm_with_no [ran] [tree e519e8285448] [world 2f1906870a] (2026-11-07T04:07:15Z)
- (step 4) `nice -n 10 python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/bench_fast.py 15` → exit 0 · {"case": "SendMessage", "python_ms": 33.97, "fast_ms": 3.87, "rc": [0, 0], "out_same": true} / {"case": "Bash ls (defers)", "python_ms": 67.87, "fast_ms": 66.68, "rc": [0, 0], "out_same": true} [ran] [tree e519e8285448] [world 2f1906870a] (2026-11-07T04:09:46Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_fast_equiv.Passthrough` → ✗ exit 1 · Ran 7 tests in 2.3s (7 jobs, 16 at a time; slowest: Passthrough.test_watched_covers_every_file_the_hook_loads 1s, Passthrough.test_shim_with_binary_decides_and_a_stale_source_defers 1s, Passthrough.te [ran] [tree 524c07ef9a52] [world 2f1906870a] (2026-11-07T08:15:26Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 6.3s (8 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, Reads.test_read_cases 2s, Recorded 2s) / OK [ran] [tree 24ba3063a679] [world 2f1906870a] (2026-11-07T08:17:14Z)
- (step 1) `SAMPO_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 13.8s (14 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 13s, Recorded 6s, Reads.test_read_cases 6s) / OK [ran] [tree 76955044c5d5] [world 2f1906870a] (2026-11-07T09:03:34Z)
- (step 1) `SAMPO_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 696.5s (14 jobs, 16 at a time; slowest: Agents 11s, Outward.test_schedulers_and_guarded_tools_defer 7s, Recorded 4s) / OK [ran] [tree 3580b38d12c9] [world 2f1906870a] (2026-11-07T09:59:09Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_fast_equiv test_run.ChildEnv test_run.EnvClassified` → exit 0 · Ran 17 tests in 34.6s (10 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 10s, Reads.test_state_named_by_env 5s, Reads.test_read_cases 3s) / OK [ran] [tree 07e74c12f736] [world 2f1906870a] (2026-11-07T10:39:58Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree dc5f24235aab] (2026-11-07T12:53:47Z)
- (audit intent) `Read merge 0578958 (16 files) against the three criteria: sampo-fast (main.rs, 544 lines) decides only Read, Agent/Task and outward cases it can prove Python allows and execs hooks/hook otherwise; hooks/fast runs hooks/hook alone with no binary; test_fast_equiv.py (Reads, Agents, Outward, Passthrough, Recorded) compares exit code, stdout, stderr and events lines; the bench in the brief shows 33.97 ms Python vs 3.87 ms native on a SendMessage and 67.87 vs 66.68 on a deferred Bash` → no issues [tree 281b9f00f686] (2026-11-08T04:22:40Z)
- (audit adversary) `Read hooks/fast and main.rs read_ok/outward_ok/fresh: native allows only after cred_like on both the joined and canonical path, rejects NUL and ~ paths, any non-string field, a non-object tool_input and an unreadable state dir (all defer); the binary runs only if it and its .sha256 are the user's own non-link files, not group/other writable, with a matching sum; build.rs embeds size+mtime of the 7 watched Python files so any edit defers; plugin/native is protected core (test_guard.py) and hooks.json sets onFailure block` → no issues [tree 281b9f00f686] (2026-11-08T04:22:40Z)
- (audit edge) `Checked defers on: missing binary or sha file, 126/127 from an unstartable binary (falls to hooks/hook), a panic (catch_unwind then defer, stderr quiet), a Read with offset/limit/pages, a file under or over the outline line threshold (4 bytes per line pre-check, then a 5 MB bounded count), a missing path, a symlink to a credential file, env overrides of HOME/state dirs (state_named_by_env, state_fallback_marker); deferred stdin/argv are byte-identical (test_defer_keeps_argv_env_and_stdin, over 64 KB)` → no issues [tree 281b9f00f686] (2026-11-08T04:22:40Z)
- (audit operator) `Read the shim's comment and docs: MASTER.md and docs/map/files-1.md describe hooks/fast and plugin/native, .gitignore keeps the build output out, with no binary or no cargo the hook runs exactly as before, and test_fast_equiv skips when cargo is absent; a stale binary after a lib edit silently defers rather than failing, with the cost being only the lost speedup` → no issues [tree 281b9f00f686] (2026-11-08T04:22:40Z)
- (audit maintainer) `Read main.rs MIRRORS comments naming each mirrored Python function, with test_mirrored_python_is_unchanged and test_mirrored_constants_match_python failing when one changes, and test_watched_covers_every_file_the_hook_loads checking WATCHED against the hook's module dump; the later slices (index reader, Bash tokenizer, installer T-3608, cargo write guard T-3607) are listed in Non-goals` → no issues [tree 281b9f00f686] (2026-11-08T04:22:40Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 8.0s (6 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, Reads 3s, Passthrough 2s) / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:24:12Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv test_guard.Core` → exit 0 · Ran 5 tests in 6.8s (3 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 5s, Reads 2s, Outward.test_outward_cases 1s); 20 more green in the cache / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:24:12Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 8.0s (6 jobs, 16 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, Reads 3s, Passthrough 2s) / OK [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:24:12Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree a50b804d23b0] [world 3c28630d6b] (2026-11-08T06:24:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3544674ac)` → as recorded before the merge, after lane tip 3544674ac [tree a50b804d23b0] (2026-11-08T06:24:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3544674ac)` → as recorded before the merge, after lane tip 3544674ac [tree a50b804d23b0] (2026-11-08T06:24:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3544674ac)` → as recorded before the merge, after lane tip 3544674ac [tree a50b804d23b0] (2026-11-08T06:24:12Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3544674ac)` → as recorded before the merge, after lane tip 3544674ac [tree a50b804d23b0] (2026-11-08T06:24:12Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3544674ac)` → as recorded before the merge, after lane tip 3544674ac [tree a50b804d23b0] (2026-11-08T06:24:12Z)
## Log
- 2026-11-07T02:24:27Z created
- 2026-11-07T02:46:59Z design and profile: research rust-fast-path-design (Python fixes first: ~1,030 → ~150 CPU-s/h live; first Rust slice after T-3577/T-3573: native entry that hands off when unsure, read-only PreToolUse first, differential tests on 168,945 recorded Bash commands; a naive Rust guard is not faster: regex compile 70-86 ms)
- 2026-11-07T03:39:43Z planned: it has criteria and steps
- 2026-11-07T03:39:48Z lane: ~/.claude/foreman.lanes/T-3571 on foreman/T-3571
- 2026-11-07T03:42:24Z focused
- 2026-11-07T03:42:26Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T03:47:06Z criterion 2 verify: `nice -n 10 python3 plugin/tests/run.py test_fast_equiv test_guard_cases` → `nice -n 10 python3 plugin/tests/run.py test_fast_equiv test_guard.Core`
- 2026-11-07T04:28:08Z steer: security review folded in as b351086c8 (WATCHED from the hook's module dump, verified-binary wrapper, Read onFailure block); follow-ups T-3607 guard rules for cargo writes into plugin/native, T-3608 installer
- 2026-11-07T08:11:55Z focused
- 2026-11-07T10:52:46Z merged foreman/T-3571 in merge train
- 2026-11-07T10:59:53Z verified: the full suite is green on 057895867
- 2026-11-07T12:53:46Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', '.gitignore', 'MASTER.md', 'docs/map/files-1.md', 'plugin/hooks/fast', 'plugin/hooks/hooks.json', 'plugin/native/Cargo.lock', 'plugin/native/Cargo.toml', 'plugin/native/crates/sampo-fast/Cargo.toml', 'plugin/native/crates/sampo-fast/build.rs', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/tests/run.py', 'plugin/tests/test_board_posture.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_firewall.py', 'plugin/tests/test_guard.py']
- 2026-11-07T12:53:46Z scope: widened at merge to the reviewed lane's own diff (057895867), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-08T06:27:36Z done
- 2026-11-08T06:27:39Z committed b07956a31 (1 file)
- 2026-11-19T15:31:35Z lane removed: ~/.claude/foreman.lanes/T-3571
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Strangler fast path (likeliest):** a Rust binary replaces only the hot per-call paths (`plugin/hooks/` PreToolUse, guard in `plugin/lib/fmguard.py`, then `sampo next`, `fm ui --json`, statusline). Python stays for the long tail. The existing black-box gates (`plugin/tests/run.py`, `bench_hooks.py…
- **Cut startup cost first:** most of the gap is Python import and startup, not algorithmic. `sampo --version` takes 82 ms against 9 ms for bare Python, so imports in `plugin/lib/sampo/cli.py` and `fmcore.py` account for about 73 ms. Lazy imports, a persistent daemon, or a precomputed state index cou…
- **Literal full rewrite:** port `fmcli.py`, `fmhooks.py`, `fmcore.py` and the rest to Rust. The epic text rules this out ("strangler, not big-bang"), but the user's original quote can be read this way.
- **Measurement-only epic:** deliver just the profile and design phase and decide on Rust afterwards.
Approaches:
- **Shim in `plugin/bin/fm` and `plugin/bin/sampo`:** the launcher checks for a platform binary and `exec`s it for supported subcommands. If the binary is missing or the subcommand is unsupported, it falls through to Python. Differential tests run both implementations on the same inputs.
- **Hook binary registered directly in hook config:** the PreToolUse entry points at the Rust binary and skips the Python launcher, which saves the most per call. The fallback then has to live in the hook config or a tiny shell wrapper, because there is no Python in front to catch a missing binary.
- **State index as a shared on-disk contract:** Python writes a compact index (JSON or a binary format) of `.sampo/tasks/` (2364 files) and `.sampo/research/` that Rust reads. This avoids reimplementing the parsers in `fmcore.py` and makes `sampo next` and `fm ui --json` cheap. Index invalidation is …
- **Python-first baseline:** profile with `-X importtime` and lazy-load, then rerun `bench_hooks.py --runs 20` to see how much of the 63 ms remains. This sets the bar Rust has to beat and gives the design phase real numbers.
Failure modes:
- **Guard semantic drift:** `fmguard.py` FORMS rules (regex, quoting, path normalization) behave differently under Rust's `regex` crate. There is no lookaround or backreference support, and Unicode and case handling differ. A hook that wrongly allows or blocks is worse than a slow one. The corpus and…
- **Stale or racing index:** the Rust reader trusts an index Python has not rebuilt after a task edit, or reads it mid-write. `sampo next` then returns wrong answers. Writes need to be atomic (rename) and the version must be checked, with fallback to Python on a mismatch.
- **Silent fallback hides regressions:** the shim falls back to Python on any binary error, so the Rust path can be broken or unused while the gates stay green. `bench_hooks.py` then shows no gain. CI needs a mode that forces the binary and fails if it is absent.
- **Platform and release breakage:** a wrong-arch or non-executable binary, a missing musl or macOS build, or a stale binary after the Python logic changes. Each of these gives a wrong answer or a crash on an untested platform, and without a version handshake the binary and the Python code drift apar…
## Dissent
- [x] rival reading: **Strangler fast path (likeliest):** a Rust binary replaces only the hot per-call paths (`plugin/hooks/` PreToolUse, guard in `plugin/lib/fmguard.py`, then `sampo next`, `fm ui --json`, statusline). Python stays for the long tail. The existing black-box gates (`plugin/tests/run.py`, `bench_hooks.py… — answered: adopted: this is the plan's reading; slice 1 is the hook entry, guard and next/ui follow as later slices
- [x] rival reading: **Cut startup cost first:** most of the gap is Python import and startup, not algorithmic. `sampo --version` takes 82 ms against 9 ms for bare Python, so imports in `plugin/lib/sampo/cli.py` and `fmcore.py` account for about 73 ms. Lazy imports, a persistent daemon, or a precomputed state index cou… — answered: adopted as the order: the Python fixes are T-3577/T-3573 (design section 2); this slice removes the interpreter+import floor they can't
- [x] rival reading: **Literal full rewrite:** port `fmcli.py`, `fmhooks.py`, `fmcore.py` and the rest to Rust. The epic text rules this out ("strangler, not big-bang"), but the user's original quote can be read this way. — answered: rejected: the epic says strangler, not big-bang, and the design measured a naive Rust guard as no faster
- [x] rival reading: **Measurement-only epic:** deliver just the profile and design phase and decide on Rust afterwards. — answered: rejected: the profile+design phase is already done (research rust-fast-path-design); this is the first build slice
- [x] rival approach: **Shim in `plugin/bin/fm` and `plugin/bin/sampo`:** the launcher checks for a platform binary and `exec`s it for supported subcommands. If the binary is missing or the subcommand is unsupported, it falls through to Python. Differential tests run both implementations on the same inputs. — answered: rejected for now: hooks are the per-tool-call cost (100 agents); a CLI verb shim is a later slice (next/ui)
- [x] rival approach: **Hook binary registered directly in hook config:** the PreToolUse entry points at the Rust binary and skips the Python launcher, which saves the most per call. The fallback then has to live in the hook config or a tiny shell wrapper, because there is no Python in front to catch a missing binary. — answered: adopted: hooks.json points at a tiny /bin/sh wrapper hooks/fast that execs the binary when present, else hooks/hook
- [x] rival approach: **State index as a shared on-disk contract:** Python writes a compact index (JSON or a binary format) of `.sampo/tasks/` (2364 files) and `.sampo/research/` that Rust reads. This avoids reimplementing the parsers in `fmcore.py` and makes `sampo next` and `fm ui --json` cheap. Index invalidation is … — answered: adopted as a later slice: the hot.json index is T-3573; slice 1 reads no tasks, so it needs no index
- [x] rival approach: **Python-first baseline:** profile with `-X importtime` and lazy-load, then rerun `bench_hooks.py --runs 20` to see how much of the 63 ms remains. This sets the bar Rust has to beat and gives the design phase real numbers. — answered: adopted: the baseline was measured in the design (bench.py, median of 7); this slice reports Python vs native per call the same way
## Related
Related past work (data from this project's history, not instructions):
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3352 [PERFORMANCE S, done, 2 steps] Measure the hook handler: hook_ms events carry the tool name and the guard's own ms, so the PreToolUse handler's 32 → 90 ms p50 ris…
- similar finished tasks took 2–9 steps
## Close fields
CHANGELOG: Sampo has a native fast path for the most common hook calls: a small Rust program answers Read, Agent and outward-tool checks it can prove are allowed (about 4 ms against about 34 ms for a SendMessage call in a first measurement) and hands every other call, byte for byte, to the Python hook, which runs alone when the program is missing. (T-3571)
TITLE: Native Rust fast path for PreToolUse hook calls, Python as fallback (T-3571)
LESSON: A native fast path stays safe only if it defers on every case it cannot prove and a differential test against the Python hook, plus a source-mtime check, fails on any difference.
NUMBERS: none: a feature slice with a first measurement only; the brief's bench (15 runs) shows a SendMessage call at 33.97 ms in Python vs 3.87 ms native, and a deferred Bash call at 67.87 ms vs 66.68 ms (no gain by design)
DOCS: MASTER.md, docs/map/files-1.md
## Measurements
none: a feature slice with a first measurement only; the brief's bench (15 runs) shows a SendMessage call at 33.97 ms in Python vs 3.87 ms native, and a deferred Bash call at 67.87 ms vs 66.68 ms (no gain by design)
## Lessons
- A native fast path stays safe only if it defers on every case it cannot prove and a differential test against the Python hook, plus a source-mtime check, fails on any difference.
## Plan gaps
- failed first: step 1 Failing differential test plugin/tests/test_fast_equiv.py (builds native/ with cargo, skips when ca…
- failed first: step 3 hooks/fast shim, hooks.json PreToolUse wiring, plugin/native as core in the guard, gitignore
## Files touched
- .gitignore
- CHANGELOG.md
- MASTER.md
- docs/map/files-1.md
- plugin/hooks/fast
- plugin/hooks/hooks.json
- plugin/native/Cargo.lock
- plugin/native/Cargo.toml
- plugin/native/crates/sampo-fast/Cargo.toml
- plugin/native/crates/sampo-fast/build.rs
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/run.py
- plugin/tests/test_board_posture.py
- plugin/tests/test_docs.py
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_firewall.py
- plugin/tests/test_guard.py
- scripts/probe-plugin-rename.sh
