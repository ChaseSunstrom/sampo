---
id: T-5107
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/tests/forkcli.py, plugin/tests/test_run_spawns.py]
depends_on: [T-5098]
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-12-01T18:09:48Z
parent: T-4312
big_key: spawns
big_sig: 2cda9c6b
harness_plan: big
batched_in: T-6776
---
# Test runs count the processes they start
## Raw request
> Child spawns of T-4312 (Ten percent CPU at a hundred agents): Test runs count the processes they start
## Interpretation
T-4312's Design, the interfaces this child touches:
- decision: relied on, done: T-3272 plugin/tests/speed_promises.py PROMISES and test_speed_promises.Live, the per-verb CPU ratio gate in the suite the train runs; T-3592 plugin/lib/sampo/cpu.py, sampo cpu and the self-check against the goal; T-3757 run.py's per-class CPU baseline that leaves out a lane raising a class over 2x; T-3572 plugin/tests/forkcli.py, tests' fm and hook calls as forks of one warm server; T-3580 core.GIT_KEPT and watch._git_kept, the kept ref-only git answers fm ui alone uses today
- note: duplicates checked in review: no open task records hook, verb or status line CPU, counts a test run's processes (T-3667 measured them once with a scratch script; plugin/tests/run.py holds no counter), forecasts the share at N agents or lets PostToolUse skip the hook library; T-5028 and T-5030 are this milestone's own slices; T-3590 and T-3257 (captured) ask for a load bench and a hard cap, neither of which this plan builds
- interface: run.py's run record gains cpu_s and spawns {kind: n} (git, python, fm, hook, bwrap, other), counted by an audit hook (subprocess.Popen; os.posix_spawn, os.fork, os.exec and os.system outside a Popen) in each class process and in forkcli's workers; a Popen that spawns through posix_spawn raises both events and counts once; each run appends {t, cpu_s, spawns, classes, kind, verb} to state/costs.jsonl beside its records, kept 14 days
- decision: no two children share a file in one wave: cli.py is verbcpu, then forecastcli, then gitkept; hooks.py is proccpu, then gitkepthooks; run.py is spawns, then fanoutgate
## Assumptions (confidence)
## Acceptance criteria
- [ ] a class that runs three git calls and two fm calls reports spawns with git 3 and fm 2 in its run record and closing line, a Popen that spawns through posix_spawn counts once, git started inside a forked fm call counts to that class, and each run appends one costs.jsonl row with cpu_s, spawns and the SAMPO_VERB_ID it ran under — verify with `python3 plugin/tests/run.py test_run_spawns`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write test_run_spawns, then the audit-hook counter in the class boot and in forkcli workers, summed per class beside its CPU file  <- CURRENT
2. [ ] put cpu_s and spawns in the run record and closing line, and append the costs.jsonl row with its 14-day prune
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-19T06:18:09Z set depends_on=['T-5098']
- 2026-11-23T03:33:58Z follow-ups settled: f-adb0b9cf captured T-6137
- 2026-11-23T03:33:58Z follow-ups settled: f-32135149 captured T-6138
- 2026-11-23T03:33:58Z follow-ups settled: f-4b0b8565 captured T-6139
- 2026-11-23T03:33:58Z follow-ups settled: f-b4226271 captured T-6140
- 2026-11-23T03:33:58Z follow-ups settled: f-07a9fa37 captured T-6141
- 2026-11-23T03:33:58Z follow-ups settled: f-54de5577 captured T-6142
- 2026-11-23T03:33:58Z follow-ups settled: f-73e7f125 captured T-6143
- 2026-11-26T01:51:11Z batched into T-6776
- 2026-11-27T21:52:29Z follow-ups settled: f-2fe72f4a dropped
## Follow-ups captured
- [captured T-6137] PERFORMANCE: The land retries every leftover hand close at each train boundary, and a close whose criterion runs a class that is red on trunk re-runs it each time (about 1 min each, about 10 per boundary on 2026-11-21: test_kalevala_landed, test_panels… (f-adb0b9cf discovered) — whole text: audits/T-5107.finding-adb0b9cf.md
- [captured T-6138] FIX: run.py matches module arguments against test names by substring: test_live test_live_page also runs test_readme_claims.test_live_sources_are_found (T-5549 builder), so criteria pull in unrelated tests; match module names exactly (f-32135149 followup)
- [captured T-6139] CLEAN: T-5586 follow-up: run.py covered docstring names the accepted gap (a .py stat'ed for its size or mtime is not rerun by a body edit; the 1-in-10 resample backstops it), drop 'size' from the comment at run.py:2154, rewrap to 120 columns, and… (f-4b0b8565 followup) — whole text: audits/T-5107.finding-4b0b8565.md
- [captured T-6140] FIX: Guard false positive: the test runner (python3 plugin/tests/run.py …) run with cwd in a lane worktree is refused as 'sets TMPDIR and runs Sampo's code' (state_env_run Rule B reads run.py's own TMPDIR set), even as a bare 'cd LANE && python… (f-b4226271 discovered) — whole text: audits/T-5107.finding-b4226271.md
- [captured T-6141] FEATURE: sampo task prove waits ~8 min on a red run whose old-code tests hang until run.py's deadline (T-5974 Grant/Recover); prove's red run needs a short per-test timeout, a hang counting as red (f-07a9fa37 discovered)
- [captured T-6142] FEATURE: ideas.safe_root honours XDG_CACHE_HOME like board.py:274 and run.py:1237, and test_audit_run patches HOME around its in-process safe_root call so the suite never creates the real cache folder; after T-5706 lands (both edit ideas.py) (T-599… (f-54de5577 discovered) — whole text: audits/T-5107.finding-54de5577.md
- [captured T-6143] FEATURE: test gap in the lane pilot: no test drives a lens the local model settled with a MEDIUM finding through a headless fix round and the accept (local-first reviews plus fix rounds merged together). DONE-WHEN: a stub lane whose local intent le… (f-73e7f125 discovered) — whole text: audits/T-5107.finding-73e7f125.md
- [ ] FEATURE: The linked-test selection names a test base class with no tests of its own (test_ship_waits_for_ship::ShipFixture, since T-6067), so run.py exits 'no test matches' and any close whose linked set includes it is refused (f-5d3433b4 discovered)
- [dropped: filed as its own urgent task T-7493 (same three test_lanes failures, reproduced on trunk 19830a26d)] FIX: test_lanes fails 3 tests on the foreman/T-7047 branch HEAD (505facf21) with no T-7047 change applied: RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone (stop_causes reports T-0001 as no_rep… (f-2fe72f4a discovered) — whole text: audits/T-5107.finding-2fe72f4a.md
- [ ] PERFORMANCE: coredumpctl shows 3,277 python3 SIGABRT terminations in 24 h (2026-11-26), and run.py sends SIGABRT only on a class timeout: find which test classes time out in lane and train runs (run-cache records), how much wall time the deadlines burn… (f-ec42bf7b discovered) — whole text: audits/T-5107.finding-ec42bf7b.md
- [ ] FEATURE: Harden the state-env guard's same-repo runner trust: plugin/lib/fmguard.py _plugin_runner trusts any worktree of the repo's tests/run.py without a byte check; a planted run.py that sets FOREMAN_STATE and calls sampo passes. Find a check th… (f-dbb18b6c discovered) — whole text: audits/T-5107.finding-dbb18b6c.md
- [ ] FEATURE: - _SAMPO_BASE (fmguard.py:8227) lacks FOREMAN_NO_LOCAL_MODELS, which lane run.py:50 sets for child classes; decide whether Rule A should list it (f-533d199e discovered)
- [ ] FEATURE: nice -n N (the separate-value form) no longer counts as a test run: core._wrapper_flag_takes_no_value accepts only nice -10, so nice -n 10 python3 plugin/tests/run.py is read as no test run (fail-closed, found in T-6797's audit) (f-f19cc98f discovered)
- [ ] FEATURE: LOW: the -c/-m/-i short-flag refusals in _plugin_runner also scan run.py's own arguments after the script (intent, fmguard.py ~8809) (f-e1b3015a discovered)
- [ ] FIX: FIX: the kill-site shape test is blind to importlib.import_module('os').kill, __import__('os').kill, sys.modules['os'].kill, a bare kill() after from os import *, and Popen-subclass send_signal; test_killguard.installs_guard exempts a whol… (f-9204fd47 discovered) — whole text: audits/T-5107.finding-9204fd47.md
- [ ] FEATURE: Guard false positive: (cd <a detached worktree under ~/.cache> && python3 plugin/tests/run.py ...) is refused as 'sets TMPDIR' though no TMPDIR is set; checking an old trunk commit's tests outside foreman.lanes is impossible (f-0fe7d7fe discovered)
- [ ] FEATURE: a write into another module the runner imports, through a directory symlink (`ln -s plugin/lib l; echo … > l/sampo/core.py; python3 plugin/tests/run.py`), is outside `_runner_opaque_write`, which onl… (f-1d5d4235 discovered)
