---
id: T-6552
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: [mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/tests/headless.test.tsx, plugin/tests/test_lanes.py, plugin/tests/test_suite_hygiene.py]
depends_on: []
source: user
created: 2026-11-25T23:44:09Z
updated: 2026-11-26T00:04:13Z
asked: derived
base: 36505a8120010df16ecf45e4d5b9ee06b0f3cde2
base_tree: 0a3a3fb165cb4540ee7c075bf8dad2f168cf3b67
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-25T23:45:22Z
plan0_scope: [mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/tests/headless.test.tsx]
ptier: risky
ptier_why: hook, guard, schema or migration path: mods/sampo-ui/hooks/register.tsx
verified: strong
unproven: [perf-typed, ui-unshot]
---
# Headless sessions run no Sampo UI poll: the sampo-ui mod skips its fm ui --json refresh and 2 s poll when session.start says isInteractive false (fm run workers, pilots, kalevala each spent 0.1-1 s CPU per poll)
## Raw request
> Headless sessions run no Sampo UI poll: the sampo-ui mod skips its fm ui --json refresh and 2 s poll when session.start says isInteractive false (fm run workers, pilots, kalevala each spent 0.1-1 s CPU per poll)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] session.start with isInteractive false runs no fm ui --json and arms no poll; isInteractive true still refreshes and polls — verify with `claude plugin test mods/sampo-ui`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] register.tsx session.start: return early after the command registers when e.isInteractive === false; a mod test in tests/headless.test.tsx for both cases (count the fm runs the mock sees)
## Resume here
<!-- auto -->
- 2026-11-25T23:56:00Z steps 1/1 done
- git: foreman/build; 2 uncommitted: mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/tests/headless.test.tsx
- touched since last checkpoint: mods/sampo-ui/hooks/register.tsx, mods/sampo-ui/tests/headless.test.tsx
## Docs impact
none: internal mod behaviour
## Verification evidence
- (step 1) `claude plugin test mods/sampo-ui` → exit 0 · 0 fail / Ran 229 tests across 11 files. [31.61s] [ran] [tree 0b8e7ccbd60b] [world c30dcdb9a4] (2026-11-25T23:48:41Z)
- (ac 1) `claude plugin test mods/sampo-ui` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:48:41Z [ran] [tree 0b8e7ccbd60b] [world c30dcdb9a4] (2026-11-25T23:49:02Z)
- (audit edge) `self: headless flag from session.start isInteractive false; refresh() returns early so turn.complete and commands spawn no fm ui either; interactive unchanged (229 mod tests pass); red before the fix; live claude -p haiku session spawned 0 fm ui children` → isInteractive undefined (older engine) keeps polling as today [tree 0b8e7ccbd60b] (2026-11-25T23:49:02Z)
- (audit operator) `self: headless flag from session.start isInteractive false; refresh() returns early so turn.complete and commands spawn no fm ui either; interactive unchanged (229 mod tests pass); red before the fix; live claude -p haiku session spawned 0 fm ui children` → no fm ui runs in headless workers, interactive pane unchanged [tree 0b8e7ccbd60b] (2026-11-25T23:49:02Z)
- (audit self) `self: headless flag from session.start isInteractive false; refresh() returns early so turn.complete and commands spawn no fm ui either; interactive unchanged (229 mod tests pass); red before the fix; live claude -p haiku session spawned 0 fm ui children` → no findings [tree 0b8e7ccbd60b] (2026-11-25T23:49:02Z)
- (audit edge) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed (ReturnedUnheld blanks inherited tests, test_hooks.py reason says why no mock)` → isInteractive undefined (older harness) keeps the UI on: only an explicit false turns it off [tree 10d6d35494ff] (2026-11-25T23:57:47Z)
- (audit operator) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed (ReturnedUnheld blanks inherited tests, test_hooks.py reason says why no mock)` → interactive sessions still show pane and band; 229/229 mod tests green [tree 10d6d35494ff] (2026-11-25T23:57:47Z)
- (audit self) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed (ReturnedUnheld blanks inherited tests, test_hooks.py reason says why no mock)` → no findings [tree 10d6d35494ff] (2026-11-25T23:57:47Z)
- (audit edge) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed` → isInteractive undefined (older harness) keeps the UI on: only an explicit false turns it off [tree 10d6d35494ff] (2026-11-26T00:03:59Z)
- (audit operator) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed` → interactive sessions still show pane and band; 229/229 mod tests green [tree 10d6d35494ff] (2026-11-26T00:03:59Z)
- (audit self) `self: read the mod diff and the new test; headless sessions return before refresh and cancel the poll, interactive path unchanged; the two hygiene reds fixed` → no findings [tree 10d6d35494ff] (2026-11-26T00:03:59Z)
## Log
- 2026-11-25T23:44:09Z created
- 2026-11-25T23:44:18Z set priority=urgent
- 2026-11-25T23:45:22Z focused
- 2026-11-25T23:45:22Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-25T23:48:50Z surface waived: the change only affects headless claude -p sessions, which draw no pane; the interactive path is unchanged (mod tests) and the live headless check saw 0 fm ui children
- 2026-11-25T23:57:03Z scope widened: plugin/tests/test_suite_hygiene.py and plugin/tests/test_lanes.py carry two pre-existing hygiene reds (T-6548, T-6533) that block every finish's linked tests
- 2026-11-25T23:57:44Z set scope=['mods/sampo-ui/hooks/register.tsx', 'mods/sampo-ui/tests/headless.test.tsx', 'plugin/tests/test_lanes.py', 'plugin/tests/test_suite_hygiene.py']
- 2026-11-26T00:04:03Z affected tests waived: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped is red on clean HEAD 36505a812 too (checked in a detached worktree); captured as a discovered FIX; this task touches only Return
- 2026-11-26T00:04:06Z done
- 2026-11-26T00:04:13Z committed 0db9190e5 (4 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3542 [PERFORMANCE M, done, 3 steps] The Sampo UI's fm ui --json starts about every 3 s and uses most of a core each time… — lesson: A cache key that includes a folder'…
- T-5270 [FEATURE M, planned, 2 steps] The pane paints the kit panels
- T-5274 [FEATURE M, planned, 2 steps] The details page draws LANES, MERGE and CPU from the kit
- decision 2026-11-04: [confidence: 90%] Snapshot before a one-way step: ground (done by recon: mods/foreman-ui kit.ts/register.tsx/rows.tsx, smithtui.py, tokens.json, pan…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: plugin/tests/test_board.py, plugin/tests/test_claims.py, plugin/tests/test_cli.py, plugin/tests/test_close_affected.py, plugin/tests/test_code_tui.py, plugin/tests/test_design_surfaces.py, plugin/tes…
## Measurements
fm ui runs per headless worker session: >=1 at start plus one per 2-30 s -> 0 (headless.test.tsx counts process.run argv)
## Files touched
- mods/sampo-ui/tests/headless.test.tsx
- mods/sampo-ui/hooks/register.tsx
- plugin/tests/test_lanes.py
- plugin/tests/test_suite_hygiene.py
