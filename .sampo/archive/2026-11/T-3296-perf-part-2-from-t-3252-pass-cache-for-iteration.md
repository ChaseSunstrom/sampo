---
id: T-3296
type: PERFORMANCE
tier: L
status: done
priority: normal
scope: [plugin/tests/run.py, plugin/tests/perf_bench.py, plugin/lib/sampo/works.py, plugin/lib/sampo/shot.py, plugin/lib/sampo/night.py, plugin/lib/sampo/models.py, plugin/tests/test_pass_cache.py, plugin/tests/test_slots.py, plugin/tests/test_design_works.py, research/perf/, CHANGELOG.md, plugin/tests/test_fmshot.py, plugin/tests/test_live_page.py, plugin/tests/test_perf_bench.py, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/tests/test_site.py, plugin/tests/test_site_build.py, plugin/tests/test_site_landing.py, plugin/tests/test_site_sections.py, research/perf/bench.jsonl]
depends_on: [T-3297, T-3270]
source: user
created: 2026-11-06T02:55:22Z
updated: 2026-11-08T17:52:15Z
rival_at: 2026-11-07T05:50:11Z
rival_split: true
base: bb67c8684f50fa235f163dc8792631aed4aad57c
base_tree: 11e1d7b4faade5e695996d47368f273629249d83
plan0_at: 2026-11-07T05:50:54Z
plan0_scope: [plugin/tests/run.py, plugin/tests/perf_bench.py, plugin/lib/sampo/works.py, plugin/lib/sampo/shot.py, plugin/lib/sampo/night.py, plugin/lib/sampo/models.py, plugin/tests/test_pass_cache.py, plugin/tests/test_slots.py, plugin/tests/test_design_works.py, research/perf/, CHANGELOG.md]
builder_returned: 2026-11-07T06:42:24Z
lane_stop: merged 2026-11-07T09:44:19Z
verified: ok
unproven: [data, perf-typed, typed]
---
# PERF part 2 (from T-3252): pass cache for iteration runs, one browser per run, SCHED_IDLE generators, model thread caps, and the before/after bench
## Raw request
> PERF part 2 (from T-3252): pass cache for iteration runs, one browser per run, SCHED_IDLE generators, model thread caps, and the before/after bench
## Interpretation
Reading 1 (chosen): the rest of T-3252 after part 1 (T-3297: slot pool, fork server, bench, lane ceiling): a pass cache so iteration runs (check --affected, evidence runs) skip a test class whose inputs haven't changed, while ship and post-merge gates always run in full; one browser shared per run for works and page tests instead of a launch per check; generators (moons, cards, night) at SCHED_IDLE by default; local model servers' CPU threads capped when the model sits fully on the GPU (measured 200% CPU); and an ABAB before/after bench. The user lifted the CPU limit on 2026-11-06, so the goal is throughput and correctness under many parallel lanes, not a cap. T-3270 (ambient verdict reuse by tree id, in a lane) overlaps the pass cache: build on it. Reading 2 (ruled out): drop part 2 since CPU no longer matters. Ruled out because the same waste is what made ~20 lanes thrash at load 250 and fail timing tests.
## Assumptions (confidence)
## Acceptance criteria
- [x] works and page tests share one browser per run; night generator jobs (moons grow, moons funnel) run at nice 19, other night jobs at nice 10 at most — verify with `python3 plugin/tests/run.py test_slots test_design_works`
- [x] a before/after bench with the slot pool, run ABAB on a comparable machine state, recorded in research/perf/bench.jsonl, keeping only what won — verify with `python3 plugin/tests/run.py test_perf_bench`
## Non-goals
## Approach (options → choice → why)
1. Pass cache, opt-in per invocation: run.py consults it only when its caller passes --pass-cache (check --affected and task evidence do; ship, post-merge verify and full sampo check never do, and run.py ignores any env flag). The key is content-addressed: the class's test file, every module it imported (recorded from sys.modules after its run), the fixture/data files under plugin/tests it opened, run.py itself and the Python version; a pass for a key is valid in any worktree. One file per key, written atomically (tmp + rename), so 20 lanes can't corrupt it. Then one shared browser per run with a fresh context per check and a relaunch after a crash; SCHED_IDLE for moons, cards and night; model-server thread caps only when the server reports every layer on the GPU. Bench ABAB last, 3 repetitions per arm, keep a change only above a 10% win. Likely outcome: iteration runs drop to the classes a change reaches, with no stale green in a gate.
2. Reuse T-3270's tree-id verdict only. Likely outcome: helps only when nothing at all changed; fails if: one unrelated edit invalidates everything.
3. Cache at module granularity by mtime. fails if: an edited helper a class imports leaves a stale pass.
4. Do less: only SCHED_IDLE and thread caps. Likely outcome: small, safe; leaves the biggest waste in place.

