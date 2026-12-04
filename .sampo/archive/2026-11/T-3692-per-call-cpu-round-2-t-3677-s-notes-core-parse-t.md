---
id: T-3692
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:45:05Z
updated: 2026-11-08T07:16:44Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: 673f04ab6c3f87a3e243253b800af6cc1f02a9a7
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-07T18:49:02Z
plan0_scope: []
builder_returned: 2026-11-07T19:25:52Z
lane_stop: merged 2026-11-07T23:22:30Z
inferred_deps: [T-3677]
inferred_why: T-3677: named in its request
group: per-call CPU profiling and cuts
lane_verified: 3026907f5e04e727a82ca89ea02edc0ed1fb065d
verified: ok
unproven: [meaning, perf-typed, typed]
---
# Per-call CPU, round 2 (T-3677's notes): core.parse_ts's first strptime costs ~17 ms per…
## Raw request
> Per-call CPU, round 2 (T-3677's notes): core.parse_ts's first strptime costs ~17 ms per focus (fromisoformat avoids it); outcomes.reverts runs 3 git subprocesses on each focus (~23 ms; cache on HEAD); recall re-tokenizes every brief including the archive on each focus (keep tokens beside the briefs, keyed on their stats); fmguard.write_targets' regexes compile cold (~9 ms); bin/sampo can answer --version before importing sampo.cli (25 ms)
## Interpretation
Reading 1 (chosen): cut the five per-call costs T-3677 measured, each where it arises and each answer unchanged: core.parse_ts parses the one form Sampo writes (YYYY-MM-DDTHH:MM:SSZ, ASCII digits) with datetime.fromisoformat and keeps strptime as the fallback for every other string; outcomes.reverts keeps its rows in the state folder keyed on git's ref stamp (watch._git_stamp, T-3580) and n; recall keeps each brief's derived words (title, request and interpretation tokens, lessons and their tokens, steps, files touched, late gaps) in one state file keyed on each brief file's (inode, mtime_ns, size), so only changed briefs are read and tokenized; fmguard's cold cost on write_targets is cut without changing any decision; bin/sampo answers a bare --version before importing sampo.cli. Each measured per call before and after, cold and in the fork server. Reading 2 (ruled out): one general persistent cache for every git call and regex: larger than tier S and not needed for the named costs.
## Assumptions (confidence)
## Acceptance criteria
- [x] core.parse_ts answers as strptime did for every valid, edge and invalid form, the canonical form without strptime — verify with `python3 plugin/tests/run.py -p test_core.py -k parse_ts`
- [x] outcomes.reverts answers from a kept answer while the repo's refs are unchanged, and a new Revert commit shows at once — verify with `python3 plugin/tests/run.py -p test_outcomes.py -k reverts`
- [x] recall reads and tokenizes only the briefs whose file changed; its hits are the same as before, and an edited brief's new words are found — verify with `python3 plugin/tests/run.py -p test_recall.py`
- [x] fmguard write_targets costs less cold with every guard decision unchanged — verify with `python3 plugin/tests/run.py -p test_guard_cpu.py -p test_guard.py`
- [x] bin/sampo answers --version before importing sampo.cli, with the same text — verify with `python3 plugin/tests/run.py -p test_gate_friction.py -k version`
## Non-goals
## Approach (options → choice → why)
1) Per-cost local fixes as in Reading 1. Likely outcome: focus in the fork server drops ~40 ms of its ~43 ms of named costs, --version stops importing cli. Fails if: a cache key misses a change (a revert on another branch tip, a brief edit inside the same mtime tick), so each key is the file stats/ref stamp plus a test that changes the input and sees the answer move. 2) Use what exists: watch._git_stamp for the reverts key (T-3580), recall's _kept/write_atomic pattern for the kept file, the brief index's [inode, mtime_ns, size] key. Likely outcome: no new key scheme. Fails if: _kept's all-or-nothing stamp rebuilds the whole token set at every brief save (each focus saves one): so the briefs' tokens are kept per file in one entry map, the _kept rules (owner, mode, atomic write) reused. 3) Do less: only parse_ts and --version. Likely outcome: ~20 ms. Fails if: focus keeps its git and recall costs. Choice 1 (85%): all five costs named and each is local.
## Risks and rollback
Risk: parse_ts differs on some input: fast path only for the exact 20-char ASCII shape, a test compares old and new over valid, edge (leap day, 23:59:59) and invalid (month 13, day 31 in April, second 60, lowercase t/z, unicode digits, offsets, fractions) forms. Risk: stale reverts: key is HEAD, packed-refs and refs folders' stats; a test adds a Revert commit and sees it. Risk: stale brief tokens: key is the brief file's inode, mtime_ns and size; a file written within 2 s is not kept (as the brief index does); a test edits a brief and sees recall change. Risk: guard decision change: no pattern text changes; the guard suites run. Rollback: revert the commit; kept files are caches, rebuilt or ignored.
## Execution prompt
## Steps
1. [x] Measure the baseline: per-call CPU of --version and focus, forked and fresh, and a cProfile of focus
2. [x] Test first, then parse the canonical timestamp with fromisoformat, strptime as the fallback
3. [x] Test first, then keep the reverts answer keyed on the ref stamp
4. [x] Test first, then keep each brief's recall words keyed on its file's stats
5. [x] Test first, then cut fmguard's cold write_targets cost with decisions unchanged
6. [x] Test first, then answer --version in bin/sampo before importing sampo.cli
7. [x] Measure after: the same calls ABAB, and T-3667's sample if load allows
## Resume here
<!-- auto -->
- 2026-11-07T19:18:40Z step 7/7: Measure after: the same calls ABAB, and T-3667's sample if load allows
- git: worktree-agent-a11338c6d50c05c2f; 11 uncommitted: plugin/bin/sampo, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/recall.py, plugin/lib/sampo/watch.py, plugin/tests/test_core.py, plugin/tests/test_gate_friction.py, plugin/tests/test_guard_cpu.py, plugin/tests/test_outcomes.py
- touched since last checkpoint: .fm-scratch/wt2.py, .fm-scratch/abab.sh, plugin/tests/test_guard_cpu.py, plugin/lib/fmguard.py, .fm-scratch/eqv.py, plugin/tests/test_gate_friction.py, plugin/bin/sampo, .fm-scratch/headtree.py, .fm-scratch/bench.py, .fm-scratch/abab2.sh
## Docs impact
none: the diff touches no README, MASTER.md or docs/ file.
## Verification evidence
- (step 1) `nice python3 .fm-scratch/bench.py 15 / BENCH_BRIEFS=60 … 10 / … 7 fresh (CPU-s user+sys incl. reaped git children, load ~32)` → forked: --version 4 ms, focus 42 ms (2 briefs), 54 ms (62 briefs); fresh: --version 44 ms, focus 119 ms [tree 64dfbeaf7b4c] (2026-11-07T18:52:28Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py -p test_core.py -k parse_ts` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: ParseTs 2s) / OK [ran] [tree ea5001b07c6c] [world 2f1906870a] (2026-11-07T18:54:43Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py -p test_outcomes.py -k reverts` → exit 0 · Ran 3 tests in 1.0s (2 jobs, 16 at a time; slowest: KeptReverts 1s, CalibrationBars 0s) / OK [ran] [tree 83e3c0b12ace] [world 2f1906870a] (2026-11-07T18:56:54Z)
- (step 4) `python3 plugin/tests/run.py -p test_recall.py` → exit 0 · Ran 34 tests in 36.3s (22 jobs, 16 at a time; slowest: Recall.test_an_m_task_records_a_lesson_at_done 11s, Consolidate.test_two_near_identical_lessons_group_and_an_unrelated_one_stays_out 4s, Recall.t [ran] [tree 691e230f9df0] [world 2f1906870a] (2026-11-07T19:07:25Z)
- (step 4) `same.py: HEAD's recall vs the kept-words recall on 40 briefs (10 done with lessons, 5 archived, 2 lessons retired, dropped ones), 62 queries x 2 skips` → cold 124 differ 0, warm 124 differ 0, after an edit 124 differ 0 (labels, order, tiers, extras equal; scores within 1e-4, the age drift) [tree 691e230f9df0] (2026-11-07T19:07:29Z)
- (step 5) `python3 plugin/tests/run.py -p test_guard_cpu.py -p test_guard.py` → exit 0 · Ran 175 tests in 2.8s (53 jobs, 16 at a time; slowest: LaneAutoFocus 3s, TokenFallback 2s, KnownVars 1s) / OK [ran] [tree 4da82e1e68be] [world 2f1906870a] (2026-11-07T19:15:52Z)
- (step 5) `fuzz .fm-scratch/eqv.py: each string test vs the regex it replaced over 287,255 strings (all ≤3 chars of ;&|()<>-+=_. digits letters, newline, Unicode digit, plus 200k random), _decode vs re.sub over 3,257,437 strings incl. its error cases; ABAB .fm-scratch/abab.sh (fresh process, HEAD vs tree, 6 rounds)` → differ 0 and differ 0; write_targets' first calls 0.55-0.76 ms with 7 regex compiles (0.24-0.31 ms) → 0.21-0.23 ms with 0 compiles; ColdWriteTargets green with 11 commands' targets unchanged; 398 guard-family tests OK [tree 4da82e1e68be] (2026-11-07T19:16:04Z)
- (step 6) `python3 plugin/tests/run.py -p test_gate_friction.py -k version` → exit 0 · Ran 3 tests in 0.5s (1 jobs, 16 at a time; slowest: Typos 0s) / OK [ran] [tree 47b1546158b1] [world 2f1906870a] (2026-11-07T19:17:37Z)
- (step 7) `ABAB, .fm-scratch/abab2.sh: 2 rounds x (fresh, fork) x (A=HEAD's plugin via git archive, B=this tree), 62 briefs, n=15 each, median CPU; load 30-68 on 16 cores. T-3667's whole-suite sample skipped: load ~50 would swamp a 430 CPU-s sample.` → fresh --version 39/38 ms -> 21/14 ms; fresh focus 126/107 -> 110/74 ms; forked focus 60/36 -> 41/27 ms (-25 to -32%); forked --version 4/2 -> 4/2 ms (cli already preloaded there). fmguard first write_targets 0.55-0.76 -> 0.21-0.23 ms, 7 -> 0 regex compiles. [tree 47b1546158b1] (2026-11-07T19:19:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit_run test_bench test_bench_family test_board_verbs test_budget test_bus test_check_paths test_ci_watch test_claude test_clean_helpers test_code test_code_bench test_code_envelope test_code_fakes test_code_hardening test_code_worker test_core test_cpu test_crash_hygiene test_ctx_variant test_deliberation test_design_tokens test_docs test_docsdrift test_doctor test_doctrace test_draft test_ecosystem test_evidence_quality test_evolve test_exam test_find test_fmpy test_gate_friction test_genesis test_goal test_guard test_guard_cpu test_guard_diff test_guard_exec_vectors test_hooks test_ideas test_ideation test_intent test_judge_home test_judgment test_knowledge test_lanes test_left_out test_long test_mint test_model_probe test_models test_motion_verify test_night test_oracle test_outcomes test_outside test_parallel test_pass4 test_perf_cost test_plugin_parity test_plugins test_pr_train test_prove test_readme_figures test_reaper test_recall test_redefinitions test_relate test_rename_aliases test_rename_scan test_replan test_request test_research test_research_rigor test_retired_models test_run test_run_cache test_runner_lint test_runtime test_scaffold test_second test_serve test_session test_session_care test_session_fixes test_settings_extras test_setup test_ship test_smoke test_smoke_profiles test_steer test_suite_hygiene test_supply_delta test_until_conditions test_verify_alias test_verify_unittest_form test_which && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [30.68s] [ran] [tree 47b1546158b1] [world 2f1906870a] (2026-11-07T19:24:52Z)
- (step 7) `Scale A/B, .fm-scratch/bench.py forked, 402 briefs, n=7, HEAD's plugin then this tree; plus a cProfile of one forked focus (no _strptime, no outcomes.reverts git run in the top 60).` → forked focus 112/96 ms -> 50/48 ms median/min (-55%); --version 3/2 -> 2/2 ms. [tree 47b1546158b1] (2026-11-07T19:25:32Z)
- (audit intent) `Matched the merged diff (3026907f5^1..3026907f5, 11 files) to the five criteria: core parse_ts fast path plus strptime fallback with test_core ParseTs; outcomes.reverts kept in cache/reverts.json keyed on core.git_stamp (HEAD, packed-refs, refs folders, worktree HEADs) and n; recall keeps per-brief entries keyed on inode, mtime_ns and size with the recall.py/core.py stat as source key; fmguard write_targets/_split/_decode/_strip_wrappers swap their regexes for string tests; bin/sampo answers a bare --version from plugin.json before importing cli. Each has a test and green evidence (parse_ts, reverts, test_recall 34 tests, test_guard_cpu+test_guard 175, version 3 tests), and the measurements below are the brief's own ABAB runs.` → no issues [tree 281b9f00f686] (2026-11-08T04:24:24Z)
- (audit edge) `Checked the cache-staleness and equivalence edges in the diff: reverts returns [] on git failure and only stores when returncode is 0 and the stamp was taken before the log; recall treats a brief rewritten within 2 s as not yet safe to keep (old flag) and re-reads an unreadable kept entry; the --version fast path is used only for exactly ['--version'] under the name sampo and falls back to cli on a missing or bad plugin.json; _decode keeps a trailing lone escape character as before; the digit-run redirect scan and _strip_wrappers' NAME= test keep the regex's edges (empty name, +=, non-ASCII). The brief's fuzz compared the new string tests with the old regexes over 287,255 strings and _decode over 3,257,437 with zero differences.` → no issues [tree 281b9f00f686] (2026-11-08T04:24:24Z)
- (audit adversary) `The change touches the guard (plugin/lib/fmguard.py) only by replacing regex matches with equivalent string tests in _split, _hide_quoted_ops, _decode, _strip_wrappers and _write_targets. Looked for a decision change an attacker could use: operator-run test _op_word is not strip(_OPS) so a mixed run like '|x' is still a word; the '&>' case is still excluded because a '>' leaves a remainder; fd redirects like 2>f keep the leading space replacement; isdecimal keeps Unicode digits as \d did; perl/ruby names still need the digits-and-dots suffix. The fuzz differ 0 result and the unchanged test_guard (175 tests) back this. The cache files hold only revert subjects and brief words in the project's own state folder.` → no issues [tree 281b9f00f686] (2026-11-08T04:24:24Z)
- (ac 1) `python3 plugin/tests/run.py -p test_core.py -k parse_ts` → exit 0 · Ran 2 tests in 0.2s (1 jobs, 16 at a time; slowest: ParseTs 0s) / OK [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- (ac 2) `python3 plugin/tests/run.py -p test_outcomes.py -k reverts` → exit 0 · Ran 3 tests in 0.2s (2 jobs, 16 at a time; slowest: KeptReverts 0s, CalibrationBars 0s) / OK [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- (ac 3) `python3 plugin/tests/run.py -p test_recall.py` → exit 0 · Ran 34 tests in 5.1s (19 jobs, 16 at a time; slowest: OtherProjects 3s, Recall.test_an_m_task_records_a_lesson_at_done 2s, FailureMemory 2s) / OK [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- (ac 4) `python3 plugin/tests/run.py -p test_guard_cpu.py -p test_guard.py` → exit 0 · Ran 182 tests in 5.2s (53 jobs, 16 at a time; slowest: LaneAutoFocus 3s, TokenFallback 3s, KnownVars 1s) / OK [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- (ac 5) `python3 plugin/tests/run.py -p test_gate_friction.py -k version` → exit 0 · Ran 3 tests in 0.2s (1 jobs, 16 at a time; slowest: Typos 0s) / OK [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 410fd4f69f5a] [world 3c28630d6b] (2026-11-08T07:13:41Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff89cebc6)` → as recorded before the merge, after lane tip ff89cebc6 [tree 410fd4f69f5a] (2026-11-08T07:13:41Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff89cebc6)` → as recorded before the merge, after lane tip ff89cebc6 [tree 410fd4f69f5a] (2026-11-08T07:13:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff89cebc6)` → as recorded before the merge, after lane tip ff89cebc6 [tree 410fd4f69f5a] (2026-11-08T07:13:41Z)
## Log
- 2026-11-07T18:45:05Z created
- 2026-11-07T18:48:58Z planned: it has criteria and steps
- 2026-11-07T18:49:01Z set approved=True
- 2026-11-07T18:49:02Z focused
- 2026-11-07T18:49:02Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-07T19:26:02Z set tier=M
- 2026-11-07T23:22:30Z merged worktree-agent-a11338c6d50c05c2f in merge train
- 2026-11-08T00:57:32Z verified: the full suite is green on 4d3cb0cb2, which contains 3026907f5
- 2026-11-08T07:16:35Z done
- 2026-11-08T07:16:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a11338c6d50c05c2f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Close fields
CHANGELOG: Every Sampo call now spends less CPU: timestamp parsing, revert history, brief search words, the guard's pattern setup and `sampo --version` no longer redo work that has not changed, which cuts a forked focus from about 112 ms to 50 ms on a 402-brief project. (T-3692)
TITLE: Cut per-call CPU: kept reverts and recall words, no strptime, lighter --version (T-3692)
LESSON: Measure each per-call cost on the real call (cProfile of one focus) and key every kept answer on file stats or the git ref stamp, with a test that changes the input and sees the answer move.
NUMBERS: forked focus CPU (402 briefs): 112 → 50 ms median, 96 → 48 ms min (A/B bench.py, HEAD's plugin vs this tree, n=7); fresh --version: 39 → 21 ms (second round 38 → 14 ms); fresh focus (62 briefs): 126 → 110 ms (107 → 74 ms second round); forked focus (62 briefs): 60 → 41 ms (36 → 27 ms second round); fmguard first write_targets: 0.55-0.76 → 0.21-0.23 ms, 7 → 0 regex compiles (ABAB abab2.sh, 2 rounds, n=15, median CPU, load 30-68 on 16 cores)
DOCS: none: the diff touches no README, MASTER.md or docs/ file.
## Measurements
forked focus CPU (402 briefs): 112 → 50 ms median, 96 → 48 ms min (A/B bench.py, HEAD's plugin vs this tree, n=7); fresh --version: 39 → 21 ms (second round 38 → 14 ms); fresh focus (62 briefs): 126 → 110 ms (107 → 74 ms second round); forked focus (62 briefs): 60 → 41 ms (36 → 27 ms second round); fmguard first write_targets: 0.55-0.76 → 0.21-0.23 ms, 7 → 0 regex compiles (ABAB abab2.sh, 2 rounds, n=15, median CPU, load 30-68 on 16 cores)
## Lessons
- Measure each per-call cost on the real call (cProfile of one focus) and key every kept answer on file stats or the git ref stamp, with a test that changes the input and sees the answer move.
## Files touched
- .fm-scratch/bench.py
- .fm-scratch/wt.py
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- plugin/tests/test_outcomes.py
- plugin/lib/sampo/watch.py
- plugin/lib/sampo/outcomes.py
- plugin/tests/test_recall.py
- plugin/lib/sampo/recall.py
- .fm-scratch/same.py
- .fm-scratch/wt2.py
- .fm-scratch/wt3.py
- plugin/tests/test_guard_cpu.py
- plugin/lib/fmguard.py
- .fm-scratch/eqv.py
- .fm-scratch/abab.sh
- plugin/tests/test_gate_friction.py
- plugin/bin/sampo
- .fm-scratch/headtree.py
- .fm-scratch/abab2.sh
- .fm-scratch/commit-msg.txt
