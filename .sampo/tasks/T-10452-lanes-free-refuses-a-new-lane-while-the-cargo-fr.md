---
id: T-10452
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:11Z
updated: 2026-12-03T16:58:33Z
asked: derived
---
# lanes_free refuses a new lane while the cargo free-space shortfall is non-zero
## Raw request
> lanes_free refuses a new lane while the cargo free-space shortfall is non-zero
## Interpretation
Reading 1 (chosen): hooks.lanes_free, the predicate that says whether another builder lane may start, also returns False while lanes.cargo_shortfall() is above 0 (the state disk is under the cargo free-space floor), and keeps a disk reason string for the refusal log. Reading 2 (ruled out): a Rust-only hold on lane brief/new/Agent launch with sizing and a dry prune, which is T-5081 and a larger job; this item is the cheap general predicate check.
## Assumptions (confidence)
## Acceptance criteria
- [ ] With a fixture shortfall (FOREMAN_DISK_FREE under core.cargo_free_floor), hooks.lanes_free returns False with a disk reason and an otherwise-free slot; without a shortfall its behaviour is unchanged — verify with `python3 plugin/tests/run.py test_hooks -k LanesFreeDisk`
## Non-goals
## Approach (options → choice → why)
Option 1: lanes_free calls slanes.cargo_shortfall() after the slot, unmerged and strain checks and returns False when it is above 0; likely outcome: a few-line diff, new lanes wait while the disk is under the floor, the sweep still frees space. Option 2: use-what-exists: lanes.cargo_shortfall already honours FOREMAN_DISK_FREE and returns 0 when the disk is unreadable, so no new disk code; likely outcome: tests pin free space through the env var. Option 3: do-less: only a note in the drive line; fails if: an unattended drive ignores notes and keeps starting lanes into a full disk. Option 4: hold in lane brief only; fails if: the drive and ahead paths consult lanes_free and never reach lane brief, so they keep offering lanes. Choice 1 with 2 (85%): smallest change at the one predicate every start path asks.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: test_hooks LanesFreeDisk, a shortfall fixture refuses lanes_free with a free slot; no shortfall and an unreadable disk leave it unchanged  <- CURRENT
2. [ ] lanes_free calls lanes.cargo_shortfall() after the slot and strain checks and refuses when it is above 0, recording the disk reason where refusal reasons are kept
3. [ ] run test_hooks and test_lanes, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k LanesFreeDisk` → ✗ exit 1 · run.py: no test matches test_hooks with -k LanesFreeDisk [ran] [world c30dcdb9a4] (2026-12-03T16:58:33Z)
## Log
- 2026-12-03T16:58:11Z created
## Follow-ups captured
