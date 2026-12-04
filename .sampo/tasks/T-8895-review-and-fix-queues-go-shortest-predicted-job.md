---
id: T-8895
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-03T15:04:42Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder_model: haiku
lane_branch: worktree-wf_315d858f-8c5-119
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-12-03T08:08:47Z
plan0_scope: []
---
# Review and fix queues go shortest predicted job first
## Raw request
> FEATURE: Review and fix queues go shortest predicted job first
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Uber SubmitQueue and shortest-job-first schedulers. The lane pilot reviews and the runner hands fix rounds in queue order, ignoring cost, while lane time sits in review and fix rounds (p90 14 rounds). Predict each lane's review and fix minutes from the run-cache and ledger (diff size, files, past rounds of its kind) and serve the cheapest first, with an age bonus so a large lane never starves. @plugin/lib/sampo/lanepilot.py @plugin/lib/sampo/serve.py. Related: T-8884, T-8883.
> DONE-WHEN: a cheap lane is reviewed before an expensive one queued earlier, and a lane waiting past the age bound goes first anyway :: python3 plugin/tests/run.py test_lanepilot -k shortest_first
## Interpretation
Reading 1 (chosen): the lane pilot sweep (`sampo lane pilot --all`, lanepilot._awaiting -> _sweep.more, also the --dry plan) reviews returned lanes in brief-load order; order it by predicted cost (changed lines plus a per-file weight from one git diff --numstat HEAD...tip) cheapest first, with an age bound: a lane waiting past AGE_BOUND_S since builder_returned goes first, oldest first. The fix rounds run inside that lane's own pilot, so they follow the same order. Reading 2 (ruled out): a new learned predictor from the run-cache and ledger plus reordering serve.py's task queue (c.order_queue), because that is a separate model and a different queue (build order, not review order); a follow-up can feed past-round counts in later.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a cheap lane returned later is listed and reviewed before an expensive one returned earlier, and a lane waiting past the age bound is listed first anyway — verify with `python3 plugin/tests/run.py test_lanepilot -k shortest_first`
- [ ] the existing sweep and dry-run tests still pass with the new order — verify with `python3 plugin/tests/run.py test_lanepilot -k DrySweep`
## Non-goals
## Approach (options → choice → why)
Option 1: sort inside _awaiting(p, main) by key (aged lanes first by age, then cost = numstat lines + 20*files) with constants AGE_BOUND_S and FILE_WEIGHT; one git numstat per lane, a failed read costs a large default so it sorts last but ages in. likely outcome: both _sweep.more and the --dry list pick it up with no other change. Option 2: use-what-exists: keep order and only rely on --max; likely outcome: cheap lanes still wait behind big ones, the task's done-when fails. Option 3: do-less: sort only by changed-file count from lanes' existing metadata; fails if a one-file huge diff sorts first, and gives no age bound test. Option 4: full learned prediction from run-cache and ledger history of rounds; fails if tonight's builder has to build a model, the data join and the tests together (too large for M). Choice 1 (80%): smallest change at the one place both sweeps read, testable with fixed lane sizes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6677.
## Execution prompt
## Steps
1. [ ] Add class ShortestFirst(PilotCase) to plugin/tests/test_lanepilot.py: make a big lane (several large files) and a small lane (one tiny file) via self.lane, stamp builder_returned, assert lanepilot._awaiting lists the small one first (test_shortest_first_cheap_before_big); then stamp the big lane's builder_returned older than AGE_BOUND_S and assert it is first (test_shortest_first_aged_lane_goes_first); run it red.  <- CURRENT
2. [ ] In plugin/lib/sampo/lanepilot.py add constants AGE_BOUND_S and FILE_WEIGHT, a helper _cost(main, tip) (one git diff --numstat HEAD...tip via _git_bytes; unreadable -> large default) and an _age(b), and sort the out list at the end of _awaiting with them (aged first, oldest first; the rest cheapest first, ties keep brief order).
3. [ ] Run python3 plugin/tests/run.py test_lanepilot, fix any ordering-dependent test, then sampo check; add a one-line note to the _awaiting docstring on the order.
4. [ ] Log in the task that fix rounds follow the lane's review order because they run inside its pilot, and capture the learned-predictor idea (run-cache and ledger rounds) as a follow-up.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k shortest_first` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k shortest_first [ran] [world c30dcdb9a4] (2026-12-03T06:11:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k shortest_first` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k shortest_first [ran] [world c30dcdb9a4] (2026-12-03T15:04:42Z)
## Log
- 2026-11-30T16:44:21Z created
- 2026-12-03T06:11:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8895.builder.md
- 2026-12-03T08:08:47Z focused
- 2026-12-03T08:08:47Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-12-03T08:11:55Z focused
- 2026-12-03T15:04:24Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-119 (branch worktree-wf_315d858f-8c5-119 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8896 [FEATURE M, planned, 3 steps] Review order by predicted first-pass probability
- T-8917 [FEATURE M, planned, 4 steps] Compound learnings written where the next plan reads them
- T-8920 [FEATURE M, planned, 4 steps] Plan steps list their exact files and verify commands
- decision 2026-12-03: Recommendation: build the merge-throughput items first (T-8895 shortest-first, T-8897 AIMD width, T-8898 flaky retry, T-8899 batch cap, T-8896 pass-…
