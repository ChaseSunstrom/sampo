---
id: T-7477
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanes.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T21:16:57Z
updated: 2026-12-03T12:50:58Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-29T14:57:23Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill]
batched_in: T-8302
---
# Runner pool: hot files serialize lanes (file-level exclusivity, ~1 lane per hot file)
## Raw request
> Runner pool: hot files serialize lanes (file-level exclusivity, ~1 lane per hot file)
## Interpretation
Reading 1: a pool pick may start two or more queued tasks that share one big file when their symbol footprints do not overlap, so file-level exclusivity becomes symbol- or hunk-level exclusivity. Reading 2: keep file-level exclusivity and instead raise the lane count or split the big modules, so each file serializes less often. Reading 1 holds. The criterion tests starts per pick on a shared file with differing symbols, which only the footprint rule satisfies. Reading 2 leaves the exclusivity rule unchanged and cannot pass that test.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a pool pick on a queue of 3+ tasks sharing one big file starts 2+ of them when their symbols differ — verify with `python3 plugin/tests/run.py test_serve -k HotFile`
## Non-goals
## Approach (options → choice → why)
1. use what exists: derive symbol footprints for each queued task with sampo sym and let the pool pick any task whose footprint is disjoint from the running lanes. Fails if: sampo sym misses edits outside named symbols (module-level code, imports, decorators), so two footprints look disjoint while the merge still conflicts. 2. N concurrent lanes per big file with a merge-tree check: allow up to N lanes on one file and run a merge-tree check before accepting each result. Likely outcome: more starts, but merge-tree checks on lanes.py and lanepilot.py add latency and conflicts when the in-flight T-6231 and T-6309 (77 each) touch shared lines. 3. module splits: divide lanes.py, lanepilot.py, hooks.py, train.py and cli.py into smaller modules. Likely outcome: the best long-term spread, but it touches many files, conflicts with the in-flight holders, and does not fit the one-task test in the criterion. 4. do less: allow a pick only when the queued tasks declare disjoint symbol sets and fall back to serial otherwise, with no footprint analysis of hunks. Likely outcome: fewer starts than option 1, but it is safe and still satisfies the criterion when symbols differ. Choice 1 (60%): it reuses the existing sampo sym tool and gives the most starts per pick without new merge machinery. The 40% risk is missed out-of-symbol edits, which the serial fallback in option 4 covers if the footprint is incomplete.
## Risks and rollback
If footprints miss an edit, two lanes that were started together can produce a conflicting merge on a shared file, and the wrong result would reach the main branch. Undo: switch the pool-pick rule back to whole-file exclusivity behind a flag, and revert the footprint changes to the pick code. Keep the one-lane-per-file path intact so the revert is a single change. Measure starts per pick before and after, and check that a run with overlapping symbols still serializes.
## Execution prompt
## Steps
1. [ ] measure: batchsim on live state (lanes.py 34, lanepilot.py 38, hooks.py 27, train.py 22, cli.py 21 queued; T-6231/T-6309 hold 77 each, T-4845 71)  <- CURRENT
2. [ ] choose: symbol/hunk footprints via sampo sym, or N concurrent lanes per big file with a merge-tree check, or module splits
3. [ ] build test-first, measure starts per pick before/after
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T21:16:57Z created
- 2026-11-29T14:25:10Z planning pass: fill refused: T-7477: the written plan still has a gap: option 4, 5 in Approach has no likely outcome or failure mode
- 2026-11-29T14:56:35Z planning pass: wrote interpretation, approach, risks from one model call
- 2026-11-29T15:27:26Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:41:39Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:12:33Z planning pass: wrote dissent from one model call
- 2026-11-29T17:12:41Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lane_overlap.py, plugin/tests/test_lane_overlap.py, plugin/tests/test_lanes.py, CHANGELOG.md
- 2026-11-29T21:03:10Z step toward this: T-8225 raises the big-file share limit 4 -> 16 (0 of 70 pairs on cli/lanes/core/train conflict); T-7134 keeps file-only overlaps that merge clean in one train
- 2026-11-29T23:25:33Z batched into T-8302
- 2026-12-03T12:50:58Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Make the Python runner pool in `plugin/lib/sampo/lanes.py` enforce file-level exclusivity: a lane keyed by a hot file may run at most one concurrent task for that file, turning on `Lane`/pool scheduling in `lanes.py` and `core.py`.
- Treat “hot files” as the churn-ranked files from `CHANGELOG.md`/`MASTER.md`/recent changes and make `plugin/lib/sampo/core.py` assign each hot file its own serial lane, turning on lane grouping before dispatch.
- Add a guard/lock behavior in `plugin/lib/fmguard.py` or `hooks.py` so tasks touching the same hot file serialize even when lanes are launched by `plugin/bin/fm` or `sampo/cli.py`, turning on file-level mutex hooks.
- Verify the rule in `plugin/tests/bench_hooks.py` / `plugin/tests/run.py` by generating lanes for the same hot file and asserting ~1 concurrent lane per file, turning on the test harness for runner-pool behavior.
Approaches:
- Add a per-hot-file semaphore in `plugin/lib/sampo/lanes.py`: normalize path to a key, create/cache a capacity-1 semaphore per key, and have `Lane.start` acquire/release it around task execution.
- Pre-partition work in `plugin/lib/sampo/core.py`: collect hot files from file metadata, build one lane group per hot file, and submit lanes into the pool with group key so the scheduler serializes by group.
- Use `plugin/lib/fmguard.py` to provide `lock_file(path)` / `unlock_file(path)` used by `hooks.py` around task begin/end, making exclusivity a hook contract rather than scheduler state.
- Expose a `hot_file_lane` or `file_exclusivity` flag through `plugin/lib/sampo/cli.py` / `plugin/bin/fm`, then wire it into `lanes.py` so the behavior can be enabled and checked by `fm doctor`/`workflowlint`.
Failure modes:
- Path-key mismatch in `lanes.py` (relative vs absolute, temp suffix, symlink) lets two lanes for the same hot file acquire different keys, defeating file-level exclusivity.
- Hot-file selection in `core.py` marks too many files hot, serializing most lanes and making the pool appear stuck; `~1 lane per hot file` becomes a throughput regression.
- `hooks.py` releases or reacquires the lock after retries/crash, so a crashed lane leaves the `fmguard.py` file lock held and later tasks for that hot file wait indefinitely.
- `plugin/tests/e2e/roundtrip.py` or `bench_hooks.py` only runs one lane per hot file, so the serialization contract passes without proving two lanes cannot overlap on the same file.
## Dissent
- [x] rival reading: Make the Python runner pool in `plugin/lib/sampo/lanes.py` enforce file-level exclusivity: a lane keyed by a hot file may run at most one concurrent task for that file, turning on `Lane`/pool scheduling in `lanes.py` and `core.py`. — answered: rejected: this rival enforces one concurrent task per hot file in lanes.py and core.py, which is file-level exclusivity. The brief's Reading 1 replaces that with footprint-level exclusivity, and the …
- [x] rival reading: Treat “hot files” as the churn-ranked files from `CHANGELOG.md`/`MASTER.md`/recent changes and make `plugin/lib/sampo/core.py` assign each hot file its own serial lane, turning on lane grouping before dispatch. — answered: rejected: churn-ranked hot files each get a serial lane in core.py. That serializes by file, so it cannot yield 2+ starts per pick on a shared file, and it fails the criterion.
- [x] rival reading: Add a guard/lock behavior in `plugin/lib/fmguard.py` or `hooks.py` so tasks touching the same hot file serialize even when lanes are launched by `plugin/bin/fm` or `sampo/cli.py`, turning on file-level mutex hooks. — answered: rejected: a file-level mutex in fmguard.py or hooks.py serializes tasks that touch the same file, whatever launcher starts them. That is the file-level rule the brief rejects and it fails the criteri…
- [x] rival reading: Verify the rule in `plugin/tests/bench_hooks.py` / `plugin/tests/run.py` by generating lanes for the same hot file and asserting ~1 concurrent lane per file, turning on the test harness for runner-pool behavior. — answered: rejected: asserting about 1 concurrent lane per file tests the opposite of the criterion, which requires 2+ starts per pick. The harness is still used, but with the criterion's assertion.
- [x] rival approach: Add a per-hot-file semaphore in `plugin/lib/sampo/lanes.py`: normalize path to a key, create/cache a capacity-1 semaphore per key, and have `Lane.start` acquire/release it around task execution. — answered: rejected: a capacity-1 semaphore per normalized path in Lane.start is file-level exclusivity by another mechanism. It blocks the shared-file starts the criterion requires.
- [x] rival approach: Pre-partition work in `plugin/lib/sampo/core.py`: collect hot files from file metadata, build one lane group per hot file, and submit lanes into the pool with group key so the scheduler serializes by group. — answered: rejected: pre-grouping lanes by hot file and scheduling by group makes the group equal the file, so it serializes shared-file tasks and fails the criterion.
- [x] rival approach: Use `plugin/lib/fmguard.py` to provide `lock_file(path)` / `unlock_file(path)` used by `hooks.py` around task begin/end, making exclusivity a hook contract rather than scheduler state. — answered: rejected: lock_file and unlock_file as a hook contract make exclusivity file-level, and it cannot pass the criterion. Footprint checks would also be bypassed.
- [x] rival approach: Expose a `hot_file_lane` or `file_exclusivity` flag through `plugin/lib/sampo/cli.py` / `plugin/bin/fm`, then wire it into `lanes.py` so the behavior can be enabled and checked by `fm doctor`/`workflowlint`. — answered: rejected: an opt-in hot_file_lane flag leaves the default pool serial, so a plain pool pick would not start 2+ tasks on a shared file and the criterion would fail. The flag adds no behavior that pass…
