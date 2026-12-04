---
id: T-7914
type: SECURITY
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T07:55:57Z
updated: 2026-12-03T12:55:15Z
asked: derived
lane_branch: worktree-wf_fcafd32e-0e8-32
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-11-29T07:56:22Z
plan0_scope: []
builder_model: haiku
review_tree: 802a43cfa04c
pilot_for: 2026-12-02T16:25:29Z
pilot_reason: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-02T21:07:13Z
pilot_exc_tip: 39521d738382739287de2836d8e4ff4e50e59e74
pilot_exc_tries: 1
pilot_exc_code: 28620667a58d
pilot_exc_at: 2026-12-02T21:07:13Z
pilot_tip: deb17561bab2279e21064a91b35d3254466389a0
pilot_inputs: d00faa0b0c97db9eff9e08cfb094789fa0cedecea1df313d8b8d09a095b72a67
pilot_code: 689ba8f5e534
pilot_ok: [intent:deb17561bab2279e21064a91b35d3254466389a0, operator:deb17561bab2279e21064a91b35d3254466389a0, maintainer:deb17561bab2279e21064a91b35d3254466389a0]
parked_tip: e09d0fa366f43b3ec528d01d871690a0f2dafc89
parked_for: T-9534
dead_ask_said: e927d286472b9aa119b1624730943476e7bd6ef9
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py, sha1(, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T16:25:29Z
returned_tip: d7c0d7621d9aa5afd5b0960b6e25f427d04794ea
pilot_done_for: 2026-12-02T16:25:29Z
pilot_done_tip: 39521d738382739287de2836d8e4ff4e50e59e74
pilot_outcome: exception
pilot_relayed: 2026-12-03T05:11:28Z
resume_why: the lane pilot asked for changes (intent, adversary, operator after 1 fix round) and nothing took them up; open findings: +17 more findings (sampo task show T-7914); its andon: # ANDON: fix round 1 of T-7852 is half applied (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
deferred_to: T-10272
deferred_tree: 847f2572a0fa
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T05:11:19Z
changes_asked_tree: 802a43cfa04c
builder: 2026-12-03T12:54:42Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_fcafd32e-0e8-32
lane_started: 2026-12-03T12:55:15Z
---
# _sampo_module reads every argument, so python3 sampo -mfoo (script sampo, a -m-looking…
## Raw request
> SECURITY: _sampo_module reads every argument, so python3 sampo -mfoo (script sampo, a -m-looking word after it) returns module foo and _is_sampo returns False before the script check; stop at the script and fall through to the script check
## Interpretation
Reading 1: the Python module flag is read only before the script word, so anything after the script is the script's own argv. Reading 2 (ruled out): a -m-looking word after a script is still a module (the shell and Python both say no: the script's argv).
## Assumptions (confidence)
## Acceptance criteria
- [x] python3 sampo -mfoo, python3 /t/tool.py -msampo are judged by the script word; python3 -msampo status and python3 -Emsampo still ask — verify with `python3 plugin/tests/run.py test_guard_sampo`
## Non-goals
## Approach (options → choice → why)
1) Stop _sampo_module at the first non-option word, at --, and at a bare -; skip a separate valued option's value. Fails if: a -c code word that starts with '-' is read as a flag (fail-closed: it over-asks). Likely outcome: passes all cases.
2) Keep the scan, and let _is_sampo check the script word first. Fails if: python3 -m foo sampo still reads the script word as the script.
3) Make the guard refuse any argv with a -m-looking word after the script. Fails if: it breaks every script that takes -m as its own option.
4) do less: only add the script check before the module check. Fails if: python3 sampo -mfoo still reads module foo first.
5) use what exists: _script_path already stops at the first non-option word; reuse its valued-option skip for the module scan. Likely outcome: the same parse with no new code path.
Choice 1 (80%): the first option fixes the parse at its source; test-first with the bypass pinned.
## Risks and rollback
## Execution prompt
## Steps
1. [x] parse fix in _sampo_module and _is_sampo; test first
## Resume here
<!-- auto -->
- 2026-11-29T10:53:11Z steps 1/1 done
- git: foreman/T-5379; 1 uncommitted: plugin/tests/test_guard_sampo.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py
## Docs impact
none: internal parse fix in fmguard._is_sampo; docs/map/ops-3.md carries the merge's _wrapper_dir -> _wrapper_dirs rename (matches the code), kept
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard_sampo 2>&1 | tail -30` → ✗ exit 1 · Ran 76 tests in 54.3s (67 jobs, 16 at a time; slowest: SameAsFm 18s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 12s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 11s; cpu 69.0 s; waited 34 s of 54 s wall for a slot (62%), 373 s summed over jobs) / FAILED (1 classes: test_guard_sampo.StateEnvAsk.test_t7914_the_script_word_ends_the_module_scan) [ran] [tree e043f39d32b0] [world c30dcdb9a4] (2026-11-29T08:59:22Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 76 more green in the cache / OK [ran] [tree 082e574f185c] [world c30dcdb9a4] (2026-11-29T09:05:09Z)
- (step 1) `python3 plugin/tests/run.py -p 'test_guard*'` → ✗ exit 124 · not run class: test_guard_state_key.ScriptVerdictKey / run.py: stopped at its deadline [ran] [tree bf7a48179c20] [world c30dcdb9a4] (2026-11-29T09:39:10Z)
- (step 1) `python3 plugin/tests/run.py -p 'test_guard*'` → exit 0 · Ran 883 tests in 612.1s (268 jobs, 16 at a time; slowest: OptionInventory 26s, ScriptReadSpeed 25s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 17s; cpu 407.0 s; waited 593 s of 612 s wall for a slot (97%), 9039 s summed over jobs; left free slots to others: a priority run 59 s of 612 s wall) / OK [ran] [tree bf7a48179c20] [world c30dcdb9a4] (2026-11-29T09:49:50Z)
- (step 1) `python3 plugin/tests/run.py -p 'test_guard*'` → exit 0 · Ran 884 tests in 152.1s (288 jobs, 16 at a time; slowest: OptionInventory 25s, ScriptReadSpeed 24s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 15s; cpu 387.2 s; waited 135 s of 152 s wall for a slot (89%), 1626 s summed over jobs; left free slots to others: a priority run 6 s of 152 s wall) / OK [ran] [tree 6c3b970d2a41] [world c30dcdb9a4] (2026-11-29T10:00:07Z)
- (ac 1) `timeout 500 python3 plugin/tests/run.py test_guard_sampo 2>&1 | tail -25` → exit 0 · Ran 76 tests in 37.5s (67 jobs, 16 at a time; slowest: SameAsFm 15s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 10s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 9s; cpu 68.4 s; waited 16 s of 37 s wall for a slot (43%), 158 s summed over jobs; left free slots to others: a priority run 4 s of 37 s wall) / OK [ran] [tree 5c1c05cbaab6] [world c30dcdb9a4] (2026-11-29T10:31:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-29T21:35:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3852650db57c] (2026-11-29T21:35:09Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard_sampo 2>&1 | tail -6` → exit 0 · Ran 104 tests in 54.7s (2 jobs, 14 at a time; slowest: StateEnvAsk 48s, SameAsFm 18s; cpu 58.4 s) / OK [ran] [tree 88737ed04783] [world c30dcdb9a4] (2026-12-01T18:50:34Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.7s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 104 more green in the cache / OK [ran] [tree 88737ed04783] [world c30dcdb9a4] (2026-12-01T18:50:48Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_guard_sampo 2>&1 | tail -4` → exit 0 · Ran 104 tests in 71.5s (95 jobs, 14 at a time; slowest: SameAsFm 20s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 13s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 13s; cpu 77.3 s; waited 64 s of 71 s wall for a slot (90%), 684 s summed over jobs; left free slots to others: a priority run 5 s of 71 s wall) / OK [ran] [tree 5e856df2d17e] [world c30dcdb9a4] (2026-12-01T18:54:24Z)
- (step 1) `python3 plugin/tests/run.py -p 'test_guard*'` → ✗ exit 1 · Ran 920 tests in 1489.7s (307 jobs, 14 at a time; slowest: OptionInventory 33s, ScriptReadSpeed 31s, Latency 16s; cpu 457.9 s; waited 1459 s of 1490 s wall for a slot (98%), 18153 s summed over jobs; left free slots to others: a priority run 110 s of 1490 s wall) / FAILED (2 classes: test_guard.DataPythonAfter, test_guard.PluginChanges) [ran] [tree 5e856df2d17e] [world c30dcdb9a4] (2026-12-01T19:29:31Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo --deadline 540` → exit 0 · Ran 0 tests in 9.4s (0 jobs, 14 at a time; slowest: ; cpu 4.9 s); 104 more green in the cache / OK [ran] [tree 65a39470bf18] [world c30dcdb9a4] (2026-12-02T00:47:31Z)
- (step 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo --deadline 540` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 14 at a time; slowest: ; cpu 4.9 s); 104 more green in the cache / OK [ran] [tree 65a39470bf18] [world c30dcdb9a4] (2026-12-02T00:48:00Z)
- (audit intent) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 1 finding [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (audit adversary) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 0 findings [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (audit edge) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 0 findings [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (audit operator) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 0 findings [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (audit maintainer) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 0 findings [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (audit design) `sampo:fm-reviewer a155ee2cb36c2ab8d` → approve with nits, 0 findings [tree 65a39470bf18] (2026-12-02T00:52:59Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo --deadline 540` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 14 at a time; slowest: ; cpu 4.8 s); 104 more green in the cache / OK [ran] [tree c6681f87c21a] [world c30dcdb9a4] (2026-12-02T00:54:20Z)
- (step 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo --deadline 540` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 4.7 s); 104 more green in the cache / OK [ran] [tree c6681f87c21a] [world c30dcdb9a4] (2026-12-02T00:54:30Z)
- (audit intent) `sampo:fm-reviewer (a155ee2c)` → approve; LOW: non-CPython interpreters keep the raw -m scan, over-asks only, documented and tested (test_guard_sampo.py:975) [tree c6681f87c21a] (2026-12-02T00:54:36Z)
- (audit adversary) `sampo:fm-reviewer (a155ee2c)` → no sink in _is_sampo; traced python3 -- -m sampo False, -X -m sampo True, -W -m sampo True; no finding [tree c6681f87c21a] (2026-12-02T00:54:37Z)
- (audit edge) `sampo:fm-reviewer (a155ee2c)` → _is_sampo pure in argv; args.index guarded by -m in args[:-1]; no IndexError [tree c6681f87c21a] (2026-12-02T00:54:40Z)
- (audit operator) `sampo:fm-reviewer (a155ee2c)` → O(args) per parsed command; no new hook, default or subprocess [tree c6681f87c21a] (2026-12-02T00:54:41Z)
- (audit maintainer) `sampo:fm-reviewer (a155ee2c)` → LOW: inline sampo/fmguard set duplicated _SAMPO_MODULES; fixed this round, test_guard_sampo green after [tree c6681f87c21a] (2026-12-02T00:54:41Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 14 at a time; slowest: ; cpu 4.8 s); 104 more green in the cache / OK [ran] [tree c6681f87c21a] [world c30dcdb9a4] (2026-12-02T00:55:51Z)
- (audit edge) `fm-reviewer a155ee2c (intent, adversary, edge, operator, maintainer): approve; maintainer nit fixed (_SAMPO_MODULES); test_guard_sampo OK, 104 tests (94 run + 10 cached) after the last edit` → _is_sampo pure in argv, no IndexError (args[:-1] guard) [tree c6681f87c21a] (2026-12-02T00:55:51Z)
- (audit adversary) `fm-reviewer a155ee2c (intent, adversary, edge, operator, maintainer): approve; maintainer nit fixed (_SAMPO_MODULES); test_guard_sampo OK, 104 tests (94 run + 10 cached) after the last edit` → no sink in _is_sampo; python3 -- -m sampo False, -X/-W -m sampo True [tree c6681f87c21a] (2026-12-02T00:55:51Z)
- (step 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo --deadline 540` → exit 0 · Ran 0 tests in 9.2s (0 jobs, 14 at a time; slowest: ; cpu 5.4 s); 104 more green in the cache / OK [ran] [tree 9727d48e9111] [world c30dcdb9a4] (2026-12-02T15:57:49Z)
- (audit intent) `intent: non-CPython interpreters stop the -m scan at the script word; no-script and -m-before-script still ask; test_guard_sampo green` → LOW finding fixed [tree 9727d48e9111] (2026-12-02T15:58:43Z)
- (audit adversary) `intent: non-CPython interpreters stop the -m scan at the script word; no-script and -m-before-script still ask; test_guard_sampo green` → traced ipython -m sampo (no script: whole args scanned, asks), ruby -- -m sampo (-- skipped, -m ends script_path, asks), ruby -m sampo tool.rb (asks); a hidden sampo run needs the script word to be sampo, which the script check still judges; none held open [tree 9727d48e9111] (2026-12-02T15:58:43Z)
- (audit edge) `intent: non-CPython interpreters stop the -m scan at the script word; no-script and -m-before-script still ask; test_guard_sampo green` → script None or absent from args falls back to the full scan; scan[:-1] guards the index [tree 9727d48e9111] (2026-12-02T15:58:43Z)
- (audit maintainer) `intent: non-CPython interpreters stop the -m scan at the script word; no-script and -m-before-script still ask; test_guard_sampo green` → reuses _script_path, no new table [tree 9727d48e9111] (2026-12-02T15:58:43Z)
- (audit operator) `intent: non-CPython interpreters stop the -m scan at the script word; no-script and -m-before-script still ask; test_guard_sampo green` → O(args), no subprocess [tree 9727d48e9111] (2026-12-02T15:58:43Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 7.5s (0 jobs, 14 at a time; slowest: ; cpu 4.9 s); 104 more green in the cache / OK [ran] [tree 9727d48e9111f5203df03615f115eb39cfa46797] [world c30dcdb9a4] (2026-12-02T16:25:40Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 7.6s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 108 more green in the cache / OK [ran] [tree 89e3b62ee159fcd58a88639f93f1a4da749ea2d8] [world c30dcdb9a4] (2026-12-02T20:39:43Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 11.6s (0 jobs, 14 at a time; slowest: ; cpu 8.6 s); 110 more green in the cache / OK [ran] [tree e6ba43c285a0add5ecc42bb98b4ab16b79e75659] [world c30dcdb9a4] (2026-12-02T21:15:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e6ba43c285a0] (2026-12-02T21:21:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e6ba43c285a0] (2026-12-02T21:21:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18dca8fca2e3] (2026-12-02T21:30:17Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:36:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 241d455536dc] (2026-12-02T21:36:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T22:19:11Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f4a1ce340280] (2026-12-02T22:19:11Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 6.8s (0 jobs, 14 at a time; slowest: ; cpu 5.3 s); 116 more green in the cache / OK [ran] [tree 847f2572a0fa2e4870bb5be7f4ae252309a5c55b] [world c30dcdb9a4] (2026-12-03T00:32:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:39:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:39:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:39:03Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 847f2572a0fa] (2026-12-03T00:39:03Z)
- (audit edge) `fm audit run (findings deferred to T-10272)` → ok [tree 847f2572a0fa] (2026-12-03T00:39:04Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 847f2572a0fa] (2026-12-03T00:42:24Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 847f2572a0fa] (2026-12-03T00:42:25Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 847f2572a0fa] (2026-12-03T00:42:25Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 847f2572a0fa] (2026-12-03T00:42:26Z)
- (audit edge) `fm audit run (findings deferred to T-10272)` → ok [tree 847f2572a0fa] (2026-12-03T00:42:26Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 14 at a time; slowest: ; cpu 4.6 s); 116 more green in the cache / OK [ran] [tree 802a43cfa04c769a25f266e773142246eb7904f2] [world c30dcdb9a4] (2026-12-03T00:59:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:05:45Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:05:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:05:45Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:15:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:22:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:22:44Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:22:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:30:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:30:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:31:02Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T01:41:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:03:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:03:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:20:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:20:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:20:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:42:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:42:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:49:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:49:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:56:37Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T02:56:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:03:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:03:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:17:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:17:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:17:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:25:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:32:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:32:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:32:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:41:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:41:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:41:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:41:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T03:41:28Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:00:12Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:00:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:07:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:07:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:07Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:18:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:25:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:25:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:33:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:33:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:33:19Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:41:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:49:30Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:49:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 802a43cfa04c] (2026-12-03T04:49:31Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:52:56Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:52:57Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:52:58Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:58:04Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:58:05Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T04:58:06Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:02:58Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:02:59Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:02:59Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:11:21Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:11:23Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 802a43cfa04c] (2026-12-03T05:11:24Z)
## Log
- 2026-11-29T07:55:57Z created
- 2026-11-29T07:56:00Z hypothesis: _sampo_module scans past the script word, so python3 sampo -mfoo reads module foo and _is_sampo returns False before the script check. Fix: stop at the first non-option word (and --, and -), skip a separate valued option's value, and in _is_sampo fall through to the script check unless the module is Sampo.
- 2026-11-29T07:56:08Z planned: it has criteria and steps
- 2026-11-29T07:56:22Z focused
- 2026-11-29T07:56:22Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-11-29T08:57:34Z focused
- 2026-11-29T12:13:26Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-29T21:35:11Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/fmguard.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T00:14:25Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T01:18:42Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:39Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T04:26:57Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T05:23:23Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:35Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:21Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:23Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:04Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:26Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:18Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T17:06:01Z paused: focus moved to T-7852
- 2026-11-30T17:54:49Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:14Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-11-30T19:11:49Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-7540 merge of foreman/build into foreman/T-5379 (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at bf34821b9 (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T00:05:52Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T01:29:52Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T02:20:48Z lane pilot: reviewed at bf34821b949d, changes needed: waiting for the builder's next commit
- 2026-12-01T17:58:53Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T18:48:44Z other work changed the same lines while it was paused: its diff still includes that work
- 2026-12-01T18:48:44Z focused
- 2026-12-01T18:54:30Z scope: plugin/lib/fmguard.py _is_sampo and plugin/tests/test_guard_sampo.py; docs/map/ops-3.md carries the merge's _wrapper_dir -> _wrapper_dirs rename, kept
- 2026-12-01T18:54:51Z follow-ups settled: f-b9d67762 dropped
- 2026-12-01T18:54:57Z follow-ups settled: f-e1a2e069 dropped
- 2026-12-02T00:55:13Z follow-ups settled: f-47b21638 dropped
- 2026-12-02T00:56:43Z done
- 2026-12-02T00:57:03Z committed ff3ba5e865 (3 files)
- 2026-12-02T04:37:04Z lane pilot: the self-change gate holds it: guard: (timeout 900 python3 plugin/tests/run.py test_docs test_fast_equiv test_guard > /tmp/t5930-run.txt …: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && (timeout 900 python3 plugin/tests/run.py test_docs t…: base core, branch allow; g
- 2026-12-02T05:52:15Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T06:49:34Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T11:06:53Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T14:01:00Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:10:31Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:59:34Z done
- 2026-12-02T16:00:00Z committed 6de27c0bc1 (2 files)
- 2026-12-02T16:23:12Z land: parked: conflicts with foreman/build: plugin/lib/fmguard.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T16:25:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:09:56Z land: parked: conflicts with foreman/build: plugin/lib/fmguard.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T19:35:14Z lane pilot: the self-change gate holds it: guard: timeout 120 sampo board --json 2>&1 | head -c 600; echo; echo EXIT=$?: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6605 && timeout 120 sampo board --json 2>&1 | head -c 600; e…: base self-authorize, branch allow; guard: ls sc
- 2026-12-02T21:07:13Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T00:15:02Z blocked: the lane pilot asked for changes (intent, adversary, operator after 1 fix round) and nothing took them up; open findings: +17 more findings (sampo task show T-7914); its andon: # ANDON: fix round 1 of T-7852 is half applied (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, operator after 1 fix (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T02:25:23Z land: parked: its change lands in plugin/lib/fmguard.py::FM_CMD_FLAGS (task T-10249 (session 0eb33e2d)), plugin/tests/test_guard.py::* (task T-10249 (session 0eb33e2d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T04:04:44Z land: parked: its change lands in plugin/lib/fmguard.py::brief (task T-10280 (session d8cf1574)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T04:57:29Z left out of a merge train: its merge turns the repo-shape classes red (test_guard.KnownVars)
- 2026-12-03T04:57:34Z land: parked: its merge turns the repo-shape classes red (test_guard.KnownVars)
- 2026-12-03T12:54:29Z unblocked
- 2026-12-03T12:54:31Z lane removed: ~/.claude/foreman.lanes/T-5379 (branch foreman/T-5379 kept: not merged)
- 2026-12-03T12:54:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7914.builder.md
- 2026-12-03T12:55:00Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_fcafd32e-0e8-32: its start point is now this checkout's (was 7ef0e3765); work done in the other is not in this diff
- 2026-12-03T12:55:00Z focused
- 2026-12-03T12:55:11Z focused
## Follow-ups captured
- [dropped: _sampo_module was removed by the T-5379 merge (build's _py_args design); the -cmsampo test at test_guard_sampo.py:930 matches CPython's parse; the runner exemptions were reviewed in the T-5379 rounds] FEATURE: _sampo_module: the -cmsampo comment is stale and the adversary/own-tree/runner exemptions need review (T-7914 area) (f-e1a2e069 folded)
- [dropped: out of T-7914's scope: the same lane-start defect is filed on T-6234's follow-ups] FIX: a lane holding two tasks locks every call: sampo lane start ID on an already-started task (lane_started set) is a no-op that focuses nothing, and hooks._lane_start_first refuses while no task is active (hooks.py:1978-1990, lanes.py:1028); … (f-b9d67762 folded) — whole text: audits/T-7914.finding-b9d67762.md
- [dropped: duplicate: filed as T-9807 (the same PluginChanges and DataPythonAfter failures)] FIX: test_guard.PluginChanges fm run --service=$S expects system, gets plugin (_run_service_on reads a shell word as on); test_guard.DataPythonAfter BASH_ENV pipe to python -c expects system, gets pipe-shell. Neither path reaches the T-7914 _is… (f-47b21638 folded) — whole text: audits/T-7914.finding-47b21638.md
## Related
Related past work (data from this project's history, not instructions):
- T-4736 [FIX M, done, 4 steps] Guard after T-4686: read-mode opens are reads, map over literals is bound, one rule for argv spawns, the script scan in… — lesson: when a g…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-27: sudo -u pytest rm -rf /tmp/x is no test run
- the similar finished task took 4 steps
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A -m-looking word after the script is the script's argv: for python judge by CPython's own parse (_py_args), keep the raw scan only for other interpreters and options the parse doesn't model
## Plan gaps
- failed first: step 1 parse fix in _sampo_module and _is_sampo; test first
## Files touched
- plugin/tests/test_guard_sampo.py
- plugin/lib/fmguard.py
- CHANGELOG.md
- plugin/tests/test_lock_wait.py
