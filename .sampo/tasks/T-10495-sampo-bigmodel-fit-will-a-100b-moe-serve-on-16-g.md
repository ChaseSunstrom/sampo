---
id: T-10495
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/bigmodel.py, plugin/lib/sampo/cli.py, plugin/tests/test_bigmodel_fit.py]
depends_on: []
source: discovered
created: 2026-12-03T19:02:08Z
updated: 2026-12-04T01:03:10Z
asked: derived
builder: 2026-12-04T00:44:47Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-116
lane_branch: worktree-wf_6d4234eb-e87-116
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-04T00:58:12Z
plan0_scope: [plugin/lib/sampo/bigmodel.py, plugin/lib/sampo/cli.py, plugin/tests/test_bigmodel_fit.py]
lane_started: 2026-12-04T00:58:37Z
---
# sampo bigmodel fit: will a 100B MoE serve on 16 GB VRAM + 60 GB RAM (expert offload plan, no model loaded)
## Raw request
> Child 1 of T-3011 (big-model abilities). New verb sampo bigmodel, action fit.
## Interpretation
Reading 1 (chosen): a pure planner over a catalog (name, total and active params, experts, layers, bits) and the box (VRAM and RAM from nvidia-smi and /proc/meminfo or flags) that prints fits-whole, expert-offload (dense and shared on GPU, routed experts in RAM, GB each side) or cannot-serve, plus a bandwidth-bound tok/s upper bound; loads and pulls nothing. Reading 2 (ruled out): probe by loading models, because local AI here is capped and a 2 tok/s probe was already taken.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bigmodel fit prints per catalog model fits-whole, expert-offload with GB on GPU and in RAM, or cannot-serve, and a bandwidth-bound tokens per second, loading and pulling nothing; a 120B MoE and an 80B MoE give expert-offload, a 12B dense gives fits-whole, an oversized one cannot-serve on a 16 GB VRAM + 60 GB RAM box — verify with `python3 plugin/tests/run.py test_bigmodel_fit`
- [ ] sampo bigmodel --help lists the verb and its fit action — verify with `python3 plugin/tests/run.py test_bigmodel_fit`
## Non-goals
## Approach (options → choice → why)
Option 1: new module plugin/lib/sampo/bigmodel.py with pure functions and the verb registered in cli.py; likely outcome: testable offline. Option 2: use-what-exists: extend models.py profile sizing; likely outcome: models.py is 1900+ lines of serving code, a planner there tangles it. Option 3: do-less: a docs table; fails if: nothing machine-checkable. Option 4: probe real servers; fails if: heavy GPU use and downloads. Choice 1 (80%): smallest real slice.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6845.
## Execution prompt
## Steps
1. [ ] failing test test_bigmodel_fit with the catalog fixture and the verb in --help
2. [x] plugin/lib/sampo/bigmodel.py fit (footprint split, bandwidth bound) and the cli registration
3. [ ] run the test and sampo check --affected, then sampo task finish  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bigmodel_fit` → ✗ exit 1 · run.py: no test matches test_bigmodel_fit [ran] [world c30dcdb9a4] (2026-12-03T19:02:48Z)
- (ac 2) `python3 plugin/tests/run.py test_bigmodel_fit` → ✗ exit 1 · run.py: no test matches test_bigmodel_fit [ran] [world c30dcdb9a4] (2026-12-03T19:02:48Z)
- (ac 1) `python3 plugin/tests/run.py test_bigmodel_fit` → ✗ exit 1 · run.py: no test matches test_bigmodel_fit [ran] [world c30dcdb9a4] (2026-12-04T00:44:19Z)
- (ac 2) `python3 plugin/tests/run.py test_bigmodel_fit` → ✗ exit 1 · run.py: no test matches test_bigmodel_fit [ran] [world c30dcdb9a4] (2026-12-04T00:44:19Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_bigmodel_fit` → exit 0 · Ran 26 tests in 8.1s (4 jobs, 16 at a time; slowest: Cli 1s, Catalog 0s, Plan 0s; cpu 5.3 s) / OK [ran] [tree 8f61743f3ce2] [world c30dcdb9a4] (2026-12-04T01:03:10Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_bigmodel_fit` → exit 0 · Ran 26 tests in 8.1s (4 jobs, 16 at a time; slowest: Cli 1s, Catalog 0s, Plan 0s; cpu 5.3 s) / OK [ran] [tree 8f61743f3ce2] [world c30dcdb9a4] (2026-12-04T01:03:10Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_bigmodel_fit` → exit 0 · Ran 26 tests in 8.1s (4 jobs, 16 at a time; slowest: Cli 1s, Catalog 0s, Plan 0s; cpu 5.3 s) / OK [ran] [tree 8f61743f3ce2] [world c30dcdb9a4] (2026-12-04T01:03:10Z)
## Log
- 2026-12-03T19:02:08Z created
- 2026-12-04T00:44:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10495.builder.md
- 2026-12-04T00:58:12Z focused
- 2026-12-04T00:58:12Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-04T00:58:29Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3011 [FEATURE L, blocked, 3 steps] Big-model abilities on this box (60 GB RAM + 16 GB VRAM): (1) run a ~100B open MoE whole…
- T-10496 [FEATURE M, planned, 3 steps] sampo bigmodel route: expert-routing statistics into hot and cold experts and a precision plan that meets a footprint
- T-10497 [FEATURE M, planned, 3 steps] sampo bigmodel squeeze: verified compression loop that stops when the held-out pass rate drops past a margin, plus docs
- decision 2026-11-29: [costly] Parked T-7834 at a one-way, ambiguous step: T-7829: the shadow build child runs with HOME (and XDG dirs) pointed at a fresh temp dir, never…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-12-03): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
