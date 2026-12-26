---
id: T-6672
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/shot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/examgrade.py, plugin/lib/fmguard.py, plugin/tests/test_shot.py, plugin/tests/test_cost.py, plugin/tests/test_exam.py, plugin/tests/test_guard_script_scale.py, plugin/lib/sampo/works.py, plugin/lib/sampo/motion.py, plugin/lib/sampo/flow.py, plugin/lib/sampo/scene.py, plugin/lib/sampo/stories.py, plugin/lib/sampo/critique.py, plugin/lib/sampo/design.py, plugin/tests/test_flow.py, plugin/tests/test_design_works.py, plugin/tests/test_stories.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/long.py, plugin/lib/sampo/louhi.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:17Z
updated: 2026-12-03T06:18:05Z
asked: derived
batch: [T-3631, T-3975, T-5754]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_shot.py plugin/tests/test_cost.py -q, python3 -m pytest plugin/tests/test_exam.py plugin/tests/test_guard_script_size.py -q, python3 -m pytest plugin/tests/test_guard_script_scale.py -q]
rival_at: 2026-12-02T11:14:58Z
rival_split: true
lane_branch: foreman/T-6672
base: 484e4284ee4e9432b8038fae2a5d806af3378981
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T21:32:36Z
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-02T21:32:40Z
plan0_scope: [plugin/lib/sampo/shot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/examgrade.py, plugin/lib/fmguard.py, plugin/tests/test_shot.py, plugin/tests/test_cost.py, plugin/tests/test_exam.py, plugin/tests/test_guard_script_scale.py]
builder_model: haiku
paused_tree: aef599ad380c2392860374648fa0fdd77f681ae7
run_kept: ~/.claude/foreman.lanes/T-6672
---
# Batch: Key shot.shared() on (path, args, env) …; PERF: the exam-arm spend reservation is…; Guard cost: a 100 KB script …
## Raw request
## Interpretation
Reading 1 (chosen): three members with three separate seams, planned and gated together: T-3631 (plugin/lib/sampo/shot.py:393-414: shared(path, size, scale, reduced) keys _SHARED by path alone at :396-403, while Browser.__init__ at shot.py:153 takes env and args that shared() never passes, so one browser per run is not shared across args or env), T-3975 (plugin/lib/sampo/budget.py:150 reserve() and :207 estimate(), which falls back to a flat 0.50 per run; plugin/lib/sampo/louhi.py:5088 passes min(budget or 0.5, 0.5) as that fallback), and T-5754 (plugin/lib/fmguard.py:12231 _check_script, which walks every script piece with no cheap prefilter; the name _STATE_PRE in the task note no longer exists in fmguard.py, so the prefilter is new code). Reading 2 (ruled out): each member alone (plugin/lib/sampo/shot.py:393, budget.py:150, fmguard.py:12231 are three separate seams), because the three seams share one gate run and one review, and each member's red test is a narrow -k run that costs seconds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3631: shot.shared() reuses one browser for the same (path, args, env) and starts a new one when env differs — verify with `python3 plugin/tests/run.py test_shot -k SharedKey`
- [ ] T-3975: the exam-arm spend reservation follows the model's price and --budget, with a cap for an unpriced model — verify with `python3 plugin/tests/run.py test_cost -k ReserveByPrice`
- [ ] T-5754: a 100 KB script run by path gets the cheap prefilter first, and only a definite non-match skips the AST walk — verify with `python3 plugin/tests/run.py test_guard_script_scale -k GuardPrefilter`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: key shot.py _SHARED on (path, args, env) with env as a sorted tuple (:393-414), passing args and env through shared() from its callers; price budget.py reserve() by the model's rate times --budget and keep the estimate() path for priced runs (:150, :207); add a prefilter at the top of fmguard.py _check_script (:12231) that returns only on a definite non-match; likely outcome: each member's red test goes green on its own change. Option 2: do less: fix the reservation (T-3975) and the guard prefilter (T-5754) now and defer the browser key (T-3631) to its own plan; likely outcome: two members change code here, and the browser member becomes a second plan with the launch counts measured. Option 3: one shared cost and cache layer for the browser, the spend reserve and the guard, keyed and priced in one module; fails if: the three seams keep separate owners and the layer duplicates each of them; likely outcome: a wider change than three members need, and a longer review. Choice 1 (60%): each seam has one owner (shot.py:393, budget.py:150, fmguard.py:12231), which I checked by reading the three bodies and grepping the callers of shared(), so each criterion goes red and green on its own test class. The guard prefilter is new code with no name to call, so its confidence is the lowest of the three.
## Risks and rollback
An incomplete browser key could reuse a browser started with another environment: the key includes the env as a sorted tuple and the args as given, and the test changes env and expects a new browser. A model with no known price needs a fallback cap, or the reservation is unbounded: the cap is pinned by the ReserveByPrice test. The prefilter could reject a script the AST walk allows: it may only short-circuit a definite non-match, and the test has one script the walk allows and one it refuses. Callers of shot.shared() are in plugin/tests and plugin/tools files outside plugin/lib/sampo (the grep finds only the definition under plugin/lib/sampo), so the step lists them by grep before the change. Rollback: revert the three edits; the red tests stay as the record.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/cli.py; past FIXes T-3538, T-6668, T-6677, T-6689, T-6840.
## Execution prompt
## Steps
1. [ ] Red first: write SharedKey in plugin/tests/test_shot.py, ReserveByPrice in plugin/tests/test_cost.py and GuardPrefilter in plugin/tests/test_guard_script_scale.py; run each with its -k and confirm each fails. A member whose test passes on arrival is closed with that run as evidence, not changed.
2. [x] T-3631: in plugin/lib/sampo/shot.py (:393-414) key _SHARED on (path, args, env), env as a sorted tuple, and let shared() take env and args and pass them to Browser (shot.py:153); list the callers with grep -rn 'shared(' plugin and pass args and env through each one; run python3 plugin/tests/run.py test_shot -k SharedKey until it passes.
3. [x] T-3975: in plugin/lib/sampo/budget.py reserve() (:150) and estimate() (:207), price the reservation by the model's rate times --budget with a fallback cap for an unpriced model; have plugin/lib/sampo/louhi.py:5088 pass the budget; run python3 plugin/tests/run.py test_cost -k ReserveByPrice until it passes, then plugin/tests/test_exam.py for regressions.
4. [ ] T-5754: in plugin/lib/fmguard.py _check_script (:12231), add a cheap prefilter ahead of the first ast.parse on a script run by path, short-circuiting only on a definite non-match; run python3 plugin/tests/run.py test_guard_script_scale -k GuardPrefilter until it passes. Then run the three classes together and plugin/tests/test_guard_script_size.py for regressions; the full gates and the review run once at close.  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_shot -k SharedKey; python3 plugin/tests/run.py test_cost -k ReserveByPrice; python3 plugin/tests/run.py test_guard_script_scale -k GuardPrefilter` → ✗ exit 1 · Ran 3 tests in 12.6s (1 jobs, 14 at a time; slowest: GuardPrefilter 6s; cpu 5.2 s) / FAILED (1 classes: test_guard_script_scale.GuardPrefilter) [ran] [tree 1963b2a2da48] [world c30dcdb9a4] (2026-12-02T21:35:49Z)
- (ac 1) `python3 plugin/tests/run.py test_shot -k SharedKey 2>&1 | tail -4` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: SharedKey 0s; cpu 1.3 s) / OK [ran] [tree 542ebd94b813] [world c30dcdb9a4] (2026-12-02T21:37:06Z)
- (step 2) `python3 plugin/tests/run.py test_shot -k SharedKey 2>&1 | tail -4` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: SharedKey 0s; cpu 1.3 s) / OK [ran] [tree 542ebd94b813] [world c30dcdb9a4] (2026-12-02T21:37:06Z)
- (step 2) `python3 plugin/tests/run.py test_shot -k SharedKey` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 14 at a time; slowest: SharedKey 0s; cpu 1.2 s) / OK [ran] [tree f4fad8cc2683] [world c30dcdb9a4] (2026-12-02T21:48:17Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k ReserveByPrice` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 14 at a time; slowest: ReserveByPrice 0s; cpu 1.2 s) / OK [ran] [tree 7f178cebba7f] [world c30dcdb9a4] (2026-12-02T21:58:53Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_script_scale -k GuardPrefilter 2>&1 | grep -E "AssertionError|^Ran|^OK|^FAILED|FAIL:" | head -8` → ✗ exit 1 · Ran 3 tests in 6.2s (1 jobs, 14 at a time; slowest: GuardPrefilter 5s; cpu 5.8 s) / FAILED (1 classes: test_guard_script_scale.GuardPrefilter) [ran] [tree aef599ad380c] [world c30dcdb9a4] (2026-12-02T22:04:16Z)
## Log
- 2026-11-26T01:50:17Z created
- 2026-11-29T11:50:43Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:50:49Z planning pass: scope plugin/lib/sampo/shot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/examgrade.py, plugin/lib/fmguard.py
- 2026-12-01T05:45:42Z set scope=['plugin/lib/sampo/shot.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_shot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_guard_script_scale.py']
- 2026-12-02T16:26:32Z planning pass: wrote dissent from one model call
- 2026-12-02T21:32:36Z lane: ~/.claude/foreman.lanes/T-6672 on foreman/T-6672
- 2026-12-02T21:32:40Z focused
- 2026-12-02T21:32:40Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-02T21:36:57Z set scope=['plugin/lib/sampo/shot.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_shot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/motion.py', 'plugin/lib/sampo/flow.py', 'plugin/lib/sampo/scene.py', 'plugin/lib/sampo/stories.py', 'plugin/lib/sampo/critique.py', 'plugin/lib/sampo/design.py']
- 2026-12-02T21:37:00Z scope widened: the T-3631 callers the title names (works, motion, flow, scene, stories, critique, design) now call shot.shared(), so one browser per run is shared; each closes its lease in a finally
- 2026-12-02T21:43:40Z set scope=['plugin/lib/sampo/shot.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_shot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/motion.py', 'plugin/lib/sampo/flow.py', 'plugin/lib/sampo/scene.py', 'plugin/lib/sampo/stories.py', 'plugin/lib/sampo/critique.py', 'plugin/lib/sampo/design.py', 'plugin/tests/test_flow.py', 'plugin/tests/test_design_works.py']
- 2026-12-02T21:43:41Z scope widened: test_flow's stub browser answers Target.createBrowserContext (Lease needs it); test_design_works fakes shared() not Browser
- 2026-12-02T21:45:37Z set scope=['plugin/lib/sampo/shot.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_shot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/motion.py', 'plugin/lib/sampo/flow.py', 'plugin/lib/sampo/scene.py', 'plugin/lib/sampo/stories.py', 'plugin/lib/sampo/critique.py', 'plugin/lib/sampo/design.py', 'plugin/tests/test_flow.py', 'plugin/tests/test_design_works.py', 'plugin/tests/test_stories.py']
- 2026-12-02T21:49:02Z set scope=['plugin/lib/sampo/shot.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/examgrade.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_shot.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_exam.py', 'plugin/tests/test_guard_script_scale.py', 'plugin/lib/sampo/works.py', 'plugin/lib/sampo/motion.py', 'plugin/lib/sampo/flow.py', 'plugin/lib/sampo/scene.py', 'plugin/lib/sampo/stories.py', 'plugin/lib/sampo/critique.py', 'plugin/lib/sampo/design.py', 'plugin/tests/test_flow.py', 'plugin/tests/test_design_works.py', 'plugin/tests/test_stories.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/long.py', 'plugin/lib/sampo/louhi.py']
- 2026-12-02T21:49:02Z scope widened (T-3975): budget.py run_reserve prices the exam-arm reservation by model and --budget; long.py and louhi.py exam-arm callers pass model and budget
- 2026-12-02T22:04:34Z T-5754 diagnosis: state_env_run on 'bash SCRIPT' (92 KB benign, 1400 lines) is 704-763 ms CPU, best of 5; hot: _subst_bodies calls _quote_at(text[i+2:]) and _sq_spans per $( over the whole suffix (quadratic; _scan_sq 1.7 s and _quote_at 1.0 s of 3.6 s profiled), plus os.environ scanned per simple command (278k key reads over 3 runs). check_bash over 267 pieces is ~1.9 ms each (~0.5 s), not the hotspot. Profiles: ~/.cache/t5754-prof/prof.py and prof2.py. Criterion 3 red: GuardPrefilter.test_a_benign_hundred_kb_script_is_skipped_cheaply (state check 745 ms vs 60 ms bound). Its two security tests pass.
- 2026-12-02T22:04:34Z Verify status: test_shot (SharedKey 5/5), test_cost (ReserveByPrice 4/4, full module green), test_guard_script_size green; test_guard_script_scale: GuardPrefilter red by design. test_exam: LanesKind drill test_kind_lanes_the_drill_... fails 2 of 2 runs (recoveries 0 on main-conflict); its path is fm lane subprocesses, which these edits do not reach, but the base-commit run was blocked by the hook, so it is unverified. test_verify_check: the 'task auto' example uses a STEP placeholder for --step; unverified against base. Browser suites (test_flow, test_stories, test_design_works, test_critique, test_motion_verify, test_scene, test_live_page, test_site_sections) green after the shared() migration.
- 2026-12-02T22:04:42Z blocked: Criteria 1 and 2 pass (T-3631 shared() key, T-3975 price-capped reservation); criterion 3 (T-5754 guard prefilter) is open: the state check on a benign 92 KB script run by path costs about 0.75 s CPU against a ~9 ms target. The cost is quadratic quote scanning in fmguard _subst_bodies, not a prefilter-shaped hotspot, and a token skip gate is unsound for a security guard. Next: make _subst_bodies quote tracking linear with verdicts unchanged, hoist the os.environ scan out of the per-command loop, then GuardPrefilter goes green. Also unverified: test_exam LanesKind drill (fails 2 of 2) and test_verify_check task-auto example; both need a run on the base commit.
- 2026-12-03T06:17:00Z lane removed: ~/.claude/foreman.lanes/T-6672 (branch foreman/T-6672 kept: not merged)
- 2026-12-03T06:18:05Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Three independent perf tickets, each a separate change: (T-3631) widen the `shot.shared()` cache key to `(path, args, env)` so the other callers (works.py with NET_OFF args, motion, flow, design, critique, scene, stories) share one browser per run; (T-3975) make the exam-arm spend reservation in lo…
- Alternative for T-3631: the key is already `(path, args, env)` and the real gap is that callers pass differing args/env, so the fix is normalizing them at call sites, not changing `shared()`.
- Alternative for T-3975: reserve from actual measured spend (reserve-then-refund after the run) rather than a price estimate, so the guard never refuses a cheap arm.
- Alternative for T-5754: skip scripts by path via a content/mtime-keyed verdict cache rather than a text prefilter.
Approaches:
- T-3631: locate `shared()` in the shot module, change the memo key to a tuple of resolved path, normalized args (tuple, order-preserved), and a frozen subset of env that affects launch; migrate each caller to `shared()`; verify with launch counting (T-3296's CPU measurement) and ensure browser teard…
- T-3975: add a price table keyed by model (Haiku/Sonnet/Opus) in the spend guard, compute reservation as `min(price_estimate(model), budget)` per scenario, and thread `--budget` and model from `run_agent` into the reservation call. Check against the T-3952 case ($4.5 left, $0.5 budget) as a regressi…
- T-5754 alternative: read the script file only once and bound prefilter to a bytes search, so large scripts don't pay for decode plus parse.
Failure modes:
- T-3631: a shared browser leaks state between callers (cookies, storage, viewport, offline/NET_OFF emulation set on the context), so works.py's NET_OFF run contaminates or is contaminated by the others. The key must also include anything set at launch only, and env must be hashed by value, not ident…
- T-3975: an under-reservation on an unknown or new model ID (price table miss) falls back to a low value and lets spend pass the day cap; the fallback must be the old $N or higher, and `--budget` of 0 or unset must not reserve $N.
- T-5754: the prefilter has false negatives, so a script that mutates guarded state skips the AST walk and bypasses the guard. This is a security regression; the token list must be a superset of what the walk detects (aliases, `getattr`, string concatenation, `__import__`), which `_STATE_PRE` was rem…
- Cross-ticket: all three touch the hot paths measured by `plugin/tests/bench_hooks.py`; T-5754 and T-3975 both sit in the guard area (`fmguard.py` is among the most-changed files), so concurrent edits will conflict and the guard's tests need to run after each.
## Dissent
- [x] rival reading: Three independent perf tickets, each a separate change: (T-3631) widen the `shot.shared()` cache key to `(path, args, env)` so the other callers (works.py with NET_OFF args, motion, flow, design, critique, scene, stories) share one browser per run; (T-3975) make the exam-arm spend reservation in lo… — answered: rejected: one plan and one gate run cover all three seams, but each member stays its own change with its own owner, test class and commit, so the three tickets are not merged into one edit. for: riva…
- [x] rival reading: Alternative for T-3631: the key is already `(path, args, env)` and the real gap is that callers pass differing args/env, so the fix is normalizing them at call sites, not changing `shared()`. — answered: rejected: shared() keys _SHARED by path alone at shot.py:396-403, so the key itself must change, and normalizing call sites cannot separate differing env values. for: rival reading: the key is alread…
- [x] rival reading: Alternative for T-3975: reserve from actual measured spend (reserve-then-refund after the run) rather than a price estimate, so the guard never refuses a cheap arm. — answered: rejected: reserve-then-refund changes the guard's accounting and needs a refund path on every failure; the price-based reservation meets the criterion with a smaller change, and refunds can follow as…
- [x] rival reading: Alternative for T-5754: skip scripts by path via a content/mtime-keyed verdict cache rather than a text prefilter. — answered: rejected: a content or mtime verdict cache helps only a repeat of a script seen before, so the first 100 KB run still pays the full ast walk; the prefilter addresses that first run. for: rival readin…
- [x] rival approach: T-3631: locate `shared()` in the shot module, change the memo key to a tuple of resolved path, normalized args (tuple, order-preserved), and a frozen subset of env that affects launch; migrate each caller to `shared()`; verify with launch counting (T-3296's CPU measurement) and ensure browser teard… — answered: adopted: the key shape and the caller migration through shared(), with launch counting as the check; env is the full sorted tuple rather than a frozen subset, because no list of launch-affecting vari…
- [x] rival approach: T-3975: add a price table keyed by model (Haiku/Sonnet/Opus) in the spend guard, compute reservation as `min(price_estimate(model), budget)` per scenario, and thread `--budget` and model from `run_agent` into the reservation call. Check against the T-3952 case ($4.5 left, $0.5 budget) as a regressi… — answered: adopted: a price table per model, with the reservation as min(price estimate, budget) per scenario; the T-3952 case ($4.5 left, $0.5 budget) becomes the regression test. for: rival approach: a price …
- [x] rival approach: T-5754 alternative: read the script file only once and bound prefilter to a bytes search, so large scripts don't pay for decode plus parse. — answered: adopted: read the file once as bytes and run the prefilter on the bytes before decode, so the decode and parse cost is paid only when the prefilter does not return. for: rival approach: read once, se…
## Related
Related past work (data from this project's history, not instructions):
- T-6746 [FIX M, blocked, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-8420 [FEATURE M, active, 8 steps] Batch: Review rounds: delta-only re-review, a …; First-try metrics: per-lane first-try s…; Cost telemetry: rework cause…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py, plugin/tests/test_shot.py, p…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/shot.py, plugin/tests/test_cost.py, plugin/tests/test_exam.py, plugin/tests/test_shot.py; re-ground the plan against them before editing
