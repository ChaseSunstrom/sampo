---
id: T-8292
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/hooksmoke.py, plugin/lib/sampo/release.py, plugin/tests/test_train.py, plugin/tests/test_hooksmoke.py, plugin/tests/test_train_base_recheck.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:21Z
updated: 2026-12-01T03:21:32Z
asked: derived
batch: [T-5694, T-6502, T-7198, T-7771, T-7828, T-7843, T-7882, T-8231]
inferred_deps: [T-5041]
inferred_why: T-5041: named in its request
---
# Batch: Merge train drops one culprit per round…; Warm lane pool (Coder prebuilds): sampo…; PERF: the hook smoke runs tw…
## Raw request
> T-5694: Merge train drops one culprit per round: train 5 (42 lanes) spent 7 h because each red round bisects to the first lane red in any failing class, drops it, rebuilds and reruns the confirm gate; bisect every failing class at once (each probe's failing set narrows every class's interval) and drop all culprits in one round, one confirm gate for all
> T-6502: PERF: warm lane pool (Coder prebuilds): sampo run keeps N worktrees pre-created and deps-warmed at trunk HEAD, claimed by the next lane, refreshed on trunk move; measure lane start before/after
> T-7198: PERF: the hook smoke runs twice per merged train on a Sampo tree (~0.3 s each, hooksmoke.run): skip the second run when the committed tree is unchanged since the first; wait for load before the smoke as the gate does; kill a hook's child process group on the smoke timeout (hooksmoke.py only kills the direct child).
> T-7771: PERF: train LIVE_SHAPE_BASE caches one base verdict only, so two trunks in one land each rerun the repo-shape base; key the cache by base sha and keep a few
> T-7828: PERFORMANCE: sampo check --affected in a lane printed nothing for 15 min and was killed at its 900 s timeout while a land held the train lock (T-7801's lane); it should stream progress or say what it waits on (f-e812448b)
> T-7843: PERF: a land's live gate and a ship's full suite run at once at load 24 on 16 cores: a 2-lane train's gate took 30+ min against 7-12 min before; the land should not start a train gate while a ship suite runs, or the ship should yield
> T-7882: PERF: trains are slow and small: one-lane train T-5041 took 22 min (live gate extra modules ran to the 900 s wall). Size trains up and cut the per-train fixed cost; target 20+ lanes an hour.
> T-8231: PERF: speculative parallel trains: while train N runs its gate, train N+1 runs its gate on N's merged tip (a merge queue in the Zuul style); N green lands both, N red drops N+1's run and reruns it on main. NUMBERS: train 13:54-14:51 took 57 min for 5 lanes, about 50 min of it in two gate runs; git merge-tree takes 2 ms and status 25 ms, so the gate, not git, sets the landing rate
## Interpretation
Reading 1: do T-5694, T-6502, T-7198, T-7771, T-7828, T-7843, T-7882, T-8231 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8292. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5694: Merge train drops one culprit per round: train 5 (42 lanes) spent 7 h because each red… works
- [ ] T-6502: Warm lane pool (Coder prebuilds): sampo run keeps N worktrees pre-created and… works
- [ ] T-7198: PERF: the hook smoke runs twice per merged train on a Sampo tree (~0.3 s each,… works
- [ ] T-7771: PERF: train LIVE_SHAPE_BASE caches one base verdict only, so two trunks in one land each… works
- [ ] T-7828: Sampo check --affected in a lane printed nothing for 15 min and was killed at its 900 s… works
- [ ] T-7843: A land's live gate and a ship's full suite run at once at load 24 on 16 cores: a 2-lane… works
- [ ] T-7882: Trains are slow and small: one-lane train T-5041 took 22 min (live gate extra modules… works
- [ ] T-8231: Speculative parallel trains: while train N runs its gate, train N+1 runs its gate on N's… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5694: Merge train drops one culprit per round: train 5 (42 lanes) spent 7 h because each red…  <- CURRENT
2. [ ] T-6502: Warm lane pool (Coder prebuilds): sampo run keeps N worktrees pre-created and…
3. [ ] T-7198: PERF: the hook smoke runs twice per merged train on a Sampo tree (~0.3 s each,…
4. [ ] T-7771: PERF: train LIVE_SHAPE_BASE caches one base verdict only, so two trunks in one land each…
5. [ ] T-7828: Sampo check --affected in a lane printed nothing for 15 min and was killed at its 900 s…
6. [ ] T-7843: A land's live gate and a ship's full suite run at once at load 24 on 16 cores: a 2-lane…
7. [ ] T-7882: Trains are slow and small: one-lane train T-5041 took 22 min (live gate extra modules…
8. [ ] T-8231: Speculative parallel trains: while train N runs its gate, train N+1 runs its gate on N's…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:21Z created
- 2026-12-01T03:21:32Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/hooksmoke.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_train.py', 'plugin/tests/test_hooksmoke.py', 'plugin/tests/test_train_base_recheck.py']
## Follow-ups captured
