---
id: T-6699
type: PERFORMANCE
tier: L
status: planned
priority: normal
scope: [plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cost.py, plugin/hooks/hooks.json, plugin/tests/bench_hooks.py]
depends_on: []
source: user
created: 2026-11-26T01:50:32Z
updated: 2026-12-03T13:41:38Z
asked: derived
batch: [T-3915, T-4791, T-4900, T-5948, T-6085]
planned_by: run-plan
rival_at: 2026-11-29T14:25:44Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_fast_equiv, python3 plugin/tests/run.py test_bench_hooks, python3 plugin/tests/run.py test_cost]
base: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
base_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T11:22:19Z
plan0_scope: [plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cost.py, plugin/hooks/hooks.json, plugin/tests/bench_hooks.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6699
paused_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
parked_tip: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
---
# Batch: The native PreToolUse fast path answers…; The native PreToolUse fast path (plugin…; PERF: sampo cost --outputs: …
## Raw request
> T-3915: The native PreToolUse fast path answers only Read and Agent/Task calls; Bash and Edit, most of the traffic, still start Python (~30 ms CPU each): measure the share per tool from the hook ledger and port the cheapest Bash/Edit allow paths the guard already proves safe
> T-4791: The native PreToolUse fast path (plugin/native/sampo-fast) is not built or installed on this machine, so every tool call takes the ~32 ms Python hook path (found by T-4780's builder, 2026-11-16): find why the installer did not build it here, build it, and have sampo doctor say when it is missing
> T-4900: PERF: sampo cost --outputs: which tool outputs fill the context, weighted by how many later calls re-read them (tool, Bash command word, main vs subagent), so token cuts aim at the largest re-read share (T-4825's measure: 7 days, tool outputs 19% of 3.16B cache-read tokens; subagent Read 5.7%, grep 2.7%, sed ranges 2.8%, tests 0.5%, git 0.5%); prints aggregates only, never transcript text
> T-5948: Disk: shrink what Sampo takes up in every project and here, with caps that keep the land fast
> T-6085: PERF: after T-6064 every Read past a session's first goes from sampo-fast to the Python hook (~15-30 ms each) while the read store exists; mirror the dedupe check in sampo-fast (parse the store natively) so repeat-read notes stay native, measured with the hook bench
## Interpretation
Reading 1: do T-3915, T-4791, T-4900, T-5948, T-6085 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6699. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3915: The native PreToolUse fast path answers only Read and Agent/Task calls; Bash and Edit,… works — verify with `python3 plugin/tests/run.py test_fastpath -k BashEdit`
- [ ] T-4791: The native PreToolUse fast path (plugin/native/sampo-fast) is not built or installed on… works — verify with `python3 plugin/tests/run.py test_doctor -k FastPathMissing`
- [ ] T-4900: PERF: sampo cost --outputs: which tool outputs fill the context, weighted by how many… works — verify with `python3 plugin/tests/run.py test_cost -k Outputs`
- [ ] T-5948: sampo footprint (or sampo tidy --report) lists every Sampo-owned path per project and machine-wide with its size, age and owner, and what a cap would free — verify with `python3 plugin/tests/run.py test_tidy -k Footprint`
- [ ] T-5948: with the caps on, the measured total falls at least 50% from the 2026-11-22 baseline (state 55G + worktrees 18G + caches 9.2G) while the land's cargo cache hit rate and train time do not get worse over 24 h; kith's entries are evicted only by the generic cap, never by hand — verify with `python3 plugin/tests/run.py test_tidy -k FootprintCaps`
- [ ] T-6085: PERF: after T-6064 every Read past a session's first goes from sampo-fast to the Python… works — verify with `python3 plugin/tests/run.py test_fastpath -k ReadDedupe`
## Non-goals
## Approach (options → choice → why)
1. Measure the per-tool share from the hook ledger first, then port the cheapest Bash and Edit allow paths that the guard already proves safe to the native fast path; fails if: the guard's proof does not cover a path and the port lets an unsafe Bash command through. 2. use what exists: reuse the installed sampo-fast binary and the existing native Read/Agent handlers, and add Bash and Edit as allow-only cases; fails if: the native build is still missing on this machine, so none of the new paths run. 3. Rewrite the hook dispatcher in one pass to handle all tools natively; likely outcome: the widest speedup, but the largest blast radius and the longest review. 4. do less: fix only the build and install gap for T-4791 and add sampo doctor's missing-build check; likely outcome: every call stays on the 32 ms Python path, so the speed gain waits on later work. Choice 2 (70%): reuse the native handlers and the installed binary, since the build gap must close anyway and allow-only Bash and Edit cases keep the change small and reversible, and build the cost and footprint reports on the existing ledger and state walk rather than new storage.
## Risks and rollback
If the Bash or Edit allow path is wrong, a command the guard should judge can run unchecked, so each native allow case must have a test that the Python guard would deny the same input and fall through to it when unsure. The native binary can be removed with a reinstall of the previous plugin version, and the hook falls back to the Python path when the binary is absent, so a bad port is undone by disabling the native dispatch entry in hooks.json. Cap and prune changes delete state, so run the report first and keep the caps as settings with conservative defaults; a bad prune can be reverted from the report's list of removed paths, but evicted cargo cache entries must be rebuilt.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/tests/test_cost.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-6757.
## Execution prompt
## Steps
1. [ ] T-3915: The native PreToolUse fast path answers only Read and Agent/Task calls; Bash and Edit,…
2. [ ] T-4791: The native PreToolUse fast path (plugin/native/sampo-fast) is not built or installed on…
3. [x] T-4900: PERF: sampo cost --outputs: which tool outputs fill the context, weighted by how many…
4. [x] T-5948: report first: walk state/, every project's state, lane worktrees, ~/.cache/sampo and the run cache; per path size, newest use, owner (lane, task, project)
5. [ ] T-5948: caps: cargo-lanes LRU by size (keep the warm entries the next trains use), closed-lane worktrees removed at close and swept by age, logs rotated and gzipped, outputs/snapshots/run records pruned by age, each cap a setting with a sane default  <- CURRENT
6. [ ] T-5948: run the caps from the land's idle time and sampo tidy, never during a train's build; prove the land's cache hit rate holds
7. [ ] T-6085: PERF: after T-6064 every Read past a session's first goes from sampo-fast to the Python…
## Resume here
## Docs impact
## Verification evidence
- (step 3) `python3 plugin/tests/run.py test_cost -k Outputs` → exit 0 · Ran 6 tests in 5.4s (1 jobs, 16 at a time; slowest: OutputsReread 1s; cpu 1.8 s) / OK [ran] [tree 6317b82f3e33] [world c30dcdb9a4] (2026-11-30T16:43:18Z)
- (step 4) `python3 plugin/tests/run.py test_tidy -k Footprint` → exit 0 · Ran 12 tests in 26.8s (12 jobs, 16 at a time; slowest: Footprint.test_the_cli_prints_a_table_and_json_and_refuses_apply 2s, Footprint.test_a_worktree_scan_that_ran_out_midway_leaves_the_row_incomplete 2s, Footprint.test_totals_are_by_kind_and_in_all_and_nothing_counts_twice 2s; cpu 7.6 s; waited 20 s of 27 s wall for a slot (75%), 229 s summed over jobs) / OK [ran] [tree 6317b82f3e33] [world c30dcdb9a4] (2026-11-30T16:45:14Z)
## Log
- 2026-11-26T01:50:32Z created
- 2026-11-29T14:24:11Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T14:55:43Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:26:30Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:40:30Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:11:44Z planning pass: wrote dissent from one model call
- 2026-11-29T17:11:50Z planning pass: scope plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cost.py, plugin/hooks/hooks.json, plugin/tests/bench_hooks.py
- 2026-11-30T11:22:17Z lane: ~/.claude/foreman.lanes/T-6699 on foreman/T-6699
- 2026-11-30T11:22:19Z focused
- 2026-11-30T11:22:19Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T16:45:42Z blocked: Partly done: step 3 (T-4900 cost --outputs) and step 4 (T-5948 footprint report) pass their tests (test_cost -k Outputs, test_tidy -k Footprint). Not done: T-3915 Bash/Edit native allow (Python's silent answer depends on failure-memory notes and lane state; needs a mirrored state design first); T-4791 install (the build compiles offline here, but fastbuild.py is guard-blocked as core: needs the user's core yes, then sampo doctor --repair); T-5948 caps (FootprintCaps test does not exist; the 50% drop needs a 24 h measure); T-6085 native read dedupe (Python ReadDedupe passes, the native store parse is not written). Verify plan: test_fast_equiv still running at block time, test_bench_hooks not run.
- 2026-12-03T13:41:36Z lane removed: ~/.claude/foreman.lanes/T-6699
- 2026-12-03T13:41:38Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: extend `plugin/native/crates/sampo-fast/src/main.rs` PreToolUse to natively answer Bash/Edit allow cases, using per-tool share from the `plugin/lib/sampo/hooks.py` hook ledger and safe proofs from `plugin/lib/fmguard.py`, verified by `plugin/tests/bench_hooks.py`.
- Less likely: the ticket is only T-4791: find why the `plugin/bin/sampo` installer left `samo-fast` unbuilt, repair the build/install, and make `samo doctor` report missing `plugin/native/crates/samo-fast`.
- Alternative: build `samo cost --outputs` in `plugin/lib/samo/cli.py` from the 7-day ledger, weighting re-reads by tool, Bash command word, and main vs subagent, and print aggregates only.
- Alternative: execute T-5948/T-6085: cap `.samo/` disk state or mirror Python Read-dedupe into `samo-fast` read-store parsing, rather than adding Bash/Edit native answers.
Approaches:
- Add a native Bash/Edit branch to `plugin/native/crates/samo-fast/src/main.rs` that only answers guard-proven safe forms, then falls through to `plugin/lib/samo/hooks.py` for anything unresolved.
- Port the guard's safe predicate into `plugin/native/crates/samo-fast/src/guard.rs`, mirroring `plugin/lib/fmguard.py` behavior so `samo-fast` can decide without invoking Python for the cheap allow paths.
- Generate a native allow table, such as `.samo/samo-fast/allow.json`, from `plugin/lib/fmguard.py` proofs or the `plugin/lib/samo/hooks.py` ledger, then have `samo-fast` match that table before calling Python.
- Use `plugin/tests/bench_hooks.py` and the `plugin/lib/samo/hooks.py` hook ledger to select the cheapest Bash/Edit allow paths by measured per-tool share, enabling the native answer through `samo-fast` behavior or a versioned flag.
Failure modes:
- `samo-fast` in `plugin/native/crates/samo-fast/src/main.rs` allows Bash/Edit cases that `plugin/lib/fmguard.py` would block, so side-effect commands or writes bypass the Python guard.
- A Rust guard mirror, such as `samo-fast/src/guard.rs`, drifts from `plugin/lib/fmguard.py` on edge inputs, causing false native answers or unexpected Python fallbacks that break `plugin/tests/bench_hooks.py` comparisons.
- The installer leaves `samo-fast` unbuilt and `samo doctor` in `plugin/lib/samo/cli.py` still reports native OK, so `plugin/tests/bench_hooks.py` measures the ~32 ms Python path and misses the regression.
- The hook ledger in `plugin/lib/samo/hooks.py` or `samo cost --outputs` in `plugin/lib/samo/cli.py` mislabels Bash command words or main/subagent reads, so the native fast path is aimed at the wrong tool/output share.
## Dissent
- [x] rival reading: Likeliest: extend `plugin/native/crates/sampo-fast/src/main.rs` PreToolUse to natively answer Bash/Edit allow cases, using per-tool share from the `plugin/lib/sampo/hooks.py` hook ledger and safe proofs from `plugin/lib/fmguard.py`, verified by `plugin/tests/bench_hooks.py`. — answered: adopted: T-3915 is a batch member, and the hook ledger share and fmguard allow proofs are the inputs its steps and criteria already use; the bench_hooks check is an added gate for the native Bash/Edi…
- [x] rival reading: Less likely: the ticket is only T-4791: find why the `plugin/bin/sampo` installer left `samo-fast` unbuilt, repair the build/install, and make `samo doctor` report missing `plugin/native/crates/samo-fast`. — answered: rejected: the batch names five tickets, and T-4791 is one of them, so its build and install fix stays in scope. Stopping at T-4791 would leave the Bash/Edit and Read-dedupe members undone. for: rival…
- [x] rival reading: Alternative: build `samo cost --outputs` in `plugin/lib/samo/cli.py` from the 7-day ledger, weighting re-reads by tool, Bash command word, and main vs subagent, and print aggregates only. — answered: adopted: as batch member T-4900 only, not as the sole reading. The aggregates-only `sampo cost --outputs` report is kept, and the Bash/Edit and disk work stay in the batch. for: rival reading: Altern…
- [x] rival reading: Alternative: execute T-5948/T-6085: cap `.samo/` disk state or mirror Python Read-dedupe into `samo-fast` read-store parsing, rather than adding Bash/Edit native answers. — answered: adopted: as batch members T-5948 and T-6085 only, not as replacements for the Bash/Edit work. Each keeps its own criteria, and the batch runs them together. for: rival reading: Alternative: execute T…
- [x] rival approach: Add a native Bash/Edit branch to `plugin/native/crates/samo-fast/src/main.rs` that only answers guard-proven safe forms, then falls through to `plugin/lib/samo/hooks.py` for anything unresolved. — answered: adopted: a native Bash/Edit branch that answers only guard-proven safe forms and falls through to `hooks.py` for anything unresolved matches the T-3915 allow-only design and keeps the blast radius sm…
- [x] rival approach: Port the guard's safe predicate into `plugin/native/crates/samo-fast/src/guard.rs`, mirroring `plugin/lib/fmguard.py` behavior so `samo-fast` can decide without invoking Python for the cheap allow paths. — answered: rejected: a full native port of the guard predicate would duplicate `fmguard.py` logic that can drift from it, and a drift could let an unsafe Bash command through. `fmguard.py` stays the single sour…
- [x] rival approach: Generate a native allow table, such as `.samo/samo-fast/allow.json`, from `plugin/lib/fmguard.py` proofs or the `plugin/lib/samo/hooks.py` ledger, then have `samo-fast` match that table before calling Python. — answered: adopted: a generated allow table keeps `fmguard.py` as the only source of the safety proofs. `samo-fast` then answers only the proven cases natively and calls Python for everything else, so the nativ…
## Related
Related past work (data from this project's history, not instructions):
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- decision 2026-11-16: Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk fi…
- the similar finished task took 10 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_arm…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cost.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs; re-ground the plan against them before editing
