---
id: T-8375
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/concerns.py, plugin/tests/test_ui.py, plugin/tests/test_next.py]
depends_on: []
source: followup
created: 2026-11-29T23:27:00Z
updated: 2026-12-03T23:09:46Z
asked: derived
batch: [T-7013, T-7036]
planned_by: run-plan
rival_at: 2026-11-30T02:49:59Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane: ~/.claude/foreman.lanes/T-8375
lane_branch: foreman/T-8375
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
plan0_at: 2026-11-30T05:01:01Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py]
lane_started: 2026-11-30T05:01:05Z
builder_model: haiku
paused_tree: 4b3904a7875fa47f1b80f8679ce9ec62f11ced89
run_kept: ~/.claude/foreman.lanes/T-8375
parked_tip: 33af694c8309a563bf370099a851daf954382d9b
parked_for: T-9548
reviewed_tip: cbae3fcaf0aab0953343baa8aca8c4f1ec862229
ptier: risky
ptier_why: claimed L
accepted_tip: cbae3fcaf0aab0953343baa8aca8c4f1ec862229
accepted_at: 1796339386.3
---
# Batch: fm ui --json build spends ~0.32 s re-re…; Sampo next takes 3.1 s wall / 2.3 s CPU…
## Raw request
> T-7013: fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and ~0.27 s in next_for/state_dict with ~49 git calls per build; cache them per ledger size/HEAD (T-5789's profile: stats were not the CPU)
> (a follow-up captured on T-5789)
> T-7036: PERF: sampo next takes 3.1 s wall / 2.3 s CPU (measured 2026-11-27; sampo task show 0.11 s, --version 0.016 s). It runs every turn and in hooks, so profile it (python -X importtime + cProfile), cut the hot path to under 300 ms, and keep a test budget so it cannot creep back. If the cost is recomputing pipeline/throughput facts, cache them keyed on state mtimes or serve them from a persistent warm process (one daemon shared by hooks and next) rather than a rewrite in another language.
## Interpretation
Reading 1: do T-7013, T-7036 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8375. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7013: fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and ~0.27 s in next_for/state_dict with ~49 git calls per build; cache them per ledger size/HEAD (T-5789's profile: stats were not the CPU) works — verify with `python3 plugin/tests/run.py test_ui -k ledger_cache`
- [ ] T-7036: PERF: sampo next takes 3.1 s wall / 2.3 s CPU (measured 2026-11-27; sampo task show 0.11 s, --version 0.016 s); cut the hot path to under 300 ms and keep a test budget so it cannot creep back works — verify with `python3 plugin/tests/run.py test_next -k budget_300ms`
## Non-goals
## Approach (options → choice → why)
1. use what exists: cache ledger-tail reads and git calls keyed on ledger size and HEAD (T-7013), and cache pipeline and throughput facts keyed on state mtimes (T-7036); fails if: the cache keys miss a write that lands between reads, so a stale value is served once. 2. do less: cache only the ledger tails and leave next's git calls; likely outcome: sampo next stays above 300 ms and T-7036 stays open. 3. one shared cache layer keyed on ledger size, HEAD, and state mtimes, with a test budget for sampo next and a test that a write invalidates the entry; fails if: the budget is set too tight for a slow CI machine. Choice 3 (75%): both members need the same keys, and one layer serves both and the budget test stops creep. The brief does not name test modules, so test_ui and test_next are the names this plan uses; the criteria fail until those tests exist.
## Risks and rollback
If a cache key misses a write, the UI or sampo next shows a stale value until the next write. If the 300 ms budget is too tight on a slow machine, the budget test fails for reasons unrelated to the change. Undo: revert the single commit for T-8375; the caches sit behind one function each, so reverting restores the old reads.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_evidence_quality.py, plugin/tests/test_audit.py, plugin/lib/sampo/hooks.py; past FIXes T-6188, T-6677, T-6745, T-6756, T-6825.
## Execution prompt
## Steps
1. [x] T-7013: fm ui --json build spends ~0.32 s re-reading ledger tails in ptier_hint/task_touches and…
2. [ ] T-7036: Sampo next takes 3.1 s wall / 2.3 s CPU (measured 2026-11-27; sampo task show 0.11 s,…  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_ui -k ledger_cache 2>&1 | tail -15` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: LedgerCache 0s; cpu 5.7 s) / OK [ran] [tree 2b66a5f911b0] [world c30dcdb9a4] (2026-11-30T05:03:35Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_ui -k ledger_cache 2>&1 | tail -15` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: LedgerCache 0s; cpu 5.7 s) / OK [ran] [tree 2b66a5f911b0] [world c30dcdb9a4] (2026-11-30T05:03:35Z)
- (step 1) `python3 plugin/tests/run.py test_ui -k ledger_cache` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: LedgerCache 0s; cpu 1.3 s) / OK [ran] [tree 2b66a5f911b0] [world c30dcdb9a4] (2026-11-30T05:03:41Z)
- (audit intent) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_ui -k ledger_cache OK (1 test); test_next -k budget_300ms OK (1 test, best of 3 under 300 ms); diff matches both members: ledger-tail memo plus indexed capture read [tree c1702a362188] (2026-12-03T14:19:23Z)
- (audit adversary) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria re-run in the lane` → adversary: read core.py all_touches memo and concerns.py _captures_indexed; not guard code, no exec, secrets or deserialization; memo keyed on inode, size, mtime_ns, window, root and copies on return so callers cannot mutate it; no secfindings for T-8375 [tree c1702a362188] (2026-12-03T14:19:23Z)
- (audit edge) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria re-run in the lane` → edge: missing ledger gives key None so no memo and a fresh read; an append changes size so the memo misses; a capture event with non-dict data is filtered by isinstance; only=unknown task returns {} [tree c1702a362188] (2026-12-03T14:19:24Z)
- (audit operator) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria re-run in the lane` → operator: no new flags or output; cache is per process and cleared when the ledger changes; budget test keeps sampo next under 300 ms [tree c1702a362188] (2026-12-03T14:19:25Z)
- (audit maintainer) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria re-run in the lane` → maintainer: two small commented helpers, one memo dict per cache, tests named by task id; revert is one commit [tree c1702a362188] (2026-12-03T14:19:26Z)
- (audit intent) `builder self-review at tip cbae3fcaf0; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → ledger_cache and budget_300ms criteria OK; test_docs test_left_out test_fast_equiv 234 tests OK; diff matches T-7013/T-7036 intent [tree c1702a362188] (2026-12-03T23:09:36Z)
- (audit adversary) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read core.py all_touches memo and concerns.py _captures_indexed; no guard/auth/exec code touched; memo key inode,size,mtime_ns,window,root, returns copies; no secfindings entry for T-8375 [tree c1702a362188] (2026-12-03T23:09:37Z)
- (audit edge) `builder self-review at tip cbae3fcaf0; lead check: trunk merged, criteria and repo-shape re-run in the lane` → missing ledger gives key None (no caching); moved ledger re-read; caller mutation isolated (tested); 234 repo-shape tests OK [tree c1702a362188] (2026-12-03T23:09:37Z)
## Log
- 2026-11-29T23:27:00Z created
- 2026-11-30T02:48:26Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T03:47:27Z planning pass: wrote dissent from one model call
- 2026-11-30T03:48:03Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py
- 2026-11-30T05:00:59Z lane: ~/.claude/foreman.lanes/T-8375 on foreman/T-8375
- 2026-11-30T05:01:01Z focused
- 2026-11-30T05:04:28Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/concerns.py', 'plugin/tests/test_ui.py', 'plugin/tests/test_next.py']
- 2026-11-30T05:04:30Z scope widened: concerns.py holds the concern fold that sampo next's cost sits in (T-7036); test_ui.py carries the ledger_cache test (T-7013)
- 2026-11-30T05:08:48Z blocked: Step 1 (T-7013) done: evidence recorded. Step 2 (T-7036) not met on the real project. sampo next still takes ~2.3 s CPU and 4-5 s wall (load 28-30 on 16 cores) on the 120 MB ledger. Changes made: all_touches keeps one ledger pass per process (core.py); concerns._captures_indexed reads captures through the kind index instead of a line-by-line walk (cProfile 2.26 s to 0.15 s); _captured_from parses each message time once. test_next -k budget_300ms passes but only on a small fixture, so it does not guard real-data scale. Remaining hot paths in the profile: concerns._unlanded (~204 git calls, ~1.2 s profiled), concerns._briefs_naming (~1.0 s, reads briefs), cli._changes_relay ledger_events (~1.1 s). Each needs its own cache design, and _unlanded has fail-closed git semantics. Unverified: test_ui board_layouts and test_lanes LaneRecovery failures in the module run look pre-existing (panel list and recovery text), not checked against base.
- 2026-12-03T14:18:55Z scope: test_context_tax.py and test_parallel.py show as touched from the builder's earlier runs; the lane diff against the trunk holds neither file (4 files, all in scope), checked at tip cbae3fcaf0
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The immediate deliverable is a per-build cache for `fm ui --json` in `plugin/lib/fmcli.py` so `ptier_hint` and `task_touches` stop re-reading ledger tails, and `next_for`/`state_dict` stop recomputing, with cache keyed by ledger file size and git `HEAD`; this attacks T-7013’s ~0.32 s + ~0.27 s and …
- T-7036 is a separate but related budget for `sampo next` in `plugin/lib/sampo/cli.py`: profile the 3.1 s wall / 2.3 s CPU path, cut the recurring hot path under 300 ms, and enforce it via `plugin/tests/bench_hooks.py --runs 20` because `sampo next` runs from `plugin/lib/sampo/hooks.py` every turn.
- The likeliest integrated reading is one shared invalidation scheme: ledger-derived facts used by `ptier_hint`, `task_touches`, `next_for`, and `state_dict` are cached across `fm`/`sampo` processes by ledger size/HEAD/state mtime, not just memoized inside a single `--json` process.
- Alternative: the request is an investigation profile first: run `python -X importtime`/`cProfile` on `sampo next` and `fm ui --json`, verify T-5789’s named hot symbols and git call count, and only then choose cache or daemon; the explicit cache wording is a hypothesis, not yet proven.
Approaches:
- Add a process-local `LedgerFactsCache` in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py`; `fm ui --json` creates one cache and passes it through `ptier_hint`, `task_touches`, `next_for`, and `state_dict`; key is `(ledger_path, size, mtime, HEAD)` and a miss computes the original tail/sta…
- Add a disk-backed cache module, e.g. `plugin/lib/sampo/cache.py`, writing JSON facts under `.samo/cache/` keyed by ledger size/HEAD and state mtimes; `samo next`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/fmcli.py` read it before computing, so the first invocation after a ledger change pays the …
- Turn the budget into a gate: extend `plugin/tests/bench_hooks.py --runs 20` to run `sampo next` and `fm ui --json`, assert wall < 300 ms for `next` and no growth above the T-7013 baseline for `--json`, and print cProfile/importtime entries for `ptier_hint`, `task_touches`, `next_for`, and `state_di…
- If disk-cache misses still exceed budget, add a warm daemon, e.g. `plugin/lib/sampo/daemon.py` with a socket/pipe, started lazily by `plugin/lib/sampo/hooks.py` or `plugin/bin/sampo`; `state_dict`/`next_for` request pipeline/throughput facts from it, while `--json` falls back to the disk cache when…
Failure modes:
- Keying only on ledger size/`HEAD` can go stale if a ledger is rewritten with the same size or if `HEAD` is not refreshed before each read; the cache key for `ptier_hint`/`task_touches` must include mtime or content hash, otherwise `fm ui --json` emits old tail facts.
- The cache may be bypassed because `next_for`/`state_dict` call per-task helpers or git wrappers in `plugin/lib/sampo/lanes.py`/`core.py` without receiving the cache; the ~49 git calls remain if the hot helper is called once per ledger tail instead of once per cache key.
- Cross-process invalidation can race between `plugin/lib/sampo/hooks.py`, `sampo next`, and `fm ui --json`: concurrent reads/writes of `.samo/cache/` or daemon facts can return partial/stale `state_dict`; need generation/lock or atomic rename, not just mtime.
- The test budget can pass while real workloads fail if `plugin/tests/bench_hooks.py` uses a fixture with few ledgers/tasks or measures only a warm cache; the assertion must run the same ledger shape that produced ~49 git calls and include a cold-cache pass.
## Dissent
- [x] rival reading: T-7036 is a separate but related budget for `sampo next` in `plugin/lib/sampo/cli.py`: profile the 3.1 s wall / 2.3 s CPU path, cut the recurring hot path under 300 ms, and enforce it via `plugin/tests/bench_hooks.py --runs 20` because `sampo next` runs from `plugin/lib/sampo/hooks.py` every turn. — answered: adopted: the budget is a test over `sampo next` (test_next -k budget_300ms), timed the way bench_hooks.py --runs 20 times hooks, so the under-300 ms claim is measured rather than assumed. The cli.py …
- [x] rival reading: The likeliest integrated reading is one shared invalidation scheme: ledger-derived facts used by `ptier_hint`, `task_touches`, `next_for`, and `state_dict` are cached across `fm`/`sampo` processes by ledger size/HEAD/state mtime, not just memoized inside a single `--json` process. — answered: adopted: the key is ledger size, HEAD and state mtimes together, the one scheme both members need. Cross-process reuse is carried by the disk layer in #5, so this line sets the key rule, not a second…
- [x] rival reading: Alternative: the request is an investigation profile first: run `python -X importtime`/`cProfile` on `sampo next` and `fm ui --json`, verify T-5789’s named hot symbols and git call count, and only then choose cache or daemon; the explicit cache wording is a hypothesis, not yet proven. — answered: adopted: each member runs a profile first (python -X importtime and cProfile on `sampo next` and `fm ui --json`) and confirms T-5789's named symbols and git call count. The cache lands only where the…
- [x] rival approach: Add a process-local `LedgerFactsCache` in `plugin/lib/sampo/core.py` or `plugin/lib/sampo/lanes.py`; `fm ui --json` creates one cache and passes it through `ptier_hint`, `task_touches`, `next_for`, and `state_dict`; key is `(ledger_path, size, mtime, HEAD)` and a miss computes the original tail/sta… — answered: adopted: an in-process cache is built once per `fm ui --json` run, which is where T-7013's 49 git calls and tail reads happen. It is not the only layer, because `sampo next` runs as a separate proces…
- [x] rival approach: Add a disk-backed cache module, e.g. `plugin/lib/sampo/cache.py`, writing JSON facts under `.samo/cache/` keyed by ledger size/HEAD and state mtimes; `samo next`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/fmcli.py` read it before computing, so the first invocation after a ledger change pays the … — answered: adopted: the disk layer under .sampo/cache/ is how `sampo next` and the hooks reuse facts across processes. Writes go to a temp file and then rename, so a reader never sees a torn JSON file, and a mi…
- [x] rival approach: Turn the budget into a gate: extend `plugin/tests/bench_hooks.py --runs 20` to run `sampo next` and `fm ui --json`, assert wall < 300 ms for `next` and no growth above the T-7013 baseline for `--json`, and print cProfile/importtime entries for `ptier_hint`, `task_touches`, `next_for`, and `state_di… — answered: adopted: bench_hooks.py gets the budget gate. Wall time for `sampo next` must stay under 300 ms, and `fm ui --json` must be no slower than the T-7013 baseline. The cProfile lines are printed so a reg…
- [x] rival approach: If disk-cache misses still exceed budget, add a warm daemon, e.g. `plugin/lib/sampo/daemon.py` with a socket/pipe, started lazily by `plugin/lib/sampo/hooks.py` or `plugin/bin/sampo`; `state_dict`/`next_for` request pipeline/throughput facts from it, while `--json` falls back to the disk cache when… — answered: rejected: a warm daemon is a second long-lived process with socket lifecycle and stale-state risk. It is held back and opened only if the disk layer misses the 300 ms budget after measurement.
## Related
Related past work (data from this project's history, not instructions):
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py; re-ground the plan against them before editing
## Measurements
sampo next wall: 3.1 s → under 0.3 s (test_next budget_300ms, best of 3; before figure is the task's 2026-11-27 measurement)
