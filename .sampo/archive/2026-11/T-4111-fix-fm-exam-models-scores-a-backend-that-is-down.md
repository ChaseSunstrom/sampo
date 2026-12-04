---
id: T-4111
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-10T14:19:14Z
updated: 2026-11-11T08:56:35Z
base: 5511e7864cc92f56afca2dc43ece4c0232cfeff7
verified: strong
base_tree: 80e9840c6abff352d568690322d8df0011789d72
lane_stop: merged 2026-11-10T14:50:39Z
lane_verified: b624d8f914ac3be7a6c4358ad44981a4d895f510
---
# FIX: fm exam models scores a backend that is down as abstaining: all four Jeff profiles…
## Raw request
> FIX: fm exam models scores a backend that is down as abstaining: all four Jeff profiles errored 159/159 (jeff-serve not running) and the run overwrote their earlier coverage (0.169 -> 0.0) instead of skipping them with 'backend down' and keeping the last real numbers
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a contestant whose every call raises a transport or model error gets no rows; the run reports it as down — verify with `python3 plugin/tests/run.py test_louhi_models -k down`
- [x] a contestant that is down gets no LOO rows, no more calls, and the run names it (test in test_louhi_models) — verify with `python3 plugin/tests/run.py test_louhi_models -k down`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
none: the exam's own output line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_louhi_models -k down` → red as expected (exit 1) · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / FAILED (1 classes: test_louhi_models.LouhiLoo) [ran] [tree f7d0fcb2ee1e] [world c30dcdb9a4] (2026-11-10T14:20:28Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 8 tests in 6.1s (1 jobs, 16 at a time; slowest: LouhiModels 4s; cpu 5.7 s); 27 more green in the cache / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:32Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:32Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 2.0 s) / FAILED (1 classes: test_louhi_models.LouhiLoo) (start tree + this task's tests) [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:36Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:36Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_loo -k down` → ✗ exit 1 · run.py: no test matches test_louhi_loo with -k down [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:39Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 35 more green in the cache / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:56Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:21:57Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 2.0 s) / FAILED (1 classes: test_louhi_models.LouhiLoo) (start tree + this task's tests) [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:00Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:00Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_loo -k down` → ✗ exit 1 · run.py: no test matches test_louhi_loo with -k down [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:03Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 12 tests in 2.9s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 2.7 s); 23 more green in the cache / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:44Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:45Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 2.0 s) / FAILED (1 classes: test_louhi_models.LouhiLoo) (start tree + this task's tests) [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:49Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:49Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_loo -k down` → ✗ exit 1 · run.py: no test matches test_louhi_loo with -k down [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:52Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · reused: the same command passed on this tree and world at 2026-11-10T14:22:49Z [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:22:52Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 35 more green in the cache / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:24:53Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.5 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:24:54Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → ✗ exit 1 · Ran 1 tests in 66.0s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 2.3 s) / FAILED (1 classes: test_louhi_models.LouhiLoo) (start tree + this task's tests) [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:26:41Z)
- `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · Ran 1 tests in 40.9s (1 jobs, 16 at a time; slowest: LouhiLoo 0s; cpu 0.8 s) / OK [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:26:41Z)
- (ac 1) `python3 plugin/tests/run.py test_louhi_models -k down` → exit 0 · reused: the same command passed on this tree and world at 2026-11-10T14:26:41Z [ran] [tree 0a18b7af9fa2] [world c30dcdb9a4] (2026-11-10T14:26:45Z)
- (audit intent) `self: read the diff: loo_models counts failures per use and contestant; three with none answered put it in a run-wide down set, its loop breaks and later projects and uses skip it, its rows are not written, the result carries down and the CLI prints it; an abstain (None returned) counts as answered, so a model that abstains is still scored; a flaky contestant keeps its rows with its errors counted (tested)` → the rescore no longer overwrites Jeff's numbers with zeros when its server is off, and the run says why [tree 0a18b7af9fa2] (2026-11-10T14:26:45Z)
- (audit edge) `self: read the diff: loo_models counts failures per use and contestant; three with none answered put it in a run-wide down set, its loop breaks and later projects and uses skip it, its rows are not written, the result carries down and the CLI prints it; an abstain (None returned) counts as answered, so a model that abstains is still scored; a flaky contestant keeps its rows with its errors counted (tested)` → a server that dies mid-run after answering keeps scoring (errors counted, as before), since 'worked' is set; the flip report lists a down backend as GONE, which is true of that run; jeff-sampo-decide's held-out-only wrapper returns None outside its round, so it is never marked down by that [tree 0a18b7af9fa2] (2026-11-10T14:26:45Z)
- (audit self) `self: read the diff: loo_models counts failures per use and contestant; three with none answered put it in a run-wide down set, its loop breaks and later projects and uses skip it, its rows are not written, the result carries down and the CLI prints it; an abstain (None returned) counts as answered, so a model that abstains is still scored; a flaky contestant keeps its rows with its errors counted (tested)` → no findings [tree 0a18b7af9fa2] (2026-11-10T14:26:45Z)
## Log
- 2026-11-10T14:19:14Z created
- 2026-11-10T14:20:02Z lane: ~/.claude/foreman.lanes/T-4111 on foreman/T-4111
- 2026-11-10T14:20:28Z start point recorded late (no focus had kept one): its diff starts at 5511e78
- 2026-11-10T14:24:47Z criterion 1 verify: `python3 plugin/tests/run.py test_louhi_loo -k down` → `python3 plugin/tests/run.py test_louhi_models -k down`
- 2026-11-10T14:34:25Z done
- 2026-11-10T14:34:29Z committed 9d81f7535 (1 file)
- 2026-11-10T14:50:39Z merged foreman/T-4111 in merge train
- 2026-11-10T15:00:01Z verified: the full suite is green on b624d8f91, which contains b624d8f91
- 2026-11-11T08:56:35Z lane removed: ~/.claude/foreman.lanes/T-4111
## Follow-ups captured
## Close fields
CHANGELOG: fm exam models --loo no longer scores a backend that is down as abstaining: three straight failures with no answer mark it down for the run, it gets no rows and no more calls, and the run names it, so its last real numbers stand (T-4111)
TITLE: the model exam skips a backend that is down (T-4111)
LESSON: an exam that can't tell 'abstained' from 'unreachable' measures the network, not the model; every arm that calls a server needs a down state, or a dead server rewrites history as a bad score
NUMBERS: 4 Jeff profiles x 159 held-out items = 636 failed calls in run m20261110-081044128; coverage 0.169 -> 0.0
DOCS: none: the exam's own output line
## Measurements
4 Jeff profiles x 159 held-out items = 636 failed calls in run m20261110-081044128; coverage 0.169 -> 0.0
## Why not caught
the only dead-backend test covered bench_models (errors counted, accuracy None); loo_models folded an exception into an abstain and nothing tested a contestant that never answers
## Lessons
- an exam that can't tell 'abstained' from 'unreachable' measures the network, not the model; every arm that calls a server needs a down state, or a dead server rewrites history as a bad score
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/tests/test_louhi_models.py
