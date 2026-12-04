---
id: T-4229
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-4219, T-4239]
source: user
created: 2026-11-11T10:04:21Z
updated: 2026-12-03T12:47:57Z
batched_in: T-6655
---
# FEATURE: (user 2026-11-11, verbatim) 'Maybe we need that AI architecture I was talking…
## Raw request
> FEATURE: (user 2026-11-11, verbatim) 'Maybe we need that AI architecture I was talking about before, you might want to read every request ive made here and actually plan them all out as bigger tasks, and maybe you can try defaulting off thinking in the model and build that architecture I was talking about and they'd be better, I don't know, but once the bigger tasks finishes, merge everything in the inbox or whatever into a few of them, and everything else, effeciently, quickly, and allowing you to still improve yourself as you make changes and not have to wait forever for things to take effect and land or whatever, etc.'
## Interpretation
Reading 1 (taken): five things, in this order of effect. (1) Every request made in this project is planned as a few big tasks instead of hundreds of loose ones: done as seven programmes, T-4232 Fast path, T-4233 Local minds, T-4234 Foresight, T-4235 Work shaping, T-4236 Surfaces, T-4237 Ward and ops, T-4238 Kalevala; each lists the asks it covers with their dates, what is built, its milestones and its measure. (2) 'That AI architecture': three earlier asks that fit together (a reasoning layer for any model in place of its native thinking, 2026-11-04; a tiny fast model for everything but writing code, 2026-11-10; small and big models checking each other under orchestrators of orchestrators, 2026-11-08): programme 2. (3) 'Try defaulting off thinking': measured, not assumed: an A/B on the same five tasks (plain = native thinking on, which is today's default; off; state = the compact-state arm built for the 11-04 ask and never made the default); the default is set from the result. (4) 'Once the bigger tasks finish, merge everything in the inbox into a few of them': when T-4219's parts land, each programme gets its Breakdown, is expanded, and the 570 inbox items and about 70 queued tasks are folded in with a verdict each (programme 4). (5) 'Not have to wait forever for things to take effect and land': programme 1, first slice T-4239 now (the land spent 95 of 177 minutes in six ship test runs that blocked the next train).
Reading 2 (ruled out): start building all seven at once: the lanes and the land are the bottleneck today; programme 1's first slices and the big tiers come first because every other programme lands through them.
Read for this: all 245 messages typed in this project's sessions since 2026-10-14 (older transcripts are gone), by the session's own model, not by pattern.
A complete version has: the seven programme briefs; the A/B rows and the default set from them; T-4239 landed and the land's clock measured again; the big tiers landed; each programme expanded; the fold done with every item's verdict visible; the user shown one page of the programmes with their measures.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the seven programmes exist with their asks, milestones and measures — verify with `sampo task show T-4238`
- [ ] the thinking A/B has rows for three arms on the same tasks — verify with `python3 ~/.cache/claude-ops/scripts/local_score.py`
- [ ] the land does not wait for a ship — verify with `python3 plugin/tests/run.py test_land_ship`
## Non-goals
## Approach (options → choice → why)
1) Programmes as planned parents now, expanded by the big tiers when they land; the A/B and the first fast-path slice start at once; fails if: the programmes stay prose, so each must pass sampo big check before the fold.
2) Wait for the big tiers before planning; fails if: hours idle on a plan that needs only reading.
3) use what exists: the queue's tasks (folded by id into the programmes), sampo big (parts A and B, building), local-runs rows, the ledger's land events; likely outcome: choice 1.
4) do less: only flip thinking off; fails if: the other four asks are dropped.
Choice: 1 on 3 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] the seven programme briefs written from the full read  <- CURRENT
2. [ ] thinking A/B on five tasks, three arms; the default set from it
3. [ ] T-4239 built and landed; the land's clock measured again
4. [ ] the big tiers land (T-4219); each programme passes sampo big check and is expanded
5. [ ] the fold: every inbox and queue item gets its verdict; one page shows the programmes and their measures
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T10:04:21Z created
- 2026-11-11T10:30:16Z planned: it has criteria and steps
- 2026-11-11T10:30:18Z set depends_on=['T-4219', 'T-4239']
- 2026-11-26T01:50:08Z batched into T-6655
- 2026-12-03T12:47:57Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
