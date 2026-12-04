---
id: T-6560
type: CLEAN
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/kalevala_landed.py, plugin/lib/fmkalevala_landed.py, plugin/skills/playbooks/references/release/ship-to-main.md, plugin/tests/test_kalevala_landed.py, plugin/tests/test_land_ship.py, plugin/tests/test_ship.py]
depends_on: []
source: user
created: 2026-11-26T00:05:41Z
updated: 2026-11-28T07:43:21Z
asked: derived
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-26T00:05:44Z
plan0_scope: []
plan_verify: [python3 -m pytest plugin/tests/test_kalevala_landed.py -q, python3 -m pytest plugin/tests/test_land_ship.py plugin/tests/test_ship.py -q]
builder_model: haiku
base: a1f413e4c9fa57a108e997c169376a3d99109427
base_tree: 3316cc167cc97be93033f188e03b8e79a840e601
---
# Ship landed commits to origin
## Raw request
> Ship landed commits to origin
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] origin/foreman/build has HEAD — verify with `git fetch -q origin && git merge-base --is-ancestor HEAD origin/foreman/build`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] df, then sampo ship  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-26T00:50:12Z step 1/1: df, then sampo ship
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: plugin/tests/state_write_pins.json, plugin/tests/test_state_write_inventory.py
- failures met: - test_art_card_pair.py; bash: line 0: time: no such file or directory
## Docs impact
## Verification evidence
- (step 1) `git fetch -q origin && git merge-base --is-ancestor HEAD origin/main && echo SHIPPED` → ✗ exit 1 · (no output) [ran] [tree 3316cc167cc9] [world c30dcdb9a4] (2026-11-28T06:53:54Z)
## Log
- 2026-11-26T00:05:41Z created
- 2026-11-26T00:05:44Z focused
- 2026-11-26T00:05:44Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-26T00:05:50Z guard authorization added: publish
- 2026-11-26T00:51:31Z paused: focus moved to T-6565
- 2026-11-27T12:59:25Z planning pass: scope plugin/lib/sampo/kalevala_landed.py, plugin/lib/fmkalevala_landed.py, plugin/skills/playbooks/references/release/ship-to-main.md, plugin/tests/test_kalevala_landed.py, plugin/tests/test_land_ship.py, plugin/tests/test_ship.py
- 2026-11-28T03:44:58Z lane: ~/.claude/foreman.lanes/T-6560 on foreman/T-6560
- 2026-11-28T03:44:59Z focused
- 2026-11-28T04:45:05Z lane removed: ~/.claude/foreman.lanes/T-6560; ended 2 leftover processes: bash, sleep
- 2026-11-28T06:43:06Z lane: ~/.claude/foreman.lanes/T-6560 on foreman/T-6560
- 2026-11-28T06:43:07Z focused
- 2026-11-28T07:43:17Z lane removed: ~/.claude/foreman.lanes/T-6560; ended 4 leftover processes: bash, python3, sleep
- 2026-11-28T07:43:21Z blocked: fm run: no progress in its lane (exit None)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4645 [FIX M, done, 1 steps] A train's own ship (sampo lane land: shipping on the grant) started while an earlier… — lesson: A wait that reads one writer's marker misse…
- T-2864 [CLEAN S, done, 1 steps] Ship the landed commits to main: T-2848, T-2840, T-2850, T-2853, T-2844, T-2857, T-2863, T-2858 and the CHANGELOG (user: push to main any…
- T-5938 [FEATURE S, done, 1 steps] Keep main pushed: after each post-merge verify passes in full, the land ships trunk to the remote's main itself (no hand sampo ship) — …
- decision 2026-11-17: T-4581 stays open: the ship pushed through 49c11e7a6 (T-4822), and four commits that landed while it ran (T-4823, T-4543, T-4827) wait for the next …
