---
id: T-6572
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-26T00:37:56Z
updated: 2026-11-26T00:39:09Z
asked: derived
base: 715b13004e456b1ee52d0f66f129e82328de677c
ptier: trivial
ptier_why: tests only
verified: strong
---
# Review T-6533's headless path helpers into the state-write inventory
## Raw request
> Review T-6533's headless path helpers into the state-write inventory
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the inventory test is green — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] add _abs_path and _headless_paths to REVIEWED with pins
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 16 at a time; slowest: ; cpu 6.3 s); 7 more green in the cache / OK [ran] [tree 13d0cdaee17e] [world c30dcdb9a4] (2026-11-26T00:38:08Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 23.2s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 8s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s; cpu 22.1 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) (start tree + this task's tests) [ran] [tree 8bdfebb48644] [world c30dcdb9a4] (2026-11-26T00:38:47Z)
- `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 7 more green in the cache / OK [ran] [tree 8bdfebb48644] [world c30dcdb9a4] (2026-11-26T00:38:47Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T00:38:47Z [ran] [tree 8bdfebb48644] [world c30dcdb9a4] (2026-11-26T00:38:53Z)
- (audit edge) `self: two judge-only path helpers (expanduser on a Read/search path the headless guard compares, nothing written) reviewed into the read group with pins of 1 expanduser each; the ship's known red` → an inserted line mid-tuple commented out the rest; caught and fixed, all 7 green [tree 8bdfebb48644] (2026-11-26T00:38:53Z)
- (audit self) `self: two judge-only path helpers (expanduser on a Read/search path the headless guard compares, nothing written) reviewed into the read group with pins of 1 expanduser each; the ship's known red` → no findings [tree 8bdfebb48644] (2026-11-26T00:38:53Z)
- (audit edge) `self: two judge-only path helpers (expanduser on a Read/search path the headless guard compares, nothing written) reviewed into the read group with pins of 1 expanduser each; the ship's known red` → an inserted line mid-tuple commented out the rest; caught and fixed, all 7 green [tree 8bdfebb48644] (2026-11-26T00:39:03Z)
- (audit self) `self: two judge-only path helpers (expanduser on a Read/search path the headless guard compares, nothing written) reviewed into the read group with pins of 1 expanduser each; the ship's known red` → no findings [tree 8bdfebb48644] (2026-11-26T00:39:03Z)
## Log
- 2026-11-26T00:37:56Z created
- 2026-11-26T00:38:08Z start point recorded late (no focus had kept one): its diff starts at 715b130
- 2026-11-26T00:39:04Z affected tests waived: only a test's REVIEWED tuple and its pins json changed; no library code; the one test that reads them is green
- 2026-11-26T00:39:06Z done
- 2026-11-26T00:39:09Z committed 957810c84 (2 files)
## Follow-ups captured
## Files touched
- plugin/tests/state_write_pins.json
- plugin/tests/test_state_write_inventory.py
