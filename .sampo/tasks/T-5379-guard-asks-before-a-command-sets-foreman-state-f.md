---
id: T-5379
type: SECURITY
tier: M
status: planned
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_option_inventory.py]
depends_on: []
source: user
created: 2026-11-19T16:29:46Z
updated: 2026-12-03T13:44:17Z
builder_model: haiku
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-19T16:31:18Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py]
review_freed: 2026-11-29T02:15:16Z
base: a14ffe48a58d591ec451bda5fe88f47c78b49fd6
base_tree: 8ff492c6ca8dada59e765425d33fba12141cf67c
review_tree: f4a1ce340280
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
verified: strong
pilot_tip: 973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_code: 28620667a58d
pilot_ok: [edge:973ad22dabe9d6259e33eb01f3a59afb79bb1256, operator:973ad22dabe9d6259e33eb01f3a59afb79bb1256, maintainer:973ad22dabe9d6259e33eb01f3a59afb79bb1256]
pilot_reason: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
pilot_started: 1795827307
resolves: [changes_asked@2026-11-28T00:55:09Z, changes_asked@2026-11-28T01:00:12Z]
pilot_for: tip:973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_done_at: 2026-12-03T00:23:26Z
pilot_exc_tip: 973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_exc_tries: 1
resolve_reported: cap
lane_branch: foreman/T-5379
pilot_inputs: fbb8e50e8544cc18339d2e10cddadf897fd1b5bcf7aaa14c2c95c01f39bea018
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T00:23:26Z
parked_tip: e09d0fa366f43b3ec528d01d871690a0f2dafc89
parked_for: T-9481
dead_ask_said: bf34821b949d017825397dcae859c8baa5b066b7
run_kept: ~/.claude/foreman.lanes/T-5379
paused_tree: 851f5c833bc6c32ded98a41eedb82e3c8b85920b
pilot_escalated: after one builder relaunch, still red: intent, adversary (1 fix round): 1 fix round spent
pilot_done_for: tip:973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_done_tip: 973ad22dabe9d6259e33eb01f3a59afb79bb1256
pilot_outcome: exception
---
# Guard asks before a command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (slice B of T-5372)
## Raw request
> Guard asks before a command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (slice B of T-5372)
## Interpretation
Reading 1 (chosen): a guard rule asks when a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME and runs sampo, fm or plugin code. Reading 2 (ruled out): block outright, because legitimate bench and demo setters need an ask not a deny.
## Assumptions (confidence)
## Acceptance criteria
- [x] The guard asks before a Bash command that sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME (inline prefix, export, env, declare) and runs sampo, fm or plugin code; test runner runs unaffected — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fmguard.py already lists SAMPO_HOME as a state mark (fmguard.py:9399) and has sampo command parsing; add an ask rule for inline prefix, export, env, declare forms; likely outcome: agent direct path asks. 2) do less: inline prefix only; fails if export or env is used. 3) deny outright; fails if bench, demo or the test runner break. Choice 1 (85%): cheap second layer beside slice A; the test runner's own runs (plugin/tests/run.py) stay unaffected.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, CHANGELOG.md, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py; past FIXes T-3538, T-6441, T-6668, T-6689, T-6706.
## Execution prompt
## Steps
1. [x] Failing test_guard_sampo cases first
2. [x] Add the guard rule in plugin/lib/fmguard.py
## Resume here
<!-- auto -->
- 2026-12-02T00:51:14Z steps 2/2 done
- git: foreman/T-5379; 3 uncommitted: docs/map/ops-3.md, plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
- ruled out: the own tree (exempt by design).
- failures met: 0. audit missing: adversary (recorded audits predate the last change; re-audit after the …
## Docs impact
docs/map/ops-3.md: _wrapper_dir renamed to _wrapper_dirs (the real function name)
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 676 tests in 124.4s (181 jobs, 8 at a time; slowest: ScriptReadSpeed 26s, Mutation 18s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 14s; cpu 231.9 s; waited 95 s of 124 s wall for a slot (77%), 512 s summed over jobs; left free slots to others: a priority run 3 s of 124 s wall) / OK [ran] [tree 9a18d2917457] [world c30dcdb9a4] [rewound] (2026-11-19T16:36:22Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k StateEnvAsk` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 8 at a time; slowest: StateEnvAsk 1s; cpu 1.3 s) / OK [ran] [tree 9a18d2917457] [world c30dcdb9a4] [rewound] (2026-11-19T16:36:27Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard test_fast_equiv test_hooks` → exit 0 · Ran 1148 tests in 1168.2s (406 jobs, 8 at a time; slowest: Stop 41s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 26s, Reads.test_a_marker_in_a_sampo_named_fallback_defers_too 25s; cpu 567.2 s; waited 1167 s of 1168 s wall for a slot (100%), 8510 s summed over jobs) / OK [ran] [tree cac6ab7a2713] [world c30dcdb9a4] [rewound] (2026-11-19T17:18:02Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_sampo test_guard test_fast_equiv test_hooks` → ✗ exit 124 · not run class: test_scene.Airlock / run.py: stopped at its deadline [ran] [tree ea23c666765b] [world c30dcdb9a4] (2026-11-19T17:54:04Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 22 tests in 32.1s (13 jobs, 4 at a time; slowest: SameAsFm 21s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_the_except_branch_reads_the_words_and_stays_bounded 1s; cpu 25.1 s; waited 23 s of 32 s wall for a slot (71%), 65 s summed over jobs) / OK [ran] [tree ea23c666765b] [world c30dcdb9a4] (2026-11-19T19:14:02Z)
- (audit intent) `fm-reviewer (Sonnet) read merge 5213b1c42's net change on trunk foreman/build on 2026-11-21, five lenses (read-only)` → approve: a command that sets a state variable and runs Sampo gets an ask, or a deny when headless or under full autonomy (hooks.py:4431-4465) [tree 7f18b1f144a7] (2026-11-22T03:51:00Z)
- (audit adversary) `fm-reviewer (Sonnet) read merge 5213b1c42's net change on trunk foreman/build on 2026-11-21, five lenses (read-only)` → approve with nits: LOW the run.py exemption (_plugin_runner, fmguard.py:6702) accepts any worktree of the same git common dir; read, printf -v and computed names are documented gaps [tree 7f18b1f144a7] (2026-11-22T03:51:00Z)
- (audit edge) `fm-reviewer (Sonnet) read merge 5213b1c42's net change on trunk foreman/build on 2026-11-21, five lenses (read-only)` → approve with nits: oversized, nested and unparsable input falls back to a word scan, with tests [tree 7f18b1f144a7] (2026-11-22T03:51:00Z)
- (audit maintainer) `fm-reviewer (Sonnet) read merge 5213b1c42's net change on trunk foreman/build on 2026-11-21, five lenses (read-only)` → approve with nits: LOW a large regex heuristic whose pooled sets/runs semantics are documented only in tests [tree 7f18b1f144a7] (2026-11-22T03:51:01Z)
- (audit operator) `fm-reviewer (Sonnet) read merge 5213b1c42's net change on trunk foreman/build on 2026-11-21, five lenses (read-only)` → → changes needed: MEDIUM false positives become hard denies in unattended sessions (HOME, TMPDIR and similar in the state list; runs-Sampo matches any argv word naming sampo or fm); fix in T-5547 [tree 7f18b1f144a7] (2026-11-22T03:51:01Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 69 tests in 49.0s (22 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, InterpreterWrites 9s, Refused 8s; cpu 85.8 s; waited 15 s of 49 s wall for a slot (30%), 73 s summed over jobs); 613 more green in the cache / OK [ran] [tree ea23c666765b] [world c30dcdb9a4] [rewound] (2026-11-27T06:45:04Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo test_guard 2>&1 | tail -40` → exit 0 · Ran 864 tests in 206.5s (253 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 20s, Oracle 17s; cpu 392.5 s; waited 169 s of 207 s wall for a slot (82%), 2193 s summed over jobs); 3 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] (2026-11-27T23:38:12Z)
- (step 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo test_guard 2>&1 | tail -40` → exit 0 · Ran 864 tests in 206.5s (253 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 20s, Oracle 17s; cpu 392.5 s; waited 169 s of 207 s wall for a slot (82%), 2193 s summed over jobs); 3 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] [rewound] (2026-11-27T23:38:12Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 19 tests in 21.8s (10 jobs, 16 at a time; slowest: Hook 3s, Collect 0s, PreToolUse 0s; cpu 21.3 s); 848 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] (2026-11-27T23:38:52Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 19 tests in 31.1s (10 jobs, 16 at a time; slowest: Hook 3s, Collect 1s, RuleIds 1s; cpu 30.6 s); 848 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] [rewound] (2026-11-27T23:39:27Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 19 tests in 33.8s (10 jobs, 16 at a time; slowest: Hook 3s, RuleIds 1s, Collect 1s; cpu 30.1 s); 848 more green in the cache / OK [ran] [tree cfcc001fd95a] [world c30dcdb9a4] [rewound] (2026-11-27T23:40:03Z)
- (audit self) `read the code against the criterion` → intent: yes, Rule A asks for FOREMAN_STATE/FOREMAN_HOME/SAMPO_HOME assignments and runs Sampo; the runner alone passes. adversary: covered by the fm-reviewer adversary pass. edge: no-TTY and headless paths deny with a way forward (hooks.py _state_env_ask); oversize text fails closed via _state_flat. operator: no install or doc change; the ask fires only on a state-setting command. maintainer: StateEnvAsk tests cover the forms; 19 green at HEAD b451dd862. [tree cfcc001fd95a] (2026-11-27T23:40:32Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo test_guard 2>&1 | tail -30` → exit 0 · Ran 868 tests in 436.3s (257 jobs, 16 at a time; slowest: ScriptReadSpeed 24s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 23s, Oracle.test_the_allow_corpus_agrees 16s; cpu 397.3 s; waited 395 s of 436 s wall for a slot (91%), 5312 s summed over jobs; left free slots to others: a priority run 27 s of 436 s wall) / OK [ran] [tree 9789743d950a] [world c30dcdb9a4] (2026-11-27T23:52:07Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 18 tests in 32.5s (9 jobs, 16 at a time; slowest: Hook 4s, Collect 1s, RuleIds 1s; cpu 30.5 s); 887 more green in the cache / OK [ran] [tree 9789743d950a] [world c30dcdb9a4] (2026-11-27T23:59:29Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 18 tests in 32.6s (9 jobs, 16 at a time; slowest: Hook 3s, Collect 1s, RuleIds 1s; cpu 29.9 s); 887 more green in the cache / OK [ran] [tree 9789743d950a] [world c30dcdb9a4] [rewound] (2026-11-28T00:00:03Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 18 tests in 33.9s (9 jobs, 16 at a time; slowest: Hook 3s, Collect 1s, RuleIds 1s; cpu 30.6 s); 887 more green in the cache / OK [ran] [tree 9789743d950a] [world c30dcdb9a4] [rewound] (2026-11-28T00:00:38Z)
- (audit adversary) `fm-reviewer (haiku) read of the guard code at b451dd862, not executed` → two HIGH bypasses, reproduced as failing cases first (step 1 red) then fixed (step 2): a plugin-shaped folder inside the repo was exempt as the runner (now the runner's plugin/ must sit under a git toplevel with its own .git); SAMPO_STATE and the SAMPO_PILOT_*/SAMPO_DRIVE_TASK twins were not listed (now derived in both spellings, core.mirror_env). Edge lead (an exception after the walk fails open at hooks) not reproduced: no str command raises there; noted, unchanged. [tree 9789743d950a] (2026-11-28T00:00:38Z)
- (audit self) `re-read after the fix` → intent: asks for the state names in both spellings and runs Sampo; the runner passes only at its own repo's toplevel. adversary: covered by the fm-reviewer pass above. edge: the runner check needs a .git beside plugin/, so an unknown tree asks. operator: no install or doc change. maintainer: new cases fail before the fix and pass after; 1095 related tests OK. [tree 9789743d950a] (2026-11-28T00:00:39Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:00:38Z [ran] [tree 9789743d950a] [world c30dcdb9a4] (2026-11-28T00:00:54Z)
- (audit edge) `fm-reviewer (haiku) adversary read; self re-read; 1095 related tests OK, 868 guard tests OK` → exception after the walk fails open at hooks; no str command reproduced it, unchanged [tree 9789743d950a] (2026-11-28T00:00:54Z)
- (audit self) `fm-reviewer (haiku) adversary read; self re-read; 1095 related tests OK, 868 guard tests OK` → no findings [tree 9789743d950a] (2026-11-28T00:00:54Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 19 tests in 36.4s (10 jobs, 16 at a time; slowest: Hook 3s, Collect 1s, RuleIds 1s; cpu 31.2 s; waited 6 s of 36 s wall for a slot (16%), 41 s summed over jobs); 849 more green in the cache / OK [ran] [tree 9789743d950a] [world c30dcdb9a4] [rewound] (2026-11-28T00:04:07Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 19 tests in 94.5s (10 jobs, 16 at a time; slowest: Hook 3s, PreToolUse 1s, Collect 1s; cpu 32.7 s; waited 59 s of 94 s wall for a slot (63%), 291 s summed over jobs; left free slots to others: a priority run 1 s of 94 s wall); 850 more green in the cache / OK [ran] [tree 11b2b5464658] [world c30dcdb9a4] [rewound] (2026-11-28T00:14:04Z)
- (audit self) `self checklist on the diff: fixes for round-1 findings, removeprefix equals old slices, probe tree under gitignored .fm-scratch` → ok [tree 11b2b5464658] (2026-11-28T00:16:57Z)
- (audit intent) `reviewer round 2: SAMPO_ twins match core.mirror_env; criteria met by code and ASKS list` → ok [tree 11b2b5464658] (2026-11-28T00:16:58Z)
- (audit adversary) `reviewer rounds 1-2: round-1 forged .git bypass closed (test red then green); HIGH any-worktree runner trust is pre-existing, pinned by a test, captured as T-7527` → captured: T-7527 [tree 11b2b5464658] (2026-11-28T00:16:58Z)
- (audit edge) `reviewer round 2: lane and repo runner pass by trace; submodule layouts now ask (fail closed); relative gitdir pre-existing, captured in T-7527` → ok: submodule asks, fail closed [tree 11b2b5464658] (2026-11-28T00:16:59Z)
- (audit operator) `reviewer: one extra stat per runner-shaped call; alternation compiled once per process; negligible, not measured` → ok [tree 11b2b5464658] (2026-11-28T00:16:59Z)
- (audit maintainer) `reviewer round 2: removeprefix safe on CI Python 3.12+; probe tree gitignored` → ok [tree 11b2b5464658] (2026-11-28T00:17:00Z)
- `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:14:04Z [ran] [tree 11b2b5464658] [world c30dcdb9a4] (2026-11-28T00:17:23Z)
- (audit self) `self checklist plus reviewer passes rounds 1-2 (adversary, edge, intent, operator, maintainer); round-1 bypass fixed test-first; HIGH worktree trust captured as T-7527; follow-up captured as T-7528` → no findings [tree 11b2b5464658] (2026-11-28T00:17:23Z)
- `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T00:17:23Z [ran] [tree 11b2b5464658] [world c30dcdb9a4] (2026-11-28T00:17:53Z)
- (audit self) `self checklist plus reviewer passes rounds 1-2 (adversary, edge, intent, operator, maintainer); round-1 bypass fixed test-first; HIGH worktree trust captured as T-7527; follow-up captured as T-7528` → no findings [tree 11b2b5464658] (2026-11-28T00:17:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 614b38a68aa0] (2026-11-28T00:24:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 614b38a68aa0] (2026-11-28T00:24:19Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 614b38a68aa0] (2026-11-28T00:24:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 614b38a68aa0] (2026-11-28T00:24:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0c4062998043] (2026-11-28T00:31:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0c4062998043] (2026-11-28T00:31:18Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree accc98176ecd] (2026-11-28T01:56:51Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree accc98176ecd] (2026-11-28T01:56:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree accc98176ecd] (2026-11-28T01:58:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree accc98176ecd] (2026-11-28T01:58:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 83374f14e211] (2026-11-28T02:42:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 83374f14e211] (2026-11-28T02:42:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 83374f14e211] (2026-11-28T02:43:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 83374f14e211] (2026-11-28T02:43:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 83374f14e211] (2026-11-28T02:43:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4fe8e284d806] (2026-11-28T02:56:09Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 87 tests in 76.5s (43 jobs, 16 at a time; slowest: SnapshotForms 4s, Hook 3s, ScriptPipeShell 3s; cpu 60.2 s; waited 43 s of 77 s wall for a slot (56%), 433 s summed over jobs); 791 more green in the cache / OK [ran] [tree 06c8bef43722] [world c30dcdb9a4] [rewound] (2026-11-28T05:25:55Z)
- (audit self) `self re-read of the final runner code and its tests after the last change (a13bf15ae)` → ok: the walk raises on error, links and bytecode refuse the strict tree, PATH and named interpreters ask, the own tree keeps its caches [tree ea1d0a10d2ee] (2026-11-28T05:37:10Z)
- (audit adversary) `/security-review plus sampo:fm-reviewer adversary pass (T-5379-review)` → 2 HIGH/MEDIUM fixed in 0655a1bb7 and a13bf15ae (symlink, PATH, named interpreter, unlistable folder); -X, pycache, PYTHON* settings fixed in 6d3f762b3/97196f109; the one open item is a PATH set by an earlier command in the same input, logged as a follow-up [tree ea1d0a10d2ee] (2026-11-28T05:37:11Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 87 tests in 25.9s (43 jobs, 16 at a time; slowest: SnapshotForms 3s, ScriptPipeShell 3s, Hook 3s; cpu 47.1 s); 792 more green in the cache / OK [ran] [tree ea1d0a10d2ee] [world c30dcdb9a4] [rewound] (2026-11-28T05:37:44Z)
- (audit self) `self re-read and adversary pass (sampo:fm-reviewer, research T-5379-review) recorded after the last change; every finding fixed or logged (T-7587); test_guard_sampo + test_guard green on a13bf15ae` → no findings [tree ea1d0a10d2ee] (2026-11-28T05:38:07Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 879 tests in 73.6s (286 jobs, 16 at a time; slowest: ScriptReadSpeed 28s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 24s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 18s; cpu 350.8 s; waited 67 s of 74 s wall for a slot (91%), 630 s summed over jobs; left free slots to others: a priority run 2 s of 74 s wall) / OK [ran] [tree ea1d0a10d2ee] [world c30dcdb9a4] [rewound] (2026-11-28T05:41:30Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 26 tests in 51.0s (13 jobs, 16 at a time; slowest: Hook 3s, RuleIds 0s, Collect 0s; cpu 37.9 s; waited 18 s of 51 s wall for a slot (35%), 140 s summed over jobs); 853 more green in the cache / OK [ran] [tree ea1d0a10d2ee9505e2a4e1227fac976507e03bc7] [world c30dcdb9a4] (2026-11-28T05:42:53Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo test_guard` → ✗ exit 1 · Ran 211 tests in 77.2s (117 jobs, 16 at a time; slowest: OptionInventory 24s, SameAsFm 14s, Oracle 14s; cpu 199.8 s; waited 36 s of 77 s wall for a slot (46%), 352 s summed over jobs; left free slots to others: a priority run 3 s of 77 s wall); 701 more green in the cache / FAILED (1 classes: test_guard_option_inventory.OptionInventory) [ran] [tree 8ff492c6ca8d] [world c30dcdb9a4] (2026-11-29T02:17:20Z)
- (step 1) `python3 plugin/tests/run.py test_guard_option_inventory > .fm-scratch/inv.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree 8ff492c6ca8d] [world c30dcdb9a4] (2026-11-29T02:19:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/red1.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree 4fc4b61aabc1] [world c30dcdb9a4] (2026-11-29T02:20:48Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/green1.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:21:23Z)
- (step 2) `python3 .fm-scratch/dbg.py > .fm-scratch/dbg.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:21:33Z)
- (step 2) `python3 .fm-scratch/dbg2.py > .fm-scratch/dbg2.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:22:34Z)
- (step 2) `python3 .fm-scratch/dbg3.py > .fm-scratch/dbg3.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:22:45Z)
- (step 2) `python3 .fm-scratch/dbg4.py > .fm-scratch/dbg4.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:22:52Z)
- (step 2) `python3 .fm-scratch/dbg5.py > .fm-scratch/dbg5.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:23:08Z)
- (step 2) `python3 .fm-scratch/dbg6.py > .fm-scratch/dbg6.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:23:21Z)
- (step 2) `python3 .fm-scratch/dbg7.py > .fm-scratch/dbg7.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:23:38Z)
- (step 2) `python3 .fm-scratch/dbg8.py > .fm-scratch/dbg8.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:23:51Z)
- (step 2) `python3 .fm-scratch/dbg9.py > .fm-scratch/dbg9.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:24:02Z)
- (step 2) `python3 .fm-scratch/dbg8.py > .fm-scratch/dbg8.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:24:12Z)
- (step 2) `python3 .fm-scratch/dbg10.py > .fm-scratch/dbg10.out 2>&1` → exit 0 · (no output) [ran] [tree 0b90d71ec893] [world c30dcdb9a4] (2026-11-29T02:24:46Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/green2.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree 9a735e2dd761] [world c30dcdb9a4] (2026-11-29T02:25:02Z)
- (step 2) `python3 .fm-scratch/dbg10.py > .fm-scratch/dbg10b.out 2>&1` → exit 0 · (no output) [ran] [tree 9a735e2dd761] [world c30dcdb9a4] (2026-11-29T02:25:08Z)
- (step 2) `python3 .fm-scratch/dbg4.py > .fm-scratch/dbg4b.out 2>&1` → exit 0 · (no output) [ran] [tree 9a735e2dd761] [world c30dcdb9a4] (2026-11-29T02:25:11Z)
- (step 2) `python3 .fm-scratch/dbg8.py > .fm-scratch/dbg8b.out 2>&1` → exit 0 · (no output) [ran] [tree 9a735e2dd761] [world c30dcdb9a4] (2026-11-29T02:25:21Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/green3.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree bba433d06bcc] [world c30dcdb9a4] (2026-11-29T02:25:39Z)
- (step 2) `python3 .fm-scratch/dbg8.py > .fm-scratch/dbg8c.out 2>&1` → exit 0 · (no output) [ran] [tree bba433d06bcc] [world c30dcdb9a4] (2026-11-29T02:25:47Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/green4.txt 2>&1` → exit 0 · (no output) [ran] [tree 215cdfccb9b8] [world c30dcdb9a4] (2026-11-29T02:27:43Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard > .fm-scratch/criterion1.txt 2>&1` → exit 0 · (no output) [ran] [tree 215cdfccb9b8] [world c30dcdb9a4] (2026-11-29T02:29:59Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo > .fm-scratch/red2.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree dc14542ab413] [world c30dcdb9a4] (2026-11-29T02:37:52Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard > .fm-scratch/criterion3.txt 2>&1` → ✗ exit 1 · (no output) [ran] [tree bd9a6c659acb] [world c30dcdb9a4] (2026-11-29T03:00:42Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo -k huge_word -k deeply_nested > .fm-scratch/timing.txt 2>&1` → exit 0 · (no output) [ran] [tree d03dd17942f4] [world c30dcdb9a4] (2026-11-29T03:01:14Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard > .fm-scratch/criterion4.txt 2>&1` → exit 0 · (no output) [ran] [tree d03dd17942f4] [world c30dcdb9a4] (2026-11-29T03:05:23Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard > .fm-scratch/criterion5.txt 2>&1` → exit 0 · (no output) [ran] [tree 7beaeba86ef8] [world c30dcdb9a4] (2026-11-29T03:11:55Z)
- (audit intent) `self review against the acceptance criterion` → the guard asks before a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME and runs sampo, fm or plugin code; the runner stays unaffected; criterion green (492 tests OK, .fm-scratch/criterion5.txt) [tree 7beaeba86ef8] (2026-11-29T03:12:12Z)
- (audit adversary) `fm-reviewer rounds 1 and 2 (sampo:fm-reviewer, read-only)` → round 1: HIGH python3 - stdin program, MEDIUM same-line write, _same_runner branch gaps; round 2: HIGH glued -c/-m, MEDIUM &>/>& redirects, LOW quadratic scan. All fixed with tests; criterion green. No third round, so changes after round 2 are not re-reviewed [tree 7beaeba86ef8] (2026-11-29T03:12:13Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k test_a_runner_cache > .fm-scratch/red1.txt 2>&1` → exit 0 · (no output) [ran] [tree 7beaeba86ef8] [world c30dcdb9a4] (2026-11-29T03:13:31Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 896 tests in 81.1s (294 jobs, 16 at a time; slowest: ScriptReadSpeed 26s, OptionInventory 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s; cpu 447.3 s; waited 54 s of 81 s wall for a slot (66%), 396 s summed over jobs) / OK [ran] [tree ca4e43ad1db2] [world c30dcdb9a4] (2026-11-29T03:17:58Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 481 tests in 159.0s (190 jobs, 16 at a time; slowest: OptionInventory 26s, ScriptReadSpeed 25s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s; cpu 400.7 s; waited 116 s of 159 s wall for a slot (73%), 1402 s summed over jobs; left free slots to others: a priority run 11 s of 159 s wall); 415 more green in the cache / OK [ran] [tree ae2fa338a369] [world c30dcdb9a4] (2026-11-29T03:25:32Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 896 tests in 215.6s (294 jobs, 16 at a time; slowest: OptionInventory 26s, ScriptReadSpeed 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 17s; cpu 466.6 s; waited 178 s of 216 s wall for a slot (83%), 2059 s summed over jobs; left free slots to others: a priority run 14 s of 216 s wall) / OK [ran] [tree 2a2e04bf877b] [world c30dcdb9a4] (2026-11-29T03:32:40Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 481 tests in 104.4s (191 jobs, 16 at a time; slowest: OptionInventory 26s, ScriptReadSpeed 25s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 17s; cpu 413.9 s; waited 65 s of 104 s wall for a slot (63%), 633 s summed over jobs; left free slots to others: a priority run 2 s of 104 s wall); 415 more green in the cache / OK [ran] [tree 328e2daaa83d] [world c30dcdb9a4] (2026-11-29T03:37:49Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo test_guard` → exit 0 · Ran 481 tests in 95.4s (201 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 26s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 17s; cpu 406.7 s; waited 69 s of 95 s wall for a slot (72%), 653 s summed over jobs; left free slots to others: a priority run 8 s of 95 s wall); 415 more green in the cache / OK [ran] [tree 4b8a2dfedc95] [world c30dcdb9a4] (2026-11-29T03:42:56Z)
- (audit adversary) `sampo:fm-reviewer (final round)` → ok: fixed: fd strip anchored to a word start (fm12>&1 keeps its digits), unresolved abspath inside the tree counts as inside, hard links by st_nlink, -i refused, >&2b. Residual LOW not fixed: a case-insensitive filesystem could match PLUGIN/ past the prefix test; captured [tree 4b8a2dfedc95] (2026-11-29T03:43:10Z)
- (audit intent) `self` → ok: the guard asks before a Bash command sets FOREMAN_STATE, FOREMAN_HOME or SAMPO_HOME and runs sampo, fm or plugin code; one simple runner command stays unaffected; the last rounds changed only write-target parsing and the hard-link check, not the intent [tree 4b8a2dfedc95] (2026-11-29T03:43:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 860a6bc45dd3] (2026-11-29T04:17:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 860a6bc45dd3] (2026-11-29T04:17:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d92eb816b0bb] (2026-11-29T04:29:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d92eb816b0bb] (2026-11-29T04:29:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree abb59b4c33dc] (2026-11-29T05:50:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree abb59b4c33dc] (2026-11-29T05:50:55Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree abb59b4c33dc] (2026-11-29T05:50:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree abb59b4c33dc] (2026-11-29T05:50:55Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree abb59b4c33dc] (2026-11-29T06:39:54Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree abb59b4c33dc] (2026-11-29T06:39:55Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree abb59b4c33dc] (2026-11-29T06:39:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b300042a8b4c] (2026-11-29T08:35:33Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b300042a8b4c] (2026-11-29T08:35:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b300042a8b4c] (2026-11-29T08:43:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b300042a8b4c] (2026-11-29T08:43:36Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 99 tests in 37.7s (90 jobs, 16 at a time; slowest: SameAsFm 16s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 10s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s; cpu 76.7 s; waited 19 s of 38 s wall for a slot (50%), 205 s summed over jobs) / OK [ran] [tree d9c43e2180b7] [world c30dcdb9a4] (2026-11-29T19:52:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-29T21:35:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-29T21:35:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-30T04:28:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-30T04:29:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-30T04:29:01Z)
- (audit intent) `sampo:fm-reviewer a2f925847aa9c3a2e` → approve with nits, 1 finding [tree d1edffbd89d8] (2026-12-01T18:02:23Z)
- (audit maintainer) `sampo:fm-reviewer a2f925847aa9c3a2e` → approve with nits, 0 findings [tree d1edffbd89d8] (2026-12-01T18:02:23Z)
- (audit adversary) `sampo:fm-reviewer a2f925847aa9c3a2e` → approve with nits, 0 findings [tree d1edffbd89d8] (2026-12-01T18:02:23Z)
- (audit intent) `fm-reviewer (haiku) read of the diff vs the AC` → LOW: the ask fires on a state name with no Sampo run (FOREMAN_HOME=/x ls, pinned as fail-closed); kept as a decision: an export or script outlives its command. No other finding. [tree d1edffbd89d8] (2026-12-01T18:09:49Z)
- (audit adversary) `fm-reviewer (haiku) adversary lens on fmguard.py hunks + tests` → no verified findings; destructive test sinks confined to mkdtemp scratch. Lead (pyload walk order across a loop) not reproduced: captured in the lane's next round. [tree d1edffbd89d8] (2026-12-01T18:09:49Z)
- (audit maintainer) `fm-reviewer (haiku) maintainer lens` → LOW confirmed: reason text lists _STATE_UNREAD as a set name in hooks.py; captured T-9610. Dead-code blank lines removed. [tree d1edffbd89d8] (2026-12-01T18:09:50Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 14 at a time; slowest: ; cpu 5.5 s); 103 more green in the cache / OK [ran] [tree d1edffbd89d8] [world c30dcdb9a4] (2026-12-01T18:13:01Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.3s (0 jobs, 14 at a time; slowest: ; cpu 5.4 s); 103 more green in the cache / OK [ran] [tree d1edffbd89d8] [world c30dcdb9a4] (2026-12-01T18:13:17Z)
- (audit intent) `guard test_guard_sampo green on the working tree (evidence on steps 1 and 2); reviewer intent/adversary/maintainer read; fixes: unknown cwd fails closed, /proc and /dev/fd targets, link sources, BASH_CMDS/BASH_ALIASES load names (T-7852 review finding, same lane)` → state name asks with a Sampo run; a bare state name also asks (fail-closed, kept) [tree d1edffbd89d8] (2026-12-01T18:14:03Z)
- (audit adversary) `guard test_guard_sampo green on the working tree (evidence on steps 1 and 2); reviewer intent/adversary/maintainer read; fixes: unknown cwd fails closed, /proc and /dev/fd targets, link sources, BASH_CMDS/BASH_ALIASES load names (T-7852 review finding, same lane)` → no verified findings; loop-order pyload lead filed as a follow-up, not reproduced [tree d1edffbd89d8] (2026-12-01T18:14:03Z)
- (audit maintainer) `guard test_guard_sampo green on the working tree (evidence on steps 1 and 2); reviewer intent/adversary/maintainer read; fixes: unknown cwd fails closed, /proc and /dev/fd targets, link sources, BASH_CMDS/BASH_ALIASES load names (T-7852 review finding, same lane)` → reason text lists _STATE_UNREAD as a set name, filed as T-9610 [tree d1edffbd89d8] (2026-12-01T18:14:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:49:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:49:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T21:58:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T21:58:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T21:58:26Z)
## Log
- 2026-11-19T16:29:46Z created
- 2026-11-19T16:30:00Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_guard_sampo test_guard`
- 2026-11-19T16:30:01Z builds on T-2282 (not yet on trunk); not a depends_on
- 2026-11-19T16:30:12Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_guard.py']
- 2026-11-19T16:30:46Z set priority=urgent
- 2026-11-19T16:30:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5379.builder.md
- 2026-11-19T16:31:18Z focused
- 2026-11-19T16:31:18Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-19T16:44:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T17:18:21Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-21T21:02:57Z merged worktree-agent-a3e553cca52c76d5f in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T03:27:38Z scope: plugin/lib/sampo/hooks.py (39 lines) carries the guard's new ask to the PreToolUse answer; reviewed in merge 5213b1c42's audits
- 2026-11-22T08:04:28Z not reverted: test_guard.KnownVars, test_lane_train.PrivateTerm, test_run.EnvClassified already fail on 5213b1c42's first parent
- 2026-11-27T06:38:54Z focused
- 2026-11-27T06:50:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3e553cca52c76d5f
- 2026-11-27T06:50:11Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T08:40:00Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T23:34:16Z lane: ~/.claude/foreman.lanes/T-5379 on foreman/T-5379
- 2026-11-27T23:34:17Z focused
- 2026-11-27T23:34:25Z rewind: the working files (tree cfcc001fd95a) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-27T23:34:30Z focused
- 2026-11-28T00:01:15Z lane close: the affected gate runs on the main checkout only (fm lane accept refuses in a lane); the close waits for the next full gate on this commit, then sampo task finish
- 2026-11-28T00:17:14Z follow-ups settled: f-c42bc591 captured T-7528
- 2026-11-28T00:18:05Z affected tests waived: sampo run worker: the affected set (173 files, 54%) is covered by the lane's merge gates; the guard suites ran green here on this tree (868 tests, OK)
- 2026-11-28T00:18:13Z done
- 2026-11-28T00:18:26Z committed ba092e57c (3 files)
- 2026-11-28T00:18:45Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T01:29:26Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-28T01:58:27Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T02:51:03Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T02:52:33Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-28T03:02:02Z lane pilot: reviewed at 5fd6966e5e19, changes needed: waiting for the builder's next commit
- 2026-11-28T03:55:30Z lane pilot: reviewed at 5fd6966e5e19, changes needed: waiting for the builder's next commit
- 2026-11-28T04:56:16Z hypothesis: _opt_takes_next has no dash guard (HOME=/tmp/a reads as -a taking a value, so env HOME=… sampo skips sampo), and __pycache__ beside the runner is trusted (a planted .pyc with a matching header runs its code). Fix: dash guard in the reader; strict tree check fails on __pycache__ or bytecode. Ruled out: the own tree (exempt by design).
- 2026-11-28T05:38:03Z scope: CHANGELOG.md is this slice's own record: 9c50d7581 holds the guard entry rewritten to match the code, so the close writes no second line
- 2026-11-28T05:38:37Z done
- 2026-11-28T05:42:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T05:54:28Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at 5fd6966e5e19, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T06:34:00Z merged foreman/T-5379 in merge train
- 2026-11-29T00:15:51Z lane removed: ~/.claude/foreman.lanes/T-5379
- 2026-11-29T02:15:20Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-29T02:15:26Z lane: ~/.claude/foreman.lanes/T-5379 on foreman/T-5379
- 2026-11-29T02:15:27Z focused
- 2026-11-29T02:15:31Z rewind: the working files (tree 8ff492c6ca8d) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T02:15:35Z focused
- 2026-11-29T02:21:21Z scope: plugin/tests/test_guard_option_inventory.py: the trunk red OptionInventory (exam model's profile name reaches cmd_exam) is in the verify's test_guard family; one reviewed NOT_RUN_DEST entry, as bench/code/evolve have
- 2026-11-29T02:27:33Z scope: plugin/tests/run.py — the runner writes no bytecode (dont_write_bytecode + PYTHONDONTWRITEBYTECODE for children): a run's __pycache__ beside the runner made the tree look planted, so the guard blocked the lane's own runs; the guard judges such a tree as no runner (fails closed)
- 2026-11-29T02:30:57Z set tier=M
- 2026-11-29T02:40:16Z adversary round (fm-reviewer): python3 - FILE and any command sharing its line with a list, pipe, input or plugin write no longer get the runner exemption (_plugin_runner, _one_command); tests added (stdin, same-line write, child env, _same_runner link/.so/unlistable); exam comment corrected; whitespace hunk reverted
- 2026-11-29T03:13:02Z scope: plugin/tests/run.py (child_env sets PYTHONDONTWRITEBYTECODE; the runner writes no bytecode beside the plugin) and plugin/tests/test_guard_option_inventory.py (NOT_RUN_DEST exam entry: OptionInventory was red on trunk) are outside the scope globs; both are test-harness changes needed by the guard's runner exemption and the trunk-red fix
- 2026-11-29T03:13:16Z follow-ups settled: f-4224f5b5 captured T-7847
- 2026-11-29T03:14:01Z close: waiting for the merge gate; the affected set (229 of 760 test files, 66% of recorded time) is too large for a close and a worker may not run sampo check. Finish again after the train's full gate: sampo task finish T-5379 --audit ... --docs ... --lesson ... --commit ...
- 2026-11-29T03:16:36Z hypothesis: the pilot's 'changes needed' is the redirect false positive (> file 2>&1 loses the runner exemption, run.py read as code, TMPDIR trips Rule B); fix = writes only disqualify when they target the plugin tree; live hook also denies lane runner until installed copy matches (_same_runner), so gate via sampo evidence
- 2026-11-29T03:36:06Z scope: plugin/tests/test_guard_option_inventory.py 'exam' hunk and plugin/tests/run.py no-bytecode lines are in the lane's uncommitted work from the previous session; the inventory test needs the exam model entry, and the runner's no-bytecode setting keeps a planted cache from making the runner look like one
- 2026-11-29T03:36:06Z decision: the same-line write rule disqualifies only writes into the plugin tree, hard links and unresolvable targets; other output redirects keep the runner exemption (fixes the TMPDIR false positive on '> file 2>&1')
- 2026-11-29T03:43:20Z done
- 2026-11-29T04:10:34Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T07:38:34Z lane pilot: reviewed at 3bfd9378cfff, changes needed: waiting for the builder's next commit
- 2026-11-29T07:38:53Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_guard.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_guard_option_inventory.py']
- 2026-11-29T07:38:53Z scope widened (review round 3): plugin/lib/sampo/hooks.py (T-7852's fail-closed cwd hunk, the state-env hook) and plugin/tests/test_guard_option_inventory.py (the NOT_RUN_DEST exam entry that makes OptionInventory green on trunk) share this lane's branch; both are needed by the guard tests
- 2026-11-29T07:41:53Z lane shared: a fm run for T-7540 (review round fixes in plugin/lib/fmguard.py, CHANGELOG.md) is writing this worktree (pid 19050, started 01:37). T-5379 edits held until it ends; then gate the combined tree, commit once
- 2026-11-29T07:43:41Z hypothesis: _sampo_module's greedy -[A-Za-z]*m(.+) backtracks to the last m, so -msampo reads module po; fixed with a lazy prefix. Rules out: _is_sampo's dispatch and _STATE_INTERP (both match python3).
- 2026-11-29T07:56:23Z paused: focus moved to T-7914
- 2026-11-29T08:43:38Z lane pilot: changes needed: intent, adversary, edge after 3 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T12:13:25Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-29T21:35:24Z lane pilot: changes needed: intent, adversary, maintainer after 3 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T00:14:23Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T01:18:39Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:35Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T04:26:52Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:22Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:33Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:19Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:22Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:09Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:25Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:18Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T16:39:32Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-7540 merge of foreman/build into foreman/T-5379 (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at bf34821b9 (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-30T17:54:47Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T00:05:52Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T01:29:51Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T02:20:48Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T17:56:07Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T17:58:00Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-12-01T17:58:00Z focused
- 2026-12-01T17:59:07Z scope: plugin/lib/sampo/hooks.py passes the hook's payload cwd (not the process cwd) to state_env_run, so a missing cwd fails closed (T-7852 review finding); docs/map/ops-3.md renames _wrapper_dir to _wrapper_dirs (the real name)
- 2026-12-01T17:59:13Z uncommitted lane work from the previous session is T-7852 (review finding on T-5379, same lane): unknown cwd fails closed, /proc and /dev/fd write targets, link sources, BASH_CMDS/BASH_ALIASES load names, cd-moved relative targets; kept, re-verified
- 2026-12-01T18:13:42Z follow-ups settled: f-0c14d22d captured T-9614
- 2026-12-01T18:13:42Z follow-ups settled: f-39ca1fd9 captured T-9615
- 2026-12-01T18:13:42Z follow-ups settled: f-28211a9f captured T-9616
- 2026-12-01T18:13:42Z follow-ups settled: f-b34214dc captured T-9617
- 2026-12-01T18:14:47Z done
- 2026-12-01T18:15:07Z committed cc38472391 (3 files)
- 2026-12-01T18:22:59Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T01:20:19Z blocked: criterion verify red from the trunk, not this slice: python3 plugin/tests/run.py test_guard_sampo test_guard exits 1 with test_guard.PluginChanges.test_plugin_mcp_and_config_changes_need_the_users_yes (fm run --service=$S gives pipe-shell) and test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after (BASH_ENV=...; curl | python3 gives pipe-shell, expected system). Both fail identically at the T-5379 base cc38472391, before the T-7914 change; the same two are blocking T-8155 (blocked since 2026-11-29) and T-7478. test_guard_sampo is green (789 tests ran across both suites; only these two classes failed). Once the trunk guard reds are fixed (T-8155), this closes with evidence
- 2026-12-02T04:37:17Z lane pilot: the self-change gate holds it: guard: (timeout 900 python3 plugin/tests/run.py test_docs test_fast_equiv test_guard > /tmp/t5930-run.txt …: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && (timeout 900 python3 plugin/tests/run.py test_docs t…: base core, branch allow; g
- 2026-12-02T05:51:50Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T06:49:31Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T11:06:44Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T14:00:50Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:10:38Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T19:32:57Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T22:24:17Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:26Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:26Z lane pilot: reviewed at 973ad22dabe9, changes needed: waiting for the builder's next commit
- 2026-12-03T13:40:33Z lane removed: ~/.claude/foreman.lanes/T-5379 (branch foreman/T-5379 kept: not merged)
- 2026-12-03T13:40:35Z unblocked
- 2026-12-03T13:44:17Z night pass: lane registration removed (dir already gone), branch foreman/T-5379 kept; brief refused: merged at cc1b909d43; criterion verify green on trunk (942 tests); close needs intent+adversary lenses, scope note for run.py/test_context_tax.py, and 2 follow-ups settled
## Follow-ups captured
- [captured T-7528] FEATURE: Test isolation: run.py child_env passes FOREMAN_STATE and FOREMAN_HOME to test classes unless they set their own (T-5379 review) (f-c42bc591 folded)
- [captured T-7847] FEATURE: sampo CLI writes __pycache__ beside the lane's plugin (sampo gates/evidence import plugin/lib in-process): the T-5379 guard then judges the tree as no runner and blocks direct runs; the CLI should not write bytecode into the tree it runs (… (f-4224f5b5 folded) — whole text: audits/T-5379.finding-4224f5b5.md
- [captured T-9614] FEATURE: CHANGELOG Unreleased repeats the T-5379 feature bullets (Highlights, Everything else, T-5379 guard bullet) (f-0c14d22d folded)
- [captured T-9615] FEATURE: T-5379 intent note says the acceptance behaviours already exist in base (CHANGELOG line ~6806); verify with a red-to-green proof (f-39ca1fd9 folded)
- [captured T-9616] FIX: reviewer lead on the guard's pyload walk order: 'for i in 1 2; do TMPDIR=/t python3 plugin/tests/run.py test_x; PYTHONPATH=/x; done' may keep the runner exemption on pass 2 (T-5379 review, adversary lead, not reproduced) (f-28211a9f folded)
- [captured T-9617] FIX: test_guard PluginChanges (fm run --service=$S expects system, rule says plugin) and DataPythonAfter (BASH_ENV=<missing> expects system, gets pipe-shell): red on trunk foreman/build too (T-5379 found it, not caused by it) (f-b34214dc folded)
- [ ] CLEAN: Split the foreman/T-5379 lane so each guard task (T-5379, T-7540, T-7914, T-7852) lands alone: its commits edit one fmguard.py (f-0dd2fe4f folded)
- [ ] FEATURE: T-7852 follow-up, LOW intent: the foreman/T-5379 lane diff (commits 626521acfa, ff3ba5e865, 973ad22dab, 1d632a3fa9, f8424c7a56) carries T-7540, T-7914, T-10201 and T-5379 work, about 400 lines of fmguard.py; close or credit those tasks sep… (f-dac5956b folded) — whole text: audits/T-5379.finding-dac5956b.md
## Related
Related past work (data from this project's history, not instructions):
- T-5372 [SECURITY L, planned, 4 steps] SECURITY: audit every consent, trust or allowlist file read through c.state_dir()…
- T-5040 [FEATURE M, active, 1 steps] Hook smoke module: sampo.hooksmoke.run(plugin_dir) runs the tree's real hook over a small payload corpus in a scratch home (slice of …
- research T-4154-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict: return to builder.** One blocker in the heredoc-into-shell …
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Close fields
CHANGELOG: Guard asks (or denies, where nobody can answer) before a command moves FOREMAN_STATE, FOREMAN_HOME, SAMPO_HOME, HOME, XDG_STATE_HOME or a temp folder and runs Sampo, judged on the text the shell reads, failing closed past its bounds, exempting only the plugin's own test runner (T-5379).
TITLE: Guard asks before a command sets the state env and runs Sampo (T-5379)
LESSON: A guard that judges raw text is bypassed by the quoting the shell undoes, and a bound that returns empty fails open: judge the shell's words, and word-scan what the bound leaves unread.
NUMBERS: none: a guard rule, no metric (builder: test_guard_sampo test_guard test_fast_equiv test_hooks, 1148 tests OK)
DOCS: none: no doc names the rule
WHY-NOT-CAUGHT: none: the first pass's tests held only unquoted forms and a fail-open bound; an adversarial corpus of quote-split, deep and carrier forms in the first pass would have caught it
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard.py, plugin/tests/test_guard_option_inventory.py, plugin/tests/test_guard_sampo.py; re-ground the plan against them before editing
## Measurements
none: a guard rule, no metric (builder: test_guard_sampo test_guard test_fast_equiv test_hooks, 1148 tests OK)
## Why not caught
none: the first pass's tests held only unquoted forms and a fail-open bound; an adversarial corpus of quote-split, deep and carrier forms in the first pass would have caught it
## Lessons
- A guard that judges raw text is bypassed by the quoting the shell undoes, and a bound that returns empty fails open: judge the shell's words, and word-scan what the bound leaves unread.
- A guard's runner exemption must judge each write target by where it lands (realpath, abspath, hard-link count), and the redirect parser must anchor fd words to a word start; a parser that cuts a word at a digit reads a different file than bash
- Trunk already red on two test_guard classes (fm run --service=$S, BASH_ENV=<missing>); a lane's own test file can be green while its verify command is red: check the classes' trunk state before blaming the change (filed as T-9613)
## Files touched
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_sampo.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 Failing test_guard_sampo cases first
