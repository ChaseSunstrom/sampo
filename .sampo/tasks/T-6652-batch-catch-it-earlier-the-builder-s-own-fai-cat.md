---
id: T-6652
type: FEATURE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: [T-4105]
source: user
created: 2026-11-26T01:50:06Z
updated: 2026-12-03T12:50:06Z
asked: derived
batch: [T-3462, T-3479, T-3498, T-3545, T-3681, T-4035, T-4038, T-4106]
---
# Batch: Catch it earlier: the builder's own fai…; Catch it earlier: the builder's own fai…; Catch it earlier: the builde…
## Raw request
> T-3462: T-3456 (The post-merge newest-first probe is skipped whenever any pending merge carries after_reverts, so after one revert every later record runs oldest first on old trees (20 pending, the slot-pool false reds return)) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3479: T-3467 (Sessions miss sampo lane train: the next-step hint lists one 'sampo lane merge' per finished lane, the lane help's 'train [ID,ID…]' comma hides it from sampo which and capture's covered check, and only FEATURE captures see a close done task) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3498: T-3478 (Self-check: the landing rate: N finished lanes wait, M landed in the last 2 h (minutes each), the pile clears in H hours at that rate; a wait the user had to ask about ('why is this taking so long just to push?') is the miss) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3545: T-3492 (A revert that was itself undone (a re-land reverting it) still spends 3 risk points, so false post-merge reverts (4 of today's 6, re-landed by T-3445/T-3450/T-3454) used up the risk budget and paused the self-improvement pass) wasn't caught before it shipped: the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
> T-3681: Brief guard refuses a builder's Write to its lane's git-ignored .fm-scratch/ before sampo focus (13 blocks today, brief:path-py and path-md): the contract tells builders to put notes and sampo edit batches there. Mechanical fix: let the brief category pass writes under a lane worktree's .fm-scratch/ (confine already allows scratch); test in test_guard.
> T-4035: T-3129 (Batch: The drive offers tasks to plan and clos…; Fm-builder prompt: builders keep hittin…; An unknown verb (fm models, …) wasn't caught before it shipped: the batch's tests passed on its own base; a widened hint list overrode the folded-verb hint only once both met on the build branch
> T-4038: T-3274 (Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every module) wasn't caught before it shipped: the builder's tests passed; only doctor's MASTER.md byte cap, run at land, saw the long map line (T-4034 adds a line-length check the builder runs)
> T-4106: FEATURE!: Small asks join the task they belong to: when the classifier places a capture on an open task, it becomes a step or criterion there (one lane, one gate run, one close) instead of its own brief; open tasks it calls the same work merge into one; a task's tier is re-estimated at focus and after each step from its plan and diff, so an S that is part of a bigger task folds in and an L that shrank drops its L gates
> CONTEXT: Today every capture is its own brief with the whole close (lane, red test, evidence, audits, finish, merge train); capture only refuses a near-duplicate of the same type; sampo batch --suggest proposes groups by shared words but nothing applies them, and its groups are unreliable (it grouped 8 unrelated standing-direction notes under one title); the tier is set once at capture and never revisited
> MUST: every fold, merge and retier is a log line on both briefs and reversible (sampo task split ID undoes a fold); the user's own requests are never folded away silently: the reply names where each went
> DONE-WHEN: a small capture related to an open task lands on that task, two same-work tasks merge, a retier changes the gates a task needs, each with a test #T-0000
## Interpretation
Reading 1: do T-3462, T-3479, T-3498, T-3545, T-3681, T-4035, T-4038, T-4106 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6652. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3462: Catch it earlier: the builder's own failing test before the fix, then the lane review;… works
- [ ] T-3479: Catch it earlier: the builder's own failing test before the fix, then the lane review;… works
- [ ] T-3498: Catch it earlier: the builder's own failing test before the fix, then the lane review;… works
- [ ] T-3545: Catch it earlier: the builder's own failing test before the fix, then the lane review;… works
- [ ] T-3681: Brief guard refuses a builder's Write to its lane's git-ignored .fm-scratch/ before… works
- [ ] T-4035: Catch it earlier (T-3129): the batch's tests passed on its own base; a widened hint list… works
- [ ] T-4038: Catch it earlier (T-3274): the builder's tests passed; only doctor's MASTER.md byte cap,… works
- [ ] T-4106: a small capture related to an open task lands on that task, two same-work tasks merge, a retier changes the gates a task needs, each with a test #T-0000
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3462: Catch it earlier: the builder's own failing test before the fix, then the lane review;…  <- CURRENT
2. [ ] T-3479: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
3. [ ] T-3498: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
4. [ ] T-3545: Catch it earlier: the builder's own failing test before the fix, then the lane review;…
5. [ ] T-3681: Brief guard refuses a builder's Write to its lane's git-ignored .fm-scratch/ before…
6. [ ] T-4035: Catch it earlier (T-3129): the batch's tests passed on its own base; a widened hint list…
7. [ ] T-4038: Catch it earlier (T-3274): the builder's tests passed; only doctor's MASTER.md byte cap,…
8. [ ] T-4106: Small asks join the task they belong to: when the classifier places a capture on an open…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:06Z created
- 2026-12-03T12:50:06Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
