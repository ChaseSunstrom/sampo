---
id: T-7357
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, plugin/tests/test_model_probe.py, research/models/frozen.json]
depends_on: []
source: discovered
created: 2026-11-27T13:27:38Z
updated: 2026-12-02T13:45:53Z
asked: derived
deferred_from: T-2886
done_in: T-8412
---
# Review findings left on T-2886 after its fix rounds
## Raw request
> The lane pilot accepted T-2886 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - operator: MEDIUM plugin/lib/sampo/louhi.py:1904 While a night bench runs (bench_night holds moonscale.grow_lock for up to BENCH_DEADLINE, 2.5 h, louhi.py:901 and 1906), a hand-run `moons grow` in another session is refused with 'another moons grow is running on this store (pid N)', which names the b
> - operator: LOW plugin/lib/sampo/louhi.py:5970 A night bench skipped because a grow holds the lock returns through cli.out, which yields exit 0, so `fm night` prints a check mark for 'model bench' with the skipped text and the breaker counts it as success; only exit 75 gets the busy treatment (night.p
> - operator: LOW CHANGELOG.md:13 The entry says the bench's calls now take GPU turns but not that the bench's p50/p95 now leave out the turn wait (louhi.py:1109 and 1140), so the Models section's latency numbers from this run are not comparable with earlier runs and nothing says so.
> - operator: LOW plugin/lib/sampo/models.py:1092 The _turn_url docstring, and the test_gpu_turn.py module docstring, say only chat calls take GPU turns, but inside a bench _turn_url also matches /embeddings and /systemone (models.py:1095), so both docs misstate which calls take turns.
> - operator: LOW plugin/lib/sampo/louhi.py:1891 The bench_night docstring now reads '...so a' then 'T-2886: and never beside a moons grow ... as a busy exam lock is), then...', which is a broken sentence.
> - maintainer: MEDIUM plugin/lib/sampo/models.py:1224 The GPU-turn wait that bench latency now subtracts is recorded only in `_post` (models.py:1224), and no test reaches that line: test_a_gpu_turn_wait_is_left_out_of_the_bench_latency mocks models.systemone and writes _turns.waited itself (test_louhi_
> - maintainer: LOW plugin/lib/sampo/louhi.py:1891 The bench_night docstring splices the T-2886 clause into the middle of the sentence: 'so a' is followed by 'T-2886: and never beside...' and the clause ends 'as a busy exam lock is), then the promotion rule', which does not read as one sentence.
> - maintainer: LOW plugin/lib/sampo/moonscale.py:910 grow() gains a public-signature flag _held (moonscale.py:900); with _held=True it enters contextlib.nullcontext() instead of grow_lock, so a direct call takes no grow lock and can run beside a grow that holds it.
> - maintainer: LOW plugin/lib/sampo/louhi.py:1208 The generation arm's moons_per_min divides by a wall-clock span (louhi_scratch.py:25-31) that still includes GPU-turn waits, while the decision and embedding latencies in the same bench now subtract them (louhi.py:1109, 1140), so the two speed numbers o
> - maintainer: LOW plugin/tests/test_louhi_models.py:171 The test asserts a p50 between -2001 and -1000 ms, a negative latency production cannot produce, because the fake adds the 2 s wait to _turns.waited without any elapsed time; the test pins an artifact of the mock rather than the rule that latency
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T13:27:38Z created
- 2026-11-29T23:27:46Z batched into T-8412
- 2026-12-02T13:45:53Z done in T-8412 (batch)
## Follow-ups captured
- [captured T-10044] FEATURE: DESIGN: steer stamps are keyed by selfgate's per-machine key; decide a shared steer key or sync rule so decisions.md synced to another machine keeps its stamps (T-4845 review, operator) (f-ee4ebfd0 discovered)
- [captured T-10045] FIX: the edit guard refuses .fm-scratch/plans/T-ID.PLANS.json with no active task, although sampo lane brief's plan-gate refusal writes that file and says to fill it: the lead must write the plan elsewhere and pass --file. Plan files under .fm-… (f-e7fb60dd discovered) — whole text: audits/T-7357.finding-e7fb60dd.md
- [captured T-10046] FIX: the plan skeleton deadlocks: sampo lane brief says 'fill every TODO in .fm-scratch/plans/ID.PLANS.json, then sampo task plan --file', but the Write hook refuses that file with no active task, and sampo focus refuses the task until the plan… (f-71c84491 discovered) — whole text: audits/T-7357.finding-71c84491.md
