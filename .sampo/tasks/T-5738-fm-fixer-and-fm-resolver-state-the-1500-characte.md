---
id: T-5738
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T08:04:13Z
updated: 2026-11-22T08:23:46Z
base: cccde59f63c176dc8961d4b972a82f47c10a13d3
base_tree: fc782be8f86e2467b1d18c73fbd66038a92a5b27
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T08:04:17Z
plan0_scope: []
---
# fm-fixer and fm-resolver state the 1500-character report cap, so test_docs.Agents is green on trunk
## Raw request
> fm-fixer and fm-resolver state the 1500-character report cap, so test_docs.Agents is green on trunk
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_docs Agents passes — verify with `python3 plugin/tests/run.py test_docs -k Agents`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] replace the 400-word report cap with 1500 characters in fm-fixer.md and fm-resolver.md
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_docs -k Agents` → ✗ exit 1 · Ran 2 tests in 9.4s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 5.1 s) / FAILED (1 classes: test_docs.Agents) (start tree + this task's tests) [ran] [tree fc782be8f86e] [world c30dcdb9a4] (2026-11-22T08:04:41Z)
- `python3 plugin/tests/run.py test_docs -k Agents` → ✗ exit 1 · Ran 2 tests in 1.4s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 1.0 s) / FAILED (1 classes: test_docs.Agents) [ran] [tree fc782be8f86e] [world c30dcdb9a4] (2026-11-22T08:04:41Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k Agents` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 0.7 s) / OK [ran] [tree c5839733c9ea] [world c30dcdb9a4] (2026-11-22T08:04:47Z)
- `python3 plugin/tests/run.py test_docs -k Agents` → ✗ exit 1 · Ran 2 tests in 5.9s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 4.9 s) / FAILED (1 classes: test_docs.Agents) (start tree + this task's tests) [ran] [tree c5839733c9ea] [world c30dcdb9a4] (2026-11-22T08:05:03Z)
- `python3 plugin/tests/run.py test_docs -k Agents` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Agents 0s; cpu 1.0 s) / OK [ran] [tree c5839733c9ea] [world c30dcdb9a4] (2026-11-22T08:05:03Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k Agents` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T08:05:03Z [ran] [tree c5839733c9ea] [world c30dcdb9a4] (2026-11-22T08:05:07Z)
- (audit edge) `re-ran test_docs Agents red then green; two-line wording change, no behaviour` → both lean agents now match the 1500-character cap the other fm-* agents state [tree c5839733c9ea] (2026-11-22T08:05:07Z)
- (audit self) `re-ran test_docs Agents red then green; two-line wording change, no behaviour` → no findings [tree c5839733c9ea] (2026-11-22T08:05:07Z)
## Log
- 2026-11-22T08:04:13Z created
- 2026-11-22T08:04:17Z focused
- 2026-11-22T08:04:17Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T08:23:46Z dropped: folded into T-5774: trunk is frozen during the train, so the wording fix goes in one lane with the other trunk reds
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5681 [PERFORMANCE M, active, 4 steps] Lean fixer and resolver agent types (sampo:fm-fixer, sampo:fm-resolver) replace the…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5545 [FIX S, done, 3 steps] Trunk red in test_docs: Skills (Foreman's skill listing is 2699 chars against its 2600… — lesson: A size cap sums only what the listing sho…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
- similar finished tasks took 3–3 steps
