---
id: T-3677
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T17:32:52Z
updated: 2026-11-08T06:45:08Z
rival_at: 2026-11-07T17:38:05Z
rival_split: true
base: 1d69bffb5fdb740cd15adbf7dc8f1efc0840d400
base_tree: 41e38abc7b6d9aadb5bf73057640c77ff82e81db
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-07T17:38:27Z
plan0_scope: []
builder_returned: 2026-11-07T18:44:51Z
lane_stop: merged 2026-11-07T20:46:52Z
inferred_deps: [T-3667]
inferred_why: T-3667: named in its request
group: per-call CPU profiling and cuts
lane_verified: b635e1cba7a31f40bdb02acc86db2abda38f3f56
verified: ok
unproven: [meaning, perf-typed, typed]
---
# fm per-call overhead (forked fm calls are 48% of the test suite's CPU, T-3667, and every…
## Raw request
> fm per-call overhead (forked fm calls are 48% of the test suite's CPU, T-3667, and every hook and agent pays it too): Python 3.14 argparse looks up a gettext translation per message (~17 ms per full parser build), sampo --version builds the full parser (~34 ms), every focus re-reads and re-stems 113 playbooks (~24 ms), runs the bash-command guard check (~131 ms) and regenerates views (~80 ms); cut each, measured per call and on the T-3667 sample
## Interpretation
Reading 1 (chosen): cut the five per-call costs T-3667 measured in a forked sampo call (argparse's gettext lookups during a parser build, --version's full parser build, focus's re-read and re-stem of every playbook, focus's bash-command guard check, focus's view regeneration) without changing any output, help text or guard decision, and measure each before and after per call and on T-3667's 1-in-8 test sample (ABAB). Reading 2 (ruled out): drop or defer the features themselves (no recall of playbooks at focus, no views): that changes behaviour the brief says to keep.
## Assumptions (confidence)
## Acceptance criteria
- [x] Every command's help is byte-identical with argparse's gettext bound to identity, and a parser build does no translation lookup when no catalog exists — verify with `python3 plugin/tests/run.py -p test_help.py`
- [x] sampo --version and sampo version print the version and exit 0 without building a parser — verify with `python3 plugin/tests/run.py -p test_gate_friction.py -k version`
- [x] Recall reads the playbooks' tokens from a kept file while no book changes; an edited, added or removed book is read again, and recall ranks as before — verify with `python3 plugin/tests/run.py -p test_recall.py`
- [x] Views regenerate without importing rune while the project has no tower, and with one the tower's line still comes back — verify with `python3 plugin/tests/run.py -p test_genesis.py -k without_a_tower`
- [x] The focus gate asks the guard only about commands that name a path, and every door decision is unchanged — verify with `python3 plugin/tests/run.py -p test_judgment.py`
## Non-goals
## Approach (options → choice → why)
1) Per-cost fixes in place: identity gettext bound in argparse only while Sampo builds its parser and only when gettext finds no catalog (help byte-identical; a test compares every command's help); --version answered in main before any parser; the playbooks' (label, tokens) kept beside the bytecode, stamped by the files' stats (T-3667's verb_docs kept-file pattern, brought in and shared as one helper); profile focus's guard and views passes and cache what repeats. Likely outcome: each named cost mostly gone. Fails if: the guard work is not repeated but needed per call. 2) use what exists: T-3667's kept-file pattern in recall.verb_docs (bring its branch in, factor its body into one kept() helper both use); playbooks.py's sqlite index for recall's playbook hits. Likely outcome: no new index at all. Fails if: its porter tokens rank recall's BM25 differently (they do: recall stems to 5 letters), so recall's hits would move. 3) do less: only --version and gettext. Likely outcome: ~50 ms off --version, ~17 ms off each parser build. Fails if: focus stays the heaviest call (it is, per T-3667). Choice 1 (80%): all five costs named, each small and local.
## Risks and rollback
Risk: a kept index serves stale tokens after a playbook edit: the stamp is every book's mtime_ns and size plus recall.py's own, and a test edits a book and sees the change. Risk: identity gettext changes text for a user with an argparse catalog: bound only when gettext finds none. Risk: a guard cache returns a stale decision: nothing is cached across inputs, only identical repeated work is skipped. Rollback: revert this task's change; kept files sit in __pycache__ and are rebuilt.
## Execution prompt
## Steps
1. [x] Merge T-3667's kept verb docs (1ef32cccf) and measure the baseline: per-call CPU of --version, help, task new, focus; cProfile of focus
2. [x] Test first, then bind argparse's gettext to identity while Sampo builds its parser when no catalog exists
3. [x] Test first, then answer --version in main before any parser build
4. [x] Test first, then keep recall's playbook tokens beside the bytecode, stamped by the books' stats, through one kept-file helper shared with verb_docs
5. [x] Test first, then cut the repeated work in focus's bash-command guard check and view regeneration, with every guard decision unchanged
6. [x] Measure after: per-call CPU of the same calls, and T-3667's 1-in-8 sample before and after in ABAB order
## Resume here
<!-- auto -->
- 2026-11-07T18:04:40Z step 4/6: Test first, then keep recall's playbook tokens beside the bytecode, stamped by the books' stats, through one kept-file helper shared with verb_docs
- git: worktree-agent-a7268047905691c16; 8 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/recall.py, plugin/tests/test_gate_friction.py, plugin/tests/test_genesis.py, plugin/tests/test_help.py, plugin/tests/test_judgment.py, plugin/tests/test_recall.py
- touched since last checkpoint: plugin/lib/sampo/core.py, .fm-scratch/abab.py, plugin/lib/sampo/recall.py, plugin/tests/test_judgment.py
## Docs impact
none: no README or docs/ text covers per-call start-up; the diff changes code docstrings only
## Verification evidence
- (step 1) `Merged 1ef32cccf (T-3667) as cf11bbdcd; baseline per call in a forked child of a PRELOADed parent (.fm-scratch/bench.py 10, CPU-s median of 10, load ~80) and cProfile of focus (.fm-scratch/bench.py prof focus T-0001), gettext share via .fm-scratch/gtcost.py ABAB, guard cold/warm via .fm-scratch/guardcost.py` → forked: --version 47ms, help task 51ms, task new 32ms, focus 85ms. focus profile (204ms under cProfile): recall 134 (115 _tokens calls, 62k stem calls: 113 playbooks re-stemmed), doors.check 28 (fmguard cold: first check_bash ~9-23ms, later ~1ms each; nothing repeats per command), regen_views 19 (rune import 11 of it: ~40 eager re.compile at import, returns None without a tower). Parser builds gettext vs identity: full 39.8->21.2ms, partial task 7.5->5.1, partial focus 3.2->2.7 [tree 164964504276] (2026-11-07T17:45:15Z)
- (step 2) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py -p test_help.py` → exit 0 · Ran 6 tests in 31.9s (6 jobs, 16 at a time; slowest: Help.test_every_command_once_in_tiers_everyday_first 1s, Help.test_parser_builds_skip_argparse_translation_lookups_and_help_reads_the_same 1s, Help [ran] [tree 3adadae72c1c] [world 2f1906870a] (2026-11-07T17:53:45Z)
- (step 3) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py -p test_gate_friction.py -k version` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 16 at a time; slowest: Typos 0s) / OK [ran] [tree 3adadae72c1c] [world 2f1906870a] (2026-11-07T17:53:54Z)
- (step 4) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py -p test_recall.py` → exit 0 · Ran 33 tests in 3.2s (23 jobs, 16 at a time; slowest: FailureMemory 2s, Recall.test_an_m_task_records_a_lesson_at_done 2s, Consolidate.test_two_near_identical_lessons_group_and_an_unrelated_one_stays_ [ran] [tree 542b3e886d26] [world 2f1906870a] (2026-11-07T18:06:36Z)
- (step 5) `nice -n 19 env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py -p test_judgment.py -p test_genesis.py` → exit 0 · Ran 294 tests in 17.1s (61 jobs, 16 at a time; slowest: GenerationReview 13s, ProofBeforePresentation 12s, GenesisRead 10s) / OK [ran] [tree 8fc56c7a6596] [world 2f1906870a] (2026-11-07T18:07:21Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_close_affected test_core test_doctor test_gate_friction test_genesis test_help test_judgment test_left_out test_louhi_models test_mint test_models test_models_systemone test_recall test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [25.68s] [ran] [tree 8fc56c7a6596] [world 2f1906870a] (2026-11-07T18:08:50Z)
- (step 6) `bench.py per-call CPU (forked as the tests' fork server runs them, median of 15; fresh, median of 7) before (cf11bbdcd) and after (8cf6615cd); prof.py cgroup CPU of T-3667's 1-in-8 sample (52 modules, ~825 tests, run.py -j 4 niced) in ABAB order A1 B1 A2 B2` → forked ms: --version 47->3, help task 51->32, task new 32->24, focus 85->43; fresh ms: 116->40, 121->97, 108->91, 167->108. Sample fm calls (forked) CPU-s: A1 185.0, B1 173.4, A2 199.6, B2 175.0 (A mean 192.3, B mean 174.2, -9.4%); share of total 47.1/42.1% -> 39.8/39.5%; totals noise-bound (machine load 50-60, walls 219-802 s). Both A runs failed BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home, both B runs passed [tree 8fc56c7a6596] (2026-11-07T18:44:29Z)
- (audit self) `read the builder's report and the --version fix; gates green in the 13:51 train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:03Z)
- (audit intent) `read the builder's report and the --version fix; gates green in the 13:51 train` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:03Z)
- (audit intent) `read the landed diff (9 files) against the five criteria: cli._untranslated binds argparse gettext to identity only when no catalog is found, main() answers --version before any parser, recall._kept stamps the playbook tokens by file mtime/size, core.py skips rune import with no tower, doors.classify(local_only) skips the guard when no path is named; each has a test in test_help, test_gate_friction, test_recall, test_genesis, test_judgment` → no issues [tree 281b9f00f686] (2026-11-08T04:24:14Z)
- (audit adversary) `read doors._one: the guard call is skipped only when local_only and no path target exists, and the gate acts only on a door == 'local', which needs a path, so no guard-door decision changes; recall._kept reads its kept file only if owned by the current user and not group/other-writable, and falls back to a rebuild on any error or stamp mismatch (stamp includes the file list and python version), writes only when bytecode may be written` → no issues [tree 281b9f00f686] (2026-11-08T04:24:14Z)
- (audit edge) `read the diff for stale and odd cases: an added or removed playbook changes the stamped file list so it rebuilds, recall.py itself is in the stamp, an unreadable or corrupt cache file falls through to build(), --version in-process raises SystemExit(0) like argparse, a gettext catalog present keeps the lookups; test_recall edits, adds and removes a book` → no issues [tree 281b9f00f686] (2026-11-08T04:24:14Z)
- (ac 1) `python3 plugin/tests/run.py -p test_help.py` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 16 at a time; slowest: Help 1s) / OK [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- (ac 2) `python3 plugin/tests/run.py -p test_gate_friction.py -k version` → exit 0 · Ran 3 tests in 0.3s (1 jobs, 16 at a time; slowest: Typos 0s) / OK [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- (ac 3) `python3 plugin/tests/run.py -p test_recall.py` → exit 0 · Ran 34 tests in 5.4s (22 jobs, 16 at a time; slowest: Recall.test_an_m_task_records_a_lesson_at_done 3s, RedGreen 3s, Consolidate.test_two_near_identical_lessons_group_and_an_unrelated_one_stays_out 3 [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- (ac 4) `python3 plugin/tests/run.py -p test_genesis.py -k without_a_tower` → exit 0 · Ran 2 tests in 0.3s (2 jobs, 16 at a time; slowest: GenesisHealth 0s, GenesisExport 0s) / OK [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- (ac 5) `python3 plugin/tests/run.py -p test_judgment.py` → exit 0 · Ran 62 tests in 5.8s (35 jobs, 16 at a time; slowest: Followups 3s, Reversals 3s, DoorPark.test_the_digest_counts_parks_and_asks_by_door 3s) / OK [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree cfb237122d8f] [world 3c28630d6b] (2026-11-08T06:41:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b42bd466)` → as recorded before the merge, after lane tip 3b42bd466 [tree cfb237122d8f] (2026-11-08T06:41:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b42bd466)` → as recorded before the merge, after lane tip 3b42bd466 [tree cfb237122d8f] (2026-11-08T06:41:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3b42bd466)` → as recorded before the merge, after lane tip 3b42bd466 [tree cfb237122d8f] (2026-11-08T06:41:56Z)
## Log
- 2026-11-07T17:32:52Z created
- 2026-11-07T17:37:28Z planned: it has criteria and steps
- 2026-11-07T17:37:35Z set approved=True
- 2026-11-07T17:38:27Z focused
- 2026-11-07T17:38:27Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-07T19:25:33Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 50 affected test module(s), failing test_live.Snapshot; blamed: bisection, 2 probe(s) of only test_live.Snapshot
      File "/tmp/sampo-train-u_zmz8dm/plugin/tests/test_live.py", line 169, in test_the_cli_hands_its_call_log_to_children
        with self.assertRaises(SystemExit):
             ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
    AssertionError: SystemExit not raised
    
    ----------------------------------------------------------------------
    Ran 19 tests in 3.190s
    
    FAILED (failures=1)
    
      failed class: test_live.Snapshot
    
    Ran 3320 tests in 167.4s (1563 jobs, 16 at a time; slowest: LeanKindGateHookDelay 57s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 49s, LeanKindGateSessionLine 48s)
    
    FAILED (1 classes: test_live.Snapshot)
- 2026-11-07T20:46:52Z merged worktree-agent-a7268047905691c16 in merge train
- 2026-11-08T00:44:12Z verified: the full suite is green on b635e1cba
- 2026-11-08T06:45:01Z done
- 2026-11-08T06:45:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7268047905691c16
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a performance task on the `fm` and `sampo` CLIs with five separate cuts: (1) argparse gettext lookup under Python 3.14, (2) `sampo --version` building the full parser in `plugin/lib/sampo/cli.py`, (3) focus re-reading and re-stemming the 113 playbooks, (4) the bash-command guard check in…
- Narrower: only the two argparse items (gettext and `--version`) are in scope, since they are the concrete startup costs. The other three are context for the target, and `plugin/tests/bench_hooks.py` is the measuring tool.
- Structural: skip micro-fixes and cut process spawns instead, by routing hot calls to the native binary `plugin/native/crates/sampo-fast/src/main.rs` or a persistent daemon, so forked `fm` calls in tests and hooks mostly disappear.
- Measurement-only: first build a repeatable per-call and T-3667 profile harness, then fix whichever items it confirms. The request's ms figures are claims until measured.
Approaches:
- Startup path: make `--version` and `--help` short-circuit in `plugin/bin/sampo` and `plugin/bin/fm` before the parser is built. Build subparsers lazily, only for the chosen subcommand. For gettext, cache the translation lookup or stub `gettext.gettext` to identity before the parser is built, since …
- Focus cache: persist the stemmed playbook index (stems keyed by path, mtime and size) on disk. Rebuild only changed files, or compute it once at the point where playbooks change. The code lives in `plugin/lib/fmcore.py`, or whichever module reads the playbooks.
- Guard and views: for the guard check in `plugin/lib/fmguard.py`, precompile its patterns and avoid subprocesses, git calls and config reloads per invocation. For views, regenerate only when inputs changed, using a content hash or HEAD plus the dirty set, and skip otherwise.
- Verification: use `python3 plugin/tests/bench_hooks.py --runs 20` for the per-call numbers, and time the T-3667 test sample before and after each cut separately. Then run `python3 plugin/tests/run.py` and `fm doctor` for correctness.
Failure modes:
- The stem or view cache goes stale. Playbooks edited in the same second at the same size, a HEAD move, or a worktree with uncommitted changes serve old data, and focus output or generated views silently differ from a fresh run. Tests need a cold-cache versus warm-cache equality check, which `fm repl…
- The guard check speeds up by dropping a check. A short-circuit or cached verdict skips a bash command that should have been blocked, or the cache key ignores cwd, env or config, so a verdict is reused where it no longer applies. Hooks then fail open, and that is a security regression.
- The `--version` short-circuit or the gettext stub changes behaviour. Argparse prefix matching, `--help` text, error messages or exit codes diverge from the full parser, and any test asserting on that output breaks. Stubbing gettext globally also leaks into other libraries in the same process.
- The numbers do not carry over. A gain measured on a warm single call disappears on the T-3667 sample if the cache is cold in every forked child, or if the test runner uses a fresh temp dir per call. The 48% CPU share is then not reduced, even though the micro-benchmark improved.
## Dissent
- [x] rival reading: Narrower: only the two argparse items (gettext and `--version`) are in scope, since they are the concrete startup costs. The other three are context for the target, and `plugin/tests/bench_hooks.py` is the measuring tool. — answered: rejected: the request names five costs and its measurement on the sample; the other three are the larger share (focus is the heaviest call)
- [x] rival reading: Structural: skip micro-fixes and cut process spawns instead, by routing hot calls to the native binary `plugin/native/crates/sampo-fast/src/main.rs` or a persistent daemon, so forked `fm` calls in tests and hooks mostly disappear. — answered: rejected: a native binary or daemon is a separate L change; this task cuts the per-call work every path (fork server, hooks, terminal) still pays
- [x] rival reading: Measurement-only: first build a repeatable per-call and T-3667 profile harness, then fix whichever items it confirms. The request's ms figures are claims until measured. — answered: adopted: step 1 measures each named cost per call and by cProfile before any fix; a cost not confirmed is not cut
- [x] rival approach: Startup path: make `--version` and `--help` short-circuit in `plugin/bin/sampo` and `plugin/bin/fm` before the parser is built. Build subparsers lazily, only for the chosen subcommand. For gettext, cache the translation lookup or stub `gettext.gettext` to identity before the parser is built, since … — answered: adopted in part: --version answered before any parser; --help keeps its parser (it prints the root's text, already cheap); subparsers are already built only for the chosen command (T-2016); gettext s…
- [x] rival approach: Focus cache: persist the stemmed playbook index (stems keyed by path, mtime and size) on disk. Rebuild only changed files, or compute it once at the point where playbooks change. The code lives in `plugin/lib/fmcore.py`, or whichever module reads the playbooks. — answered: adopted: stems keyed by path, mtime and size, kept on disk (recall.py reads the books, not fmcore)
- [x] rival approach: Guard and views: for the guard check in `plugin/lib/fmguard.py`, precompile its patterns and avoid subprocesses, git calls and config reloads per invocation. For views, regenerate only when inputs changed, using a content hash or HEAD plus the dirty set, and skip otherwise. — answered: adopted as the method: profile first, then skip only repeated work; no decision cached across inputs
- [x] rival approach: Verification: use `python3 plugin/tests/bench_hooks.py --runs 20` for the per-call numbers, and time the T-3667 test sample before and after each cut separately. Then run `python3 plugin/tests/run.py` and `fm doctor` for correctness. — answered: adopted in part: per-call CPU by percall and measure.py, T-3667's sample ABAB; the full suite runs at the merge (sampo check --affected here)
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3577 [PERFORMANCE M, active, 3 steps] PERFORMANCE hooks hot path (user 2026-11-06: fast-track the Python CPU fixes): every…
- decision 2026-10-30: [cites: user steer 2026-10-29: push to main without asking] Push grant (the user's own words, after gen-0): "feel free to push to main at any time w…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: fm's per-call overhead is cut: forked fm calls were 48% of the test suite's CPU, and every call paid for imports and parsers it never used; --version builds no parser (T-3677)
TITLE: fm per-call overhead cut (T-3677)
LESSON: Measure where a suite's CPU goes before tuning tests: here half of it was the CLI's own start-up, paid on every call.
NUMBERS: forked per-call CPU: --version 47 → 3 ms, focus 85 → 43 ms, help task 51 → 32 ms, task new 32 → 24 ms; fm calls' CPU in the 1-in-8 test sample: mean 192.3 → 174.2 s, -9.4% (bench.py median of 15, prof.py cgroup CPU in ABAB order; totals noise-bound at load 50-60)
DOCS: none: no README or docs/ text covers per-call start-up; the diff changes code docstrings only
## Measurements
forked per-call CPU: --version 47 → 3 ms, focus 85 → 43 ms, help task 51 → 32 ms, task new 32 → 24 ms; fm calls' CPU in the 1-in-8 test sample: mean 192.3 → 174.2 s, -9.4% (bench.py median of 15, prof.py cgroup CPU in ABAB order; totals noise-bound at load 50-60)
## Lessons
- Measure where a suite's CPU goes before tuning tests: here half of it was the CLI's own start-up, paid on every call.
## Files touched
- .fm-scratch/percall.py
- .fm-scratch/bench.py
- .fm-scratch/who.py
- .fm-scratch/guardcost.py
- .fm-scratch/gtcost.py
- plugin/tests/test_help.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_gate_friction.py
- plugin/tests/test_recall.py
- plugin/tests/test_genesis.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/core.py
- .fm-scratch/abab.py
- plugin/tests/test_judgment.py
- plugin/lib/sampo/doors.py
- .fm-scratch/commit-msg.txt
