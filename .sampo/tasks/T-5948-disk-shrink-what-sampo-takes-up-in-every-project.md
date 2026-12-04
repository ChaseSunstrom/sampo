---
id: T-5948
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T19:34:05Z
updated: 2026-12-03T12:48:59Z
asked: derived
batched_in: T-6699
---
# Disk: shrink what Sampo takes up in every project and here, with caps that keep the land fast
## Raw request
> Disk: shrink what Sampo takes up in every project and here, with caps that keep the land fast
## Interpretation
user 2026-11-22: 'and after all of the cost/performance things (or part of the performance/effeciency items), improving how much space everything related to sampo takes up, in every project, and here, etc.' Measured 2026-11-22 (du): state/ 55G, of which state/cache/cargo-lanes 47G (all one paused project's lane target folders, 7 entries) and state/projects 7.8G (foreman 7.5G); .claude/worktrees 18G in 110 worktrees; ~/.cache/claude-ops 5.7G; ~/.cache/sampo 3.5G; .git 339M; 28G free on /. Grounded: lanes.auto_prune/prune_cargo_cache (T-4764) already cap cargo-lanes oldest-first, but only when that project starts or focuses a lane, so a paused project's 47G never shrinks; sampo tidy prunes snapshots, reverted work and exam leftovers. Reading 1 (chosen): one footprint report over every Sampo-owned path in every project, then the existing caps run machine-wide from the land's idle time and tidy, plus caps for what has none (worktrees of closed lanes, logs, outputs, run records). Reading 2: a one-off cleanup; ruled out because it grows back within days.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo footprint (or sampo tidy --report) lists every Sampo-owned path per project and machine-wide with its size, age and owner, and what a cap would free — verify with `python3 plugin/tests/run.py test_tidy -k Footprint`
- [ ] with the caps on, the measured total falls at least 50% from the 2026-11-22 baseline (state 55G + worktrees 18G + caches 9.2G) while the land's cargo cache hit rate and train time do not get worse over 24 h; kith's entries are evicted only by the generic cap, never by hand — verify with `python3 plugin/tests/run.py test_tidy -k FootprintCaps`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo tidy (snapshots, reverted, exam work, --lanes-only) and lanes.prune_cargo_cache/auto_prune (T-4764 caps, oldest first, never a folder used in the last hour or held) gain a --report over every Sampo-owned path and a machine-wide pass that applies each project's caps, run from the land's idle time; add caps for closed-lane worktrees, logs (gzip by age), outputs and run records. fails if: an evicted cargo entry is needed by the next train (the existing never-used-in-the-last-hour rule and the cap keep the warm ones). 2) A shared content-addressed cargo cache (sccache style) instead of per-lane target folders. fails if: a big build change for a paused project. 3) Compress logs and outputs in place only. fails if: the largest share (cargo, worktrees) is untouched. 4) Move caches to another volume. fails if: there is none, and nothing shrinks. 5) Do less: one cleanup now. fails if: it grows back in days. Choice 1 (80%) with 3 folded in for logs: the caps exist and only fire in the wrong place; the report shows what each cap frees.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] report first: walk state/, every project's state, lane worktrees, ~/.cache/sampo and the run cache; per path size, newest use, owner (lane, task, project)  <- CURRENT
2. [ ] caps: cargo-lanes LRU by size (keep the warm entries the next trains use), closed-lane worktrees removed at close and swept by age, logs rotated and gzipped, outputs/snapshots/run records pruned by age, each cap a setting with a sane default
3. [ ] run the caps from the land's idle time and sampo tidy, never during a train's build; prove the land's cache hit rate holds
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:34:05Z created
- 2026-11-26T01:50:32Z batched into T-6699
- 2026-12-03T12:48:59Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
