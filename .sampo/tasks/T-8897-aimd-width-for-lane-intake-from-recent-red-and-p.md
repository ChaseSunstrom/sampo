---
id: T-8897
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-03T06:15:49Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# AIMD width for lane intake from recent red and park rates
## Raw request
> FEATURE: AIMD width for lane intake from recent red and park rates
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Zuul's additive-increase, multiplicative-decrease pipeline window. The runner starts builders up to a fixed --parallel while about 70 returned lanes sit with no owner. Grow intake by one lane per landed lane, halve it when parks or reds in the last window pass a bound, never below a floor, so the factory does not start more than it can land. @plugin/lib/sampo/serve.py. Related: T-8882, T-8883.
> DONE-WHEN: intake width grows on landed lanes and halves on a park or red streak, within floor and --parallel :: python3 plugin/tests/run.py test_serve -k aimd_width
## Interpretation
Reading 1 (chosen): the run pool (serve._run_pool) starts lanes up to n = min(--parallel, _pool_cap); add an AIMD width that bounds the free slots: +1 per lane that lands (merged/accepted), halved (never below a floor, never above n) when the last window of merge outcomes holds a bound of kept/parked/red lanes; it starts at n so a healthy run is unchanged. Reading 2 (ruled out): a new persisted global setting or a pilot/land-train throttle (lanes.py, big.py) because the request names serve.py and the runner's fixed --parallel, and UNMERGED_MAX already caps the unmerged pile.
## Assumptions (confidence)
## Acceptance criteria
- [ ] AimdWidth grows by one per landed lane up to its cap, halves once the last window holds the bound of misses, and never goes below its floor — verify with `python3 plugin/tests/run.py test_serve -k aimd_width`
- [ ] the pool starts no more lanes than the AIMD width allows after a miss streak, and a clean run keeps the full width — verify with `python3 plugin/tests/run.py test_serve -k aimd_width_pool`
## Non-goals
## Approach (options → choice → why)
Option 1: a pure class AimdWidth in serve.py (cap, floor, window, bound; landed(), missed(), width) held per pool and read where room = min(n - len(live), cap_room) is computed; fed by the merge-outcome branch in _run_pool (how startswith merged/nothing to merge/accepted -> landed, else missed). likely outcome: small, testable without a pool, no new state file. Option 2: use-what-exists: lower UNMERGED_MAX or tune _pool_cap by hand; likely outcome: static, does not react to red or park rates, which is the whole ask. Option 3: do-less: only log a warning when unlanded lanes exceed a bound; fails if: intake still starts more than it can land. Option 4: persist the width in run.state.json across re-exec handoffs; fails if: adds handoff schema risk for little gain, so carry it on args like _unlanded instead. Choice 1 (80%): pure helper plus one hook in the pool, width carried on args across passes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_serve.py: class AimdWidthCase with test_aimd_width_* for growth, halving at the bound, floor, cap, window slide; and test_aimd_width_pool_* using the existing pool/merging helpers (a run whose merges are kept starts fewer lanes at once; a clean run starts n). Run: red.  <- CURRENT
2. [ ] In plugin/lib/sampo/serve.py add AIMD_FLOOR, AIMD_WINDOW, AIMD_BOUND constants and class AimdWidth(cap, floor, window, bound) with landed(), missed(), width, a one-line docstring citing T-8897.
3. [ ] In _run_pool create it (or reuse args._aimd carried across passes like _unlanded), change room = min(min(n, aimd.width) - len(live), cap_room), feed landed()/missed() in the merging-done branch, and print one line when the width changes.
4. [ ] Run the two criteria green, then python3 plugin/tests/run.py test_serve; add a one-line entry to docs/map for serve.py if a map entry names the pool.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k aimd_width` → ✗ exit 1 · run.py: no test matches test_serve with -k aimd_width [ran] [world c30dcdb9a4] (2026-12-03T06:15:49Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k aimd_width_pool` → ✗ exit 1 · run.py: no test matches test_serve with -k aimd_width_pool [ran] [world c30dcdb9a4] (2026-12-03T06:15:49Z)
## Log
- 2026-11-30T16:44:21Z created
## Follow-ups captured
