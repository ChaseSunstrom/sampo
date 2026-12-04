---
id: T-5569
type: FEATURE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T05:49:59Z
updated: 2026-12-03T12:48:27Z
batched_in: T-6810
---
# Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely…
## Raw request
> Lane autopilot (the user: 'get all tasks done in the queue faster ... genuinely seconds'): a builder's finished lane goes straight to a reviewer agent (haiku for S, Sonnet for M or security surface) that records its own lens audits, then to accept and the live land, with no lead turn; the lead sees only exceptions (red tests, protected core or guard files, a reviewer's changes-needed, a conflict); measured as lead turns per landed lane (today about 4-8) and builder-done to merged time
## Interpretation
A builder's lane that has its commit goes from "builder returned" to "queued first in the land" with no lead turn: a detached `sampo lane pilot ID` reviews it headless, records the lenses, runs up to 2 headless fix rounds for MEDIUM-or-worse findings, accepts it, and reports one line. The lead sees only exceptions: red check, a land hold (protected core or guard files: `lanes.land_holds`, lanes.py:3659), changes still needed after 2 rounds, a conflict, a refused budget or contract.

What exists (grounded): `sampo audit run ID` (auditrun.py:60) runs one headless `claude -p` reviewer per lens over the frozen `audit prep` brief, read-only tools, budget and contract checked, default model sonnet (cli.py:10467). `sampo lane accept ID` (train.py:4349) takes the audits already on the brief for the lane's tree (T-5516 `_counted_lenses`, train.py:4099), starts the affected check or queues the lane first in a running land (`_queue`, train.py:3622; `spawn_land`, train.py:3304). The SubagentStop hook already stamps `builder_returned` (hooks.py:7413, 7623) and a reviewer's return already records audits or marks `changes_asked` (hooks.py:7570). `sampo run` (serve.py:593) already runs headless `claude -p` workers in lanes (serve.py:623) with FOREMAN_DRIVE_TASK set (hooks.py:6250 treats that as a worker).

