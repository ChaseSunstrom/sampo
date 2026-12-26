---
id: T-5081
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T06:05:02Z
updated: 2026-11-26T01:49:35Z
review_freed: 2026-11-22T17:00:28Z
batched_in: T-6613
---
# A new Rust builder lane is held while the disk is low and the lane cargo folders are over their cap with nothing prunable, naming what frees space
## Raw request
> A new Rust builder lane is held while the disk is low and the lane cargo folders are over their cap with nothing prunable, naming what frees space
## Interpretation
Reading 1 (taken): on 2026-11-18 another project ran 10 Rust builder lanes at once with / at 20 GB free; on 2026-11-19 free space fell from 64 to 30 GB in 50 min while another project's lane cargo folders held 71 GB (cap N GB), every one used in the last hour so the cap pruned none (sampo tidy --apply freed 8.5 GB from two idle ones). Each Rust lane's target is 6-9 GB, so a launch must look at the disk. Reading 2 (ruled out): prune folders used in the last hour; that deletes a live build's target and costs a full rebuild.
## Assumptions (confidence)
## Acceptance criteria
- [ ] One check, lanes.cargo_hold(project), holds a Rust project's new builder lane on all three launch paths: sampo lane brief, sampo lane new, and the PreToolUse Agent launch of a sampo:fm-builder (hooks._pre_tool_use, the unattended path kith used on 2026-11-18). It holds when lanes.disk_level is warn (under 10% or 40 GB free) and the cargo-lanes total is over core.cargo_cap_bytes with nothing a dry prune frees, or when the level is fail (under 5 GB) whatever the cap. The refusal names free GB, the cap, each live lane folder's size and the way out (wait for a lane to land; sampo tidy --apply once a folder is an hour idle). A disk at ok, a non-Rust project, or a dry prune that would free enough passes (the last with a note naming sampo tidy --apply). — verify with `python3 plugin/tests/run.py test_lanes test_lane_brief`
- [ ] Edges fail open and are named: a folder whose mtime can't be read counts as in use; a sizing error or a dry prune past its 5 s deadline lets the launch go with a logged error; SAMPO_DISK_HOLD=off (classified in run.OPERATOR_SWITCHES) lets one launch through. A Cargo.toml at the root or one level down (a workspace member) marks a Rust project. — verify with `python3 plugin/tests/run.py test_lanes test_lane_brief test_hooks`
- [ ] A smoke test runs the real lanes.disk_level, core.cargo_cap_bytes and lanes.prune_cargo_cache(dry=True) on a temp cargo-lanes tree with real files and mtimes (only the free-space reading is injected), so the check is proved against the functions it joins, not fakes. — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1) Hold at launch: lane brief/new for a project with a Cargo.toml check doctor's disk level and a dry prune; warn level plus nothing prunable over the cap = refuse with numbers; likely outcome: launches wait until a lane lands or idles; fails if: the session launches builders without lane brief (then the guard's Agent-launch path needs the same check).
2) Use what exists: doctor.check_disk's levels, core.cargo_cap_bytes and lanes.prune_cargo_cache(dry=True) already give every number; option 1 only joins them at launch; likely outcome: a small diff; fails if: the dry prune's sizing is slow (bound it with its deadline, as tidy does).
3) Do less: a PreToolUse note on Agent launches when the disk is low; likely outcome: a session reads it; fails if: an unattended session (kith) ignores notes, as on 2026-11-18.
Choice: 1 with 2 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: brief, new and the fm-builder Agent launch each refuse a fake Rust project at warn level over the cap with every folder used in the last hour, and at fail level under the cap; ok level, a non-Rust project, a prunable folder, the override, an unreadable mtime, a sizing error and the 5 s deadline each pass as the criteria say  <- CURRENT
2. [ ] lanes.cargo_hold(project) joins disk_level, cargo_cap_bytes and prune_cargo_cache(dry=True) under a 5 s deadline; lane brief, lane new and the Agent branch of hooks._pre_tool_use (fm-builder only, after budget.check_subagent) call it
3. [ ] the refusal text: free GB, the cap, each live lane folder's size, the way out; the smoke test on a real temp tree
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:05:02Z created
- 2026-11-19T06:05:17Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_lanes test_lane_brief`
- 2026-11-19T06:44:13Z criterion 1 text: sampo lane brief and lane new refuse (hold) a Rust project's new lane when free space is under the warn level and cargo-lanes is over its cap with every folder in use, and say how much each live lane holds and what frees it; a Python project or a disk over the level is untouched → One check, lanes.cargo_hold(project), holds a Rust project's new builder lane on all three launch paths: sampo lane brief, sampo lane new, and the PreToolUse Agent launch of a sampo:fm-builder (hooks._pre_tool_use, the unattended path kith used on 2026-11-18). It holds when lanes.disk_level is warn (under 10% or 40 GB free) and the cargo-lanes total is over core.cargo_cap_bytes with nothing a dry prune frees, or when the level is fail (under 5 GB) whatever the cap. The refusal names free GB, the cap, each live lane folder's size and the way out (wait for a lane to land; sampo tidy --apply once a folder is an hour idle). A disk at ok, a non-Rust project, or a dry prune that would free enough passes (the last with a note naming sampo tidy --apply).
- 2026-11-19T06:44:23Z step 1 text: failing tests: a fake Rust project, a fake disk level and fake cargo folders (all used in the last hour) make brief/new refuse with the numbers; over the level or a non-Rust project passes → failing tests: brief, new and the fm-builder Agent launch each refuse a fake Rust project at warn level over the cap with every folder used in the last hour, and at fail level under the cap; ok level, a non-Rust project, a prunable folder, the override, an unreadable mtime, a sizing error and the 5 s deadline each pass as the criteria say
- 2026-11-19T06:44:24Z step 2 text: one check in the lane launch path (beside the existing load and builder caps) using doctor's disk level and prune_cargo_cache's dry run → lanes.cargo_hold(project) joins disk_level, cargo_cap_bytes and prune_cargo_cache(dry=True) under a 5 s deadline; lane brief, lane new and the Agent branch of hooks._pre_tool_use (fm-builder only, after budget.check_subagent) call it
- 2026-11-19T06:44:24Z step 3 text: the refusal names free GB, the cap, each live lane's folder size, and the way out (wait for a lane to land, sampo tidy --apply once a folder is an hour idle) → the refusal text: free GB, the cap, each live lane folder's size, the way out; the smoke test on a real temp tree
- 2026-11-19T06:44:26Z blocked: lane brief refused: 23 finished lanes wait unmerged (cap 20); it moves when train 7 lands
- 2026-11-22T17:00:32Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The unattended-session failure path is acknowledged but not covered. Option 1 says it "fails if the session launches builders without lane brief", and the 2026-11-18 incident (10 lanes launched at once) happened in exactly that kind of session. The acceptance criterion only tests brief/new, s…
- HIGH: The criterion does not prove the request. It only runs the unit tests, with fakes for the disk level and the cargo folders. Nothing shows the check works against the real doctor.check_disk, core.cargo_cap_bytes and prune_cargo_cache(dry=True), and the fakes could drift from their real return …
- MEDIUM: The hold condition is under-specified at the edges. "Warn level" is not tied to a threshold (warn vs. critical), and "nothing prunable" is not defined for a folder with an unknown mtime or a prune error. A hold on a wrong reading would block all launches, with no override. — Define the fail…
- MEDIUM: Reading the 2026-11-18 incident, free space was 20 GB with 10 lanes, and on 2026-11-19 it fell from 64 to 30 GB while cargo folders were over cap. The plan only fires when both conditions hold (low disk and over the cap with nothing prunable). A fleet that is under the cap but still growing…
- LOW: Detecting "Rust project" by Cargo.toml presence may miss a workspace root, or a Cargo.toml in a subdirectory. It could also hold a lane that does not build Rust. — Test a workspace layout and a Cargo.toml in a subdirectory. Decide which of those count.
- LOW: The dry prune's sizing can be slow on 71 GB of cargo folders, and the plan mentions a deadline only as a failure note, not as a step. A slow launch path could itself stall lanes. — Make the deadline a concrete part of step 2 and test the timeout path (see the fail-open point above).
Verdict: revise — the approach is sound and cheap, but it needs to cover the unattended launch path (or explicitly defer it), prove itself against the real functions, and define the boundary, error and override beh…
## Dissent
- [x] HIGH: The unattended-session failure path is acknowledged but not covered. Option 1 says it "fails if the session launches builders without lane brief", and the 2026-11-18 incident (10 lanes launched at once) happened in exactly that kind of session. The acceptance criterion only tests brief/new, s… — answered: covered: the Agent launch of an fm-builder (hooks._pre_tool_use) is a third launch path in criterion 1
- [x] HIGH: The criterion does not prove the request. It only runs the unit tests, with fakes for the disk level and the cargo folders. Nothing shows the check works against the real doctor.check_disk, core.cargo_cap_bytes and prune_cargo_cache(dry=True), and the fakes could drift from their real return … — answered: criterion 3: a smoke test on the real functions with a real temp tree
- [x] MEDIUM: The hold condition is under-specified at the edges. "Warn level" is not tied to a threshold (warn vs. critical), and "nothing prunable" is not defined for a folder with an unknown mtime or a prune error. A hold on a wrong reading would block all launches, with no override. — Define the fail… — answered: criterion 2: warn = lanes.disk_level warn; unknown mtime = in use; sizing error or 5 s deadline fails open with a logged error; SAMPO_DISK_HOLD=off overrides
- [x] MEDIUM: Reading the 2026-11-18 incident, free space was 20 GB with 10 lanes, and on 2026-11-19 it fell from 64 to 30 GB while cargo folders were over cap. The plan only fires when both conditions hold (low disk and over the cap with nothing prunable). A fleet that is under the cap but still growing… — answered: criterion 1: the fail level (under 5 GB) holds whatever the cap
- [x] LOW: Detecting "Rust project" by Cargo.toml presence may miss a workspace root, or a Cargo.toml in a subdirectory. It could also hold a lane that does not build Rust. — Test a workspace layout and a Cargo.toml in a subdirectory. Decide which of those count. — answered: criterion 2: a Cargo.toml at the root or one level down counts
- [x] LOW: The dry prune's sizing can be slow on 71 GB of cargo folders, and the plan mentions a deadline only as a failure note, not as a step. A slow launch path could itself stall lanes. — Make the deadline a concrete part of step 2 and test the timeout path (see the fail-open point above). — answered: criterion 2 and step 2: a 5 s deadline on the dry prune, tested
