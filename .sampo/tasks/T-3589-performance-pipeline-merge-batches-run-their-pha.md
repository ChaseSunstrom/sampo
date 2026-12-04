---
id: T-3589
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T03:19:22Z
updated: 2026-12-03T18:43:54Z
---
# PERFORMANCE pipeline: merge batches run their phases one after another (pre-check…
## Raw request
> PERFORMANCE pipeline: merge batches run their phases one after another (pre-check probes, gate, ~12 serial closes), so the machine idles at ~50% between phases while 80+ reviewed lanes wait; while one batch closes, pre-check the next batch's lanes on scratch trees (merge-tree + their affected tests against the current build tip) so its train starts with its probes done, reusing a probe whose code tree still matches (T-3531's green-evidence skip)
## Interpretation
Reading 1 (chosen): in a gated land (lane mode gated, FOREMAN_FULL_GATE=1), while train N merges, gates and its lanes close, the next batch's per-lane checks (merge-tree clash, the lane's criteria not covered by the gate, the affected-test probe) already run on scratch trees against trunk's coming tip, and train N+1's check phase (_fan over _child_argv in train._run) reuses a result whose lane tip and base still match, so its front gate starts with the probes done. Reading 2 (ruled out): speed up the closes themselves (T-5368 already puts them on the closer thread, in parallel via _close_par) or add a second concurrent train (T-5934 already stacks a train begun in another process on a live train's published tip) because the idle time named here is the serial check phase of the land's own next batch, which neither covers: within one land, trains in _land_trains run one after another and train N+1 starts its _fan only after train N landed. Live mode (today's default) skips the _fan entirely (live = no criteria stage, no front gate), so this changes only the gated path and must be a no-op in live mode.
## Assumptions (confidence)
## Acceptance criteria
- [ ] while a gated land's train runs, the next batch's lanes are checked on scratch trees and train N+1's check phase uses those results (no second check of the same lane/tip/base) — verify with `python3 plugin/tests/run.py test_train -k Prefetch`
- [ ] a cached check is reused only for the same lane tip and a base tree that is equal or whose diff to the lane's base touches none of the lane's changed files, linked tests or criteria files; any other change reruns the check and the reuse says why in the train notes — verify with `python3 plugin/tests/run.py test_train -k PrecheckReuse`
- [ ] live mode, a paused project, a full disk and a strained host start no prefetch, and a prefetch that fails or is cut leaves train N+1 running its own checks as before — verify with `python3 plugin/tests/run.py test_train -k PrefetchOff`
- [ ] the train result and report line count the lanes whose check was reused and the check phase seconds saved, so the gain is measured — verify with `python3 plugin/tests/run.py test_train -k PrecheckReport`
## Non-goals
## Approach (options → choice → why)
Option 1: a check cache plus a prefetch thread in _land_trains. Key the cached result {why, notes, info} by lane id, lane tip and the base tree it ran on; while train() runs, a thread runs _fan over the next batch (ready[:cut] after _overlap_split) on the live train's published stack tip (_publish_stack record) or else trunk HEAD, PROBE_JOBS at once, niced, one job on a strained host; _run's check phase asks the cache first and reuses an entry for the same tip when the base tree is equal or the base-to-now diff touches none of the lane's changed files, the tests the map links to them or the lane's criteria files (the same rule _ran_green uses for T-3531), else it runs the check as today. Likely outcome: the next train's check phase drops from minutes to seconds for lanes whose files trunk did not touch; a wrong reuse costs a bisection, never a red landing, since the full gate still runs on the merged tree. Option 2: use-what-exists: start the next batch's train as a stacked train (T-5934's _stacked/_Stack) from inside the same land. Likely outcome: also overlaps the gate, not only the checks, but a stack is published only after the checks (train._run, _publish_stack after the smoke), needs a second train lock holder in one process, and a red train N reruns the whole stack: much more machinery than the checks need. Option 3: do-less: leave it, because the project lands live and live mode has no check phase. Fails if: the live suite reverts too often and the project goes back to gated mode (FOREMAN_FULL_GATE=1 forces it), when the serial 55-71 min probe phases of the 2026-11-07 trains return with 80 reviewed lanes waiting. Option 4: fill the cache at accept time (like T-5935's holds cache) instead of during a train. Likely outcome: checks done long before any train, but the base moves with every merge so most entries need the diff rule anyway and a lane waits idle CPU work for hours; fails if: trunk churns files the lanes touch, which invalidates the entries before use. Choice 1 (65%): it shares Option 4's cache and reuse rule (so accept-time fill can be added later) and only adds one thread at a point where the machine idles, with no change to the gate or the lock; Option 2 is the larger rewrite and Option 3 leaves the gated fallback slow.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first (red): in plugin/tests/test_train.py add classes Prefetch, PrecheckReuse, PrefetchOff and PrecheckReport on a fixture repo with gated mode: a land of two batches where the second batch's check runs during the first train (fake _fan records start times), the reuse rule cases (same tip and tree, disjoint diff, overlapping diff, moved tip), the off cases, and the counters  <- CURRENT
2. [ ] Add the check cache in plugin/lib/sampo/train.py: a store under the project's train folder keyed by lane id, tip and base tree, holding why, notes and info; the reuse test shared with _ran_green's file-and-test rule; entries dropped when the lane's tip moves or the train lands the lane
3. [ ] Make _run's check phase ask the cache first (gated mode only), run _fan only for the lanes without a reusable entry, and say each reuse in the train notes; add the reused count and seconds saved to the train result and _train_times
4. [ ] Add the prefetch in _land_trains: after a gated train starts, a thread runs the next batch's checks (the cut and _overlap_split the loop will use) against the live train's published stack tip or trunk HEAD, niced, with the strain, pause, disk and live-mode guards; the thread never takes the train lock, is joined or abandoned cleanly when the land ends or restarts, and its failure is logged, never raised
5. [ ] Run the Prefetch, PrecheckReuse, PrefetchOff and PrecheckReport classes and test_train and test_lane_train whole, then sampo check; document the knob and the guards in the lane docs and add a CHANGELOG line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k Prefetch` → ✗ exit 1 · run.py: no test matches test_train with -k Prefetch [ran] [world c30dcdb9a4] (2026-12-03T18:43:54Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k PrecheckReuse` → ✗ exit 1 · run.py: no test matches test_train with -k PrecheckReuse [ran] [world c30dcdb9a4] (2026-12-03T18:43:54Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k PrefetchOff` → ✗ exit 1 · run.py: no test matches test_train with -k PrefetchOff [ran] [world c30dcdb9a4] (2026-12-03T18:43:54Z)
- (ac 4) `python3 plugin/tests/run.py test_train -k PrecheckReport` → ✗ exit 1 · run.py: no test matches test_train with -k PrecheckReport [ran] [world c30dcdb9a4] (2026-12-03T18:43:54Z)
## Log
- 2026-11-07T03:19:22Z created
## Follow-ups captured