Choice 1 (82%): a content-addressed, opt-in cache can't feed a gate, and the key covers imports, data files and the runner. Captured: none.
## Risks and rollback
Fails: a shared browser leaks state between tests (fresh context each), a thread cap slows a partly offloaded model (only fully GPU-resident llama-server we launch). Undo: git revert the commit; each change is per-process.
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1671, T-1674, T-1678, T-1723.
## Execution prompt
## Steps
1. [x] pass cache for iteration runs only
2. [x] one browser per run; SCHED_IDLE generators; model thread caps
3. [x] bench after, ABAB: record before and after, keep only what won
## Resume here
<!-- auto -->
- 2026-11-07T06:25:34Z step 2/3: one browser per run; SCHED_IDLE generators; model thread caps
- git: worktree-agent-ab186e81e036755bf; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_fmshot.py, plugin/tests/test_slots.py, plugin/lib/sampo/night.py, plugin/lib/sampo/shot.py, plugin/tests/test_live_page.py, plugin/tests/test_perf_bench.py, plugin/tests/perf_bench.py, research/perf/bench.jsonl, plugin/tests/test_critique.py, plugin/tests/test_site.py, plugin/tests/test_site_build.py, plugin/tests/test_site_landing.py, plugin/tests/test_site_sections.py
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_slots` → red as expected (exit 1) · Ran 11 tests in 2.9s (2 jobs, 16 at a time; slowest: Slots 1s, Idle 0s) / FAILED (1 classes: test_slots.Idle) [ran] [tree c5741e54725e] [world 2f1906870a] (2026-11-07T05:52:18Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_slots test_fmshot test_live_page test_design_works` → exit 0 · Ran 110 tests in 54.0s (38 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s, Diff 31s, Page.test_the_charts_are_drawn_from_one_kit_labelled_and_readab [ran] [tree b59a4f6275ee] [world 2f1906870a] (2026-11-07T05:53:40Z)
- (step 3) `nice -n 19 python3 plugin/tests/run.py test_perf_bench` → exit 0 · Ran 2 tests in 8.1s (1 jobs, 16 at a time; slowest: Bench 8s) / OK [ran] [tree 05126b869d8b] [world 2f1906870a] (2026-11-07T05:54:21Z)
- (step 3) `nice -n 19 python3 plugin/tests/perf_bench.py --abab browser --pages 20 --reps 3 --note 'T-3296 browser per page vs shared, load ~30'` → exit 0 · "verdict": "won" / } [ran] [tree aa1ccb253928] [world 2f1906870a] (2026-11-07T05:55:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit test_board_surfaces test_brainstorm_skill test_budget test_clean_helpers test_cli test_cognition test_core test_docs test_doctor test_ecosystem test_find test_fmshot test_goal test_ideas test_ideation test_kalevala test_knowledge test_lake test_learning2 test_left_out test_live_page test_loop test_louhi_loop test_mcp test_models test_moons_scale test_night test_outcomes test_outside test_page test_panic test_perf_bench test_portability test_proof test_recall test_redefinitions test_reliability_tools test_rename_aliases test_rename_scan test_research test_research_rigor test_roles test_safety test_scout test_second test_shot test_site test_site_sections test_slots test_suite_hygiene test_sync test_tidy test_trust test_ui test_verbs_nopipe test_verifier && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 176 tests across 6 files. [20.01s] [ran] [tree aa1ccb253928] [world 2f1906870a] (2026-11-07T05:57:59Z)
- (step 1) `superseded by T-3593 (coverage selection)` → n/a (2026-11-07T05:58:29Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_site test_site_landing test_site_sections test_site_build test_critique` → ✗ exit 124 · FAILED (1 classes: test_critique.InABrowser) / run.py: stopped at its deadline [ran] [tree ec9cf8f0af66] [world 2f1906870a] (2026-11-07T06:17:20Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_site test_site_landing test_site_sections test_site_build test_live_page test_fmshot test_slots test_night test_perf_bench` → ✗ exit 1 · Ran 238 tests in 140.0s (170 jobs, 16 at a time; slowest: Landing 56s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 55s, Header 54s) / FAILED (1 classes: test_fmshot.Unruly.test_a [ran] [tree ba56cc0b68f0] [world 2f1906870a] (2026-11-07T06:31:34Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_fmshot test_slots test_night` → exit 0 · Ran 102 tests in 35.9s (91 jobs, 16 at a time; slowest: InABrowser.test_an_animated_page_gets_a_poster_and_frozen_holds_it_still 14s, Diff.test_in_a_browser_a_font_that_fails_to_load_is_caught 12s, Ni [ran] [tree ba56cc0b68f0] [world 2f1906870a] (2026-11-07T06:32:15Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_audit test_board_surfaces test_brainstorm_skill test_budget test_clean_helpers test_cli test_cognition test_core test_docs test_doctor test_ecosystem test_find test_fmshot test_goal test_ideas test_ideation test_kalevala test_knowledge test_lake test_learning2 test_left_out test_live_page test_loop test_louhi_loop test_mcp test_models test_moons_scale test_night test_outcomes test_outside test_page test_panic test_perf_bench test_portability test_proof test_recall test_redefinitions test_reliability_tools test_rename_aliases test_rename_scan test_research test_research_rigor test_roles test_safety test_scout test_second test_shot test_site test_site_build test_site_landing test_site_sections test_slots test_suite_hygiene test_sync test_tidy test_trust test_ui test_verbs_nopipe test_verifier && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 176 tests across 6 files. [28.66s] [ran] [tree ba56cc0b68f0] [world 2f1906870a] (2026-11-07T06:37:11Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_slots test_night test_fmshot` → exit 0 · Ran 102 tests in 44.3s (100 jobs, 16 at a time; slowest: Diff.test_in_a_browser_a_font_that_fails_to_load_is_caught 29s, InABrowser.test_an_animated_page_gets_a_poster_and_frozen_holds_it_still 24s, N [ran] [tree 5cac15fd21cd] [world 2f1906870a] (2026-11-07T06:42:09Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 4da6d34e8e67] (2026-11-07T15:35:54Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 0aed184308f4] (2026-11-07T16:59:03Z)
- (ac 1) `python3 plugin/tests/run.py test_slots test_design_works` → exit 0 · Ran 44 tests in 9.0s (30 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 9s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail [ran] [tree 0aed184308f4] [world 2f1906870a] (2026-11-07T16:59:24Z)
- (ac 2) `python3 plugin/tests/run.py test_perf_bench` → exit 0 · Ran 2 tests in 6.4s (2 jobs, 16 at a time; slowest: Bench.test_the_browser_abab_records_both_arms_per_run_and_a_verdict 6s, Bench.test_a_quick_bench_writes_one_row_with_every_number 3s) / OK [ran] [tree 0aed184308f4] [world 2f1906870a] (2026-11-07T16:59:24Z)
- (audit operator) `lane review before merge, review findings fixed in a further round; self audit after the merge` → night generator jobs (moons grow, funnel) run at nice 19 and other night jobs at nice 10 at most, set per child by preexec_fn so the night runner keeps its own priority; page tests share one Chromium per test process with a fresh browser context per test, killed at exit (atexit) and by Chromium itself when its DevTools pipe closes after a kill -9; a crashed or hung browser is replaced once per lease, then the test fails by name [tree 0aed184308f4] (2026-11-07T16:59:24Z)
- (audit maintainer) `lane review before merge, review findings fixed in a further round; self audit after the merge` → shot.Lease proxies the Browser through __getattr__ and refuses a second live lease (one session id, one handler table), so a test that forgets close() fails loudly instead of trampling the next; priority() explains why not SCHED_IDLE (generators hold the project lock per row); perf_bench and test_perf_bench keep the ABAB launch-CPU number reproducible [tree 0aed184308f4] (2026-11-07T16:59:24Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 0aed184308f4] (2026-11-07T16:59:24Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 0aed184308f4] (2026-11-07T16:59:24Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 0aed184308f4] (2026-11-07T16:59:24Z)
## Log
- 2026-11-06T02:55:22Z created
- 2026-11-06T03:07:05Z set depends_on=['T-3297', 'T-3270'], scope=['plugin/tests/run.py', 'plugin/tests/perf_bench.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/shot.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_pass_cache.py', 'plugin/tests/test_slots.py', 'plugin/tests/test_design_works.py', 'research/perf/', 'CHANGELOG.md']
- 2026-11-06T03:08:11Z plan review (sampo second plan) folded in: opt-in per invocation, content-addressed key incl. data files and run.py, atomic per-key files, browser fresh context + relaunch, GPU-layer rule for thread caps, bench 3x per arm with a 10% bar
- 2026-11-07T05:50:54Z focused
- 2026-11-07T05:50:57Z step 1 superseded by T-3593 (coverage selection)
- 2026-11-07T05:51:59Z set scope=['plugin/tests/run.py', 'plugin/tests/perf_bench.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/shot.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_pass_cache.py', 'plugin/tests/test_slots.py', 'plugin/tests/test_design_works.py', 'research/perf/', 'CHANGELOG.md', 'plugin/tests/test_fmshot.py', 'plugin/tests/test_live_page.py']
- 2026-11-07T05:54:00Z set scope=['plugin/tests/run.py', 'plugin/tests/perf_bench.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/shot.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_pass_cache.py', 'plugin/tests/test_slots.py', 'plugin/tests/test_design_works.py', 'research/perf/', 'CHANGELOG.md', 'plugin/tests/test_fmshot.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_perf_bench.py']
- 2026-11-07T05:58:04Z (c) model thread caps not built: Sampo launches no llama-server (models.py only runs profile argv), and no Ollama num_thread timing can be shown on this loaded host
- 2026-11-07T08:59:49Z criterion 5 removed: a changed helper module, fixture file or run.py makes a cached class run again; a run without --pass-cache (ship, post-merge, full check) never reads the cache, even with an env flag set — verify with `python3 plugin/tests/run.py test_pass_cache`
- 2026-11-07T08:59:50Z criterion 3 removed: llama-server and Ollama models fully on the GPU run with their CPU threads capped (measured: 200% CPU before) — verify with `python3 plugin/tests/run.py test_slots`
- 2026-11-07T08:59:50Z criterion 1 removed: an unchanged test class is not re-run by check --affected or evidence runs across worktrees, while ship and post-merge gates always run in full — verify with `python3 plugin/tests/run.py test_pass_cache`
- 2026-11-07T08:59:50Z criterion 1 text: works and page tests share one browser per run; moons, cards and night run SCHED_IDLE by default → works and page tests share one browser per run; night generator jobs (moons grow, moons funnel) run at nice 19, other night jobs at nice 10 at most
- 2026-11-07T08:59:50Z scope: the pass-cache criteria (old 1 and 5) moved to T-3502/T-3593, both landed or landing; the model thread-cap criterion (old 3) moved to T-3632; SCHED_IDLE replaced by nice 19 after review (lock holders)
- 2026-11-07T09:44:19Z merged worktree-agent-ab186e81e036755bf in merge train
- 2026-11-07T09:57:48Z not reverted: test_board_verbs.BoardVerbs already fail on 2f73cccf3's first parent
- 2026-11-07T15:35:54Z set scope=['plugin/tests/run.py', 'plugin/tests/perf_bench.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/shot.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_pass_cache.py', 'plugin/tests/test_slots.py', 'plugin/tests/test_design_works.py', 'research/perf/', 'CHANGELOG.md', 'plugin/tests/test_fmshot.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_perf_bench.py', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/tests/test_site.py', 'plugin/tests/test_site_build.py', 'plugin/tests/test_site_landing.py', 'plugin/tests/test_site_sections.py', 'research/perf/bench.jsonl']
- 2026-11-07T15:35:54Z scope: widened at merge to the reviewed lane's own diff (2f73cccf3), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T16:59:32Z done
- 2026-11-08T17:52:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab186e81e036755bf
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The pass-cache key (import closure + test file hashes) omits non-import inputs: fixtures, data files, config, env vars, plugin/tests/run.py itself, Python version, installed deps, and dynamically loaded modules (importlib, subprocess-spawned scripts, files read at runtime). A stale pass could…
- HIGH: Criterion 1 says "across worktrees" but nothing in the plan says where the cache lives or how it's shared safely. Concurrent lanes (~20) writing one store risks corrupt or racy entries, and a pass cached from a lane with uncommitted or different state could be served to another. — Specify a c…
- HIGH: "Ship and post-merge gates always run in full" is enforced only by an env flag that check --affected and evidence set. If the flag leaks (inherited env, a wrapper), or a gate forgets to clear it, the cache bypasses gates silently. The safe default is inverted. — Make caching opt-in per invoca…
- MEDIUM: Several criteria can't prove the request. "Unchanged class not re-run" has no stated negative case (changed helper → rerun), and the thread-cap criterion verifies via test_slots, but the claim is about measured CPU on real GPU-resident models, which a unit test can't show. SCHED_IDLE and sh…
- MEDIUM: Shared browser per run introduces test isolation risks (cookies, storage, crashed page poisoning later tests, parallel pages in one process) and no fallback is described. Also the thread cap has no rule for deciding "fully on GPU" and could slow models that partially offload. — Use a fresh …
- LOW: Bench risk: with the CPU limit lifted, ABAB "comparable machine state" is hard at load up to 250, and "keep only what won" with no threshold or sample count invites noise-driven decisions. Steps also give no rollback beyond that. — Define N repetitions, a win threshold, and report variance; la…
Verdict: revise — the cache-safety gaps (key completeness, concurrent shared store, opt-out gate enforcement) could produce false greens, so fix those before implementation.
## Dissent
- [x] HIGH: The pass-cache key (import closure + test file hashes) omits non-import inputs: fixtures, data files, config, env vars, plugin/tests/run.py itself, Python version, installed deps, and dynamically loaded modules (importlib, subprocess-spawned scripts, files read at runtime). A stale pass could… — answered: rejected: pass cache superseded by T-3593 coverage selection
- [x] HIGH: Criterion 1 says "across worktrees" but nothing in the plan says where the cache lives or how it's shared safely. Concurrent lanes (~20) writing one store risks corrupt or racy entries, and a pass cached from a lane with uncommitted or different state could be served to another. — Specify a c… — answered: rejected: pass cache superseded by T-3593 coverage selection
- [x] HIGH: "Ship and post-merge gates always run in full" is enforced only by an env flag that check --affected and evidence set. If the flag leaks (inherited env, a wrapper), or a gate forgets to clear it, the cache bypasses gates silently. The safe default is inverted. — Make caching opt-in per invoca… — answered: rejected: pass cache superseded by T-3593 coverage selection
- [x] MEDIUM: Several criteria can't prove the request. "Unchanged class not re-run" has no stated negative case (changed helper → rerun), and the thread-cap criterion verifies via test_slots, but the claim is about measured CPU on real GPU-resident models, which a unit test can't show. SCHED_IDLE and sh… — answered: adopted: negative cases and a measured bench in the tests
- [x] MEDIUM: Shared browser per run introduces test isolation risks (cookies, storage, crashed page poisoning later tests, parallel pages in one process) and no fallback is described. Also the thread cap has no rule for deciding "fully on GPU" and could slow models that partially offload. — Use a fresh … — answered: adopted: fresh context per test, relaunch on crash
- [x] LOW: Bench risk: with the CPU limit lifted, ABAB "comparable machine state" is hard at load up to 250, and "keep only what won" with no threshold or sample count invites noise-driven decisions. Steps also give no rollback beyond that. — Define N repetitions, a win threshold, and report variance; la… — answered: adopted: 3 runs per arm ABAB, 10% bar
- [x] rival reading: Likeliest: a four-part performance change in the foreman plugin runtime (`plugin/lib/*`, likely `fmcore.py`/`fmcli.py`), plus a before/after benchmark. The parts are (1) a pass cache so iteration runs skip re-running unchanged passes, (2) one browser instance per run instead of shared or per-step, … — answered: rejected: scope files in the brief name the code
- [x] rival reading: "Iteration runs" could mean the e2e/replay loop (`fm replay`, `plugin/tests/e2e/roundtrip.py`) rather than user-facing runs. In that case the cache lives in test or replay harness code, not the product path. — answered: rejected: scope files in the brief name the code
- [x] rival reading: The "browser" could be the `mods/foreman-ui` or `plugin/web/live` Playwright/headless harness. "One per run" is then a lifecycle fix (launch once, reuse across pages, close in teardown), not a feature. — answered: rejected: scope files in the brief name the code
- [x] rival reading: The bench could mean extending `plugin/tests/bench_hooks.py --runs 20` (hook latency) or a new script under `bench/`. The request says "before/after", so it may need a stored baseline artifact rather than just a script. — answered: rejected: bench goes in research/perf per the brief
- [x] rival approach: Add all four in place. Add a content-hash-keyed pass cache (inputs plus pass version, on-disk under the run/state dir) wrapped around the pass entry point. Add a browser context manager owned by the run object. Wrap generator spawns in `subprocess.Popen(preexec_fn=lambda: os.sched_setscheduler(0, o… — answered: adopted: in place, per mechanism
- [x] rival approach: Gate each change behind an env flag or config key (`FM_PASS_CACHE=0`, etc.). The bench then measures before/after on one checkout by toggling flags, with no need to check out an old commit. Defaults flip on once the numbers justify it. — answered: rejected: env opt-out only where cheap
- [x] rival approach: Land as four separate commits, one per mechanism, with the bench harness first. Capture the baseline on the pre-change tree into `bench/` and rerun after each commit, so each gain is attributable. — answered: rejected: one commit for steps 2 and 3
- [x] rival approach: Alternative for the cache: reuse an existing memoization or artifact store if `fmcore.py` already has one, rather than adding a new layer. Check first. — answered: rejected: cache dropped, superseded
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a four-part performance change in the foreman plugin runtime (`plugin/lib/*`, likely `fmcore.py`/`fmcli.py`), plus a before/after benchmark. The parts are (1) a pass cache so iteration runs skip re-running unchanged passes, (2) one browser instance per run instead of shared or per-step, …
- "Iteration runs" could mean the e2e/replay loop (`fm replay`, `plugin/tests/e2e/roundtrip.py`) rather than user-facing runs. In that case the cache lives in test or replay harness code, not the product path.
- The "browser" could be the `mods/foreman-ui` or `plugin/web/live` Playwright/headless harness. "One per run" is then a lifecycle fix (launch once, reuse across pages, close in teardown), not a feature.
- The bench could mean extending `plugin/tests/bench_hooks.py --runs 20` (hook latency) or a new script under `bench/`. The request says "before/after", so it may need a stored baseline artifact rather than just a script.
Approaches:
- Add all four in place. Add a content-hash-keyed pass cache (inputs plus pass version, on-disk under the run/state dir) wrapped around the pass entry point. Add a browser context manager owned by the run object. Wrap generator spawns in `subprocess.Popen(preexec_fn=lambda: os.sched_setscheduler(0, o…
- Gate each change behind an env flag or config key (`FM_PASS_CACHE=0`, etc.). The bench then measures before/after on one checkout by toggling flags, with no need to check out an old commit. Defaults flip on once the numbers justify it.
- Land as four separate commits, one per mechanism, with the bench harness first. Capture the baseline on the pre-change tree into `bench/` and rerun after each commit, so each gain is attributable.
- Alternative for the cache: reuse an existing memoization or artifact store if `fmcore.py` already has one, rather than adding a new layer. Check first.
Failure modes:
- Pass cache key misses an input (config, tool version, upstream pass output, env), so stale results are served on iteration runs. Cached output also could mask real regressions in `fm doctor`/`fm replay`, so the cache needs invalidation on pass-code change and a bypass for gate runs.
- Browser reuse leaks state between runs (cookies, storage, a crashed page) or leaves orphan processes when a run aborts. Teardown must run on exception and signal paths, and the hooks in `fmhooks.py` must not spawn their own browser.
- `SCHED_IDLE` is Linux-only and `os.sched_setscheduler` doesn't exist on macOS (the repo also has desktop/Mac users). Unguarded, it raises `AttributeError`. Under load, idle-class generators can also starve and make wall-clock time worse, so the bench must measure under contention as well as idle. U…
- Thread caps set after the model library is imported are ignored, or they cap too low and slow the model step. The bench then reports noise, not gain, if it runs few iterations or doesn't clear the cache between "before" and "after" (warm cache shows a false win). `--runs 20` hook latency also doesn…
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- T-3487 [FEATURE M, done, 1 steps] T-3483 part 4: the GPU never idles: local-model rounds run beside sampo moons grow --keep (their own lock and a deadline instead of the…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar finished tasks took 1–4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_audit.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test_budget.py, plugin/tests/test_clean…
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/models.py, plugin/lib/sampo/night.py, plugin/tests/perf_bench.py, plugin/tests/run.py, plugin/tests/test_slots.py, research/perf/bench.jsonl; re-ground the plan against them before editing
## Measurements
browser CPU for 20 pages 3.90 -> 1.21 CPU-s (median of 3 per arm, ABAB, process-group CPU), 69% less; 7 page-test launch sites moved to the shared browser
## Lessons
- Check what already exists before building a per-run fix (works.py already shared its browser; the waste was one launch per page test), and never put a lock holder on SCHED_IDLE: on a saturated machine it stalls every waiter.
## Files touched
- plugin/tests/test_fmshot.py
- plugin/tests/test_slots.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/shot.py
- plugin/tests/test_live_page.py
- plugin/tests/test_perf_bench.py
- plugin/tests/perf_bench.py
- research/perf/bench.jsonl
- plugin/tests/test_critique.py
- plugin/tests/test_site.py
- plugin/tests/test_site_build.py
- plugin/tests/test_site_landing.py
- plugin/tests/test_site_sections.py
- CHANGELOG.md
- plugin/lib/sampo/models.py
- plugin/tests/run.py
