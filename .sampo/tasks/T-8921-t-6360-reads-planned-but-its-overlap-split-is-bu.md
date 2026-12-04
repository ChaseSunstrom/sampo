---
id: T-8921
type: CLEAN
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-04T00:55:50Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder: 2026-12-04T00:55:50Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# T-6360 reads planned, but its overlap split is built
## Raw request
> CLEAN: T-6360 reads planned, but its overlap split is built
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: train.py:4718 _overlap_split and its call at :5864 do what T-6360 describes; T-7134 is done. Close T-6360 with the code as evidence, or name what it still lacks.
> DONE-WHEN: T-6360's status agrees with the code :: sampo task show T-6360
## Interpretation
Reading 1 (chosen): T-6360 (_overlap_split keeps every non-overlapping lane) is built and merged on trunk (train.py _overlap_split, test_train OverlapSplitKeepsOthers green, T-7134 done on top), but its status stays planned because it is a member of the unfinished batch T-6739 (5 of 8 members still unbuilt), so it reads as open work. Take T-6360 out of that batch and close it done with the test as evidence. Reading 2 (ruled out): reopen _overlap_split to add more, because the code already does the greedy keep-and-defer split plus the T-7134 file-only fold, and T-6360's one criterion passes.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6360's status agrees with the code: it is done and out of T-6739's batch, and its test still passes — verify with `set -o pipefail; sampo task show T-6360 | grep -q '^status: done' && python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers`
## Non-goals
## Approach (options → choice → why)
Option 1: sampo batch T-6739 --drop T-6360, then sampo task finish T-6360 with the passing test as evidence; likely outcome: T-6360 reads done, T-6739 keeps its other seven members. Option 2: use-what-exists: leave T-6360 in T-6739 and wait for the whole batch to close; fails if: T-6739 is blocked on five unbuilt members, so T-6360 reads planned for days more. Option 3: do-less: only add a log line to T-6360 naming the code; fails if: its status still says planned, so the done-when check stays red. Option 4: drop T-6360 as a duplicate; fails if: it loses the evidence that the split is built and tested. Choice 1 (85%): the code is the evidence, and dropping the member is one verb that leaves the batch intact.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Confirm the code: git grep _overlap_split in plugin/lib/sampo/train.py and run python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers (green)  <- CURRENT
2. [ ] Run sampo batch T-6739 --drop T-6360 so T-6360 is no longer a member of the unfinished batch; check T-6739 keeps its other members
3. [ ] Close T-6360: sampo task finish T-6360 with the test run as evidence and an audit line naming train.py _overlap_split and T-7134; then sampo task show T-6360 reads done
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `set -o pipefail; sampo task show T-6360 | grep -q '^status: done' && python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-d26vwq0a/wt [ran] [world c30dcdb9a4] (2026-12-03T19:09:24Z)
- (ac 1) `set -o pipefail; sampo task show T-6360 | grep -q '^status: done' && python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-hq3z77km/wt [ran] [world c30dcdb9a4] (2026-12-04T00:55:34Z)
## Log
- 2026-11-30T16:44:23Z created
- 2026-12-04T00:55:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8921.builder.md
## Follow-ups captured