Gaps found: (1) auditrun.py:84 stamps its audits with `c.worktree_id(p.root)`, the MAIN tree, so for a lane task `accept` would not count them (train.py:4099 compares to the lane's tree); `lanes.review_tree` (lanes.py:2282) is the right id. (2) auditrun records "changes needed: N finding(s)" as an audit and `audit_blockers` (core.py:4824) ignores result text, so a red lens would count as recorded: the pilot must record only clean lenses. (3) auditrun's findings carry no severity parse (cli.py:8336 matches a different line form than `lanes.reviewer_findings`, lanes.py:2239). (4) No headless fix round and no trigger: nothing spawns anything when a builder returns.

Measured by: lead turns per landed lane (today 4-8; target 0 for a clean lane) and builder-returned to `lane_landed` time (median). Smallest version: three children: (A) review, record, accept; (B) fix round; (C) trigger and one-line report with the two metrics.
## Assumptions (confidence)
- A headless `claude -p` session with the lane as cwd and FOREMAN_DRIVE_TASK set is treated as a worker by the hooks and edits the lane's files (80%): the same shape serve.py:623 uses for `sampo run`; the fix-round child tests the argv and its first real run is the proof.
- The SubagentStop hook fires for an fm-builder lane and stamps builder_returned before the spawn (90%): hooks.py:7623, existing behaviour.
- Reviewers on haiku catch what the lead's fm-reviewer does for S lanes (65%): unmeasured; the pilot records the model and later reworks, so the S-to-haiku rule can be reversed from `sampo lane stats` data, and sonnet is used for M and any sensitive diff.
- The land train takes lanes `accept` queues first without a lead turn (90%): train.accept, train.py:4349-4420, existing behaviour.
## Acceptance criteria
- [ ] lead turns per landed lane drop from 4-8 to 0 for a clean lane, and builder-returned to landed time is measured per lane (sampo lane stats) — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k report`
## Non-goals
- No change to the land train itself (train.py), its gates, `land_holds` or the live/gated mode: the pilot only calls `lane accept`.
- No self-approval of protected core, guard or settings files: a hold from `land_holds` is an exception line, never overridden (no `sampo ask`, no `--force`).
- No reviewer on the local models here (memory: no local models on this machine); reviewers run `claude -p` on haiku or sonnet.
- No L-tier tasks and no lane with no commit; no merging, pushing or closing beyond what `lane accept` and the land already do.
- No rewrite of `sampo run` (serve.py) or its `_integrate`.
- No new dashboard: the pilot's rows go to the ledger and `sampo lane stats`.
## Approach (options → choice → why)
Options:
1) Event-driven detached pilot: the SubagentStop hook (hooks.py:7623, right after `_mark_builder`) spawns `sampo lane pilot ID` detached (the `spawn_land` pattern, train.py:3304), single-flight per lane by a claim in the brief's meta. It reuses `auditrun` for the reviewers and `train.accept` for the queue; adds a fix round and a one-line report. fails if: the builder returned from a session with no hooks (a `sampo run` lane has its own `_integrate`, serve.py:804, so no gap there) or the claim is left stale by a reboot (the claim must name a pid and be re-checked alive, as `_check_alive` does, train.py).
2) Poll sweep: `sampo lane pilot --all` from the night tick (night.py:482) or the `sweep-lanes` macro (macros/sweep-lanes.json). fails if: the Stop hook is the only tick, so a lane waits for the lead's next turn, which is the cost being removed; an hourly timer adds up to an hour of builder-done-to-merged time.
3) use what exists: no new module; teach `sampo lane accept ID --review` to call `audit run` first and let the lead's hook fire it. fails if: auditrun's audits are stamped with the main tree (auditrun.py:84) so accept refuses; no severity, so a HIGH finding could be accepted; no fix round, so changes-needed still costs a lead turn (about 4 of 10 lanes by the relays in `sampo next`).
4) do less: a routine `sampo do autoland` = audit run + lane accept (macros allow 3 steps) triggered by hand. fails if: it needs the lead to type it: no turn is removed, only fewer words per turn.
5) Always-on daemon (a systemd unit like serve.py:64) watching lanes. fails if: another process at rest costs CPU against the 10% goal and survives reboots and tmpfs wipes badly; an event hook costs nothing when nothing returns.
Choice 1 (80%): the event is already observed (builder_returned), the pieces exist, and a detached process costs nothing at rest; option 2 stays as the recovery path (`pilot --all` added to sweep-lanes) for a lane whose hook missed. Model: haiku reviewers for S, sonnet for M or a diff `c.sensitive` (core.py:9296) flags; sonnet for the fix round (the fm-builder default). Fix rounds cap at 2 and stop on any LOW-only result. Children: A review+record+accept (M), B fix round (M, after A), C trigger+report+metrics (S, after A).
## Risks and rollback
- A wrong accept lands a defective lane: only lenses that said ok are recorded; any MEDIUM+ finding blocks; the land's own gates, `land_holds` and the live-mode behind-suite revert still apply. Rollback: `sampo lane pilot` off switch (meta pilot=off, one `sampo task set`-style call) and the hook spawn is the only trigger; removing the one hooks.py call returns to the manual loop.
- Cost: a reviewer per lens per lane plus up to 2 fix rounds; budget.check and contract.over are asked before each model call (as auditrun.py:55-66 does) and a refused budget is an exception line, never a silent skip.
- Process pile-up (CPU goal 10%): one pilot per lane, single flight, nice 19, at most PARALLEL=3 reviewers at once inside one pilot; N lanes returning together queue on a shared pilot slot count.
- A stale claim blocks a lane: the claim names a pid and is retaken when it is dead.
## Execution prompt
## Steps
1. [ ] children T-5706 (review, record, accept), T-5707 (fix round, after T-5706), T-5708 (trigger, report, metrics): land all three, then one real builder lane runs end to end and its pilot_done line is read  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T05:49:59Z created
- 2026-11-22T06:27:49Z follow-up (capture was held by the 12/day allowance): add 'lane pilot --all' as a step of plugin/macros/sweep-lanes.json once T-5706 lands; T-5707 brief refused by the load gate (29 builders), retry after T-5706 lands
- 2026-11-22T06:32:39Z set status=planned
- 2026-11-26T01:51:30Z batched into T-6810
- 2026-11-30T06:55:24Z data: 723 of 955 fix rounds were followed by another changes_asked and 913 of 941 ran no test; T-8683 (in T-8690) refuses a report claim with no test node (brainstorm T-8623)
- 2026-12-03T12:48:27Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
