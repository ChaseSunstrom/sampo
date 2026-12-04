---
id: T-6613
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_cargo_lanes.py, plugin/tests/test_cargo_disk.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:35Z
updated: 2026-12-03T12:49:44Z
asked: derived
batch: [T-3146, T-4474, T-5081, T-5305, T-5309, T-5760, T-6340, T-6346]
inferred_deps: [T-5007, T-5731]
inferred_why: T-5007: named in its request; T-5731: named in its request
planned_by: run-plan
rival_at: 2026-12-03T05:21:08Z
rival_split: true
---
# Batch: fm lane merge says 'fm lane new ID re-a…; A recovery brief tells a builder to git…; A new Rust builder lane is h…
## Raw request
> T-3146: fm lane merge says 'fm lane new ID re-attaches its kept branch X' when a held lane's worktree is gone, but lane new creates a fresh branch foreman/ID from main and drops the builder's work from the lane (T-3053, 2026-11-05; recovered by merging the kept branch into the new lane); lane new must check out the kept lane_branch, and T-3047 and T-3034's lane new printed nothing
> T-4474: A recovery brief tells a builder to git merge trunk or an earlier branch, which the builder contract forbids; the T-4295 builder raised a flag and left the merge to the main thread: the brief should say the main thread merges, or recover should do the merge before it briefs
> T-5081: A new Rust builder lane is held while the disk is low and the lane cargo folders are over their cap with nothing prunable, naming what frees space
> T-5305: Rust builder lanes launch whatever the disk says: on 2026-11-18 kith ran 10 at once with / at 20 GB free (98%) - 88 GB in cache/cargo-lanes, every folder used in the last hour so the 40 GB cap could prune none, plus ~19 GB of ./target second copies. lane brief/new should hold a new Rust lane when disk_level is warn and the cargo folders are over their cap with nothing prunable, naming what frees space
> T-5309: Merged lanes never get removed when they hold Sampo's own built fast binary: lanes._is_cache doesn't count plugin/native/sampo-fast, .sha256, .src and .sampo-fast-* (gitignored build output) as a cache, so land --merged keeps each merged lane ('its lane stays: has ignored files'); 100 such lines in land.log, 51 lanes holding 7.3 GB
> T-5760: Recover briefs tell builders to merge the old lane branch and foreman/build in their Resume section, but the builder contract forbids merging another branch, so builders re-author from scratch (T-3857 and T-5007 said so on 2026-11-21); and 30 parallel recovery builders refuse each other's file leases (they share the main session id), so most stop blocked on an andon
> T-6340: A second sampo lane resume of the same task before its builder starts drops the brief's Resume section: on 2026-11-25 T-5731 was resumed on Sonnet, then again with --model haiku; the second brief named no branch, so the builder started from main without the lane's code (its prior work sat on worktree-agent-a398… at 75777a7dd)
> T-6346: A builder's cargo build inside its lane (plugin/native/target, git-ignored) leaves hard-linked build files, and the pilot then refuses every fix round ('has several hard links'): on 2026-11-25 T-6308's round was skipped this way; lanes build Rust into a target dir outside the lane (CARGO_TARGET_DIR per lane under the cache), or the pilot removes a lane's ignored cargo target dir before its scan
## Interpretation
Reading 1: do T-3146, T-4474, T-5081, T-5305, T-5309, T-5760, T-6340, T-6346 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6613. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3146: fm lane merge says 'fm lane new ID re-attaches its kept branch X' when a held lane's… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-4474: A recovery brief tells a builder to git merge trunk or an earlier branch, which the… works — verify with `python3 plugin/tests/run.py test_lane_brief`
- [ ] T-5081: One check, lanes.cargo_hold(project), holds a Rust project's new builder lane on all three launch paths: sampo lane brief, sampo lane new, and the PreToolUse Agent launch of a sampo:fm-builder (hooks._pre_tool_use, the unattended path kith used on 2026-11-18). It holds when lanes.disk_level is warn (under 10% or 40 GB free) and the cargo-lanes total is over core.cargo_cap_bytes with nothing a dry prune frees, or when the level is fail (under 5 GB) whatever the cap. The refusal names free GB, the cap, each live lane folder's size and the way out (wait for a lane to land; sampo tidy --apply once a folder is an hour idle). A disk at ok, a non-Rust project, or a dry prune that would free enough passes (the last with a note naming sampo tidy --apply). — verify with `python3 plugin/tests/run.py test_lanes test_lane_brief`
- [ ] T-5081: Edges fail open and are named: a folder whose mtime can't be read counts as in use; a sizing error or a dry prune past its 5 s deadline lets the launch go with a logged error; SAMPO_DISK_HOLD=off (classified in run.OPERATOR_SWITCHES) lets one launch through. A Cargo.toml at the root or one level down (a workspace member) marks a Rust project. — verify with `python3 plugin/tests/run.py test_lanes test_lane_brief test_hooks`
- [ ] T-5081: A smoke test runs the real lanes.disk_level, core.cargo_cap_bytes and lanes.prune_cargo_cache(dry=True) on a temp cargo-lanes tree with real files and mtimes (only the free-space reading is injected), so the check is proved against the functions it joins, not fakes. — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-5305: Rust builder lanes launch whatever the disk says: on 2026-11-18 kith ran 10 at once with… works — verify with `python3 plugin/tests/run.py test_lanes test_lane_brief`
- [ ] T-5309: Merged lanes never get removed when they hold Sampo's own built fast binary:… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-5760: Recover briefs tell builders to merge the old lane branch and foreman/build in their… works — verify with `python3 plugin/tests/run.py test_lane_brief`
- [ ] T-6340: resuming a lane twice before a builder starts keeps the Resume section naming the same branch and tip — verify with `python3 plugin/tests/run.py test_lanes -k ResumeTwiceKeepsBranch`
- [ ] T-6346: a lane whose builder ran cargo check gets its fix round; no hard-linked build file stays in the lane — verify with `python3 plugin/tests/run.py test_lanepilot -k CargoTargetOutside`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member where its code already lives (the lanes and hooks modules for T-3146, T-5081, T-5305 and T-5309; the recover brief code for T-4474 and T-5760; the resume code for T-6340; lanes.lane_env for T-6346) and gate them in one run; fails if: edits to the shared lanes module collide across members, so the diffs must be read together before the one gate. 2. do less: close T-5081 and T-5305 alone and defer the other six; likely outcome: the open six keep their known faults, and the batch saves little. 3. one task per member: each gets its own plan read, gate and review; likely outcome: eight plan reads and reviews for changes that touch the same few modules, costing more than the batch saves. Choice 1 (70%): the members share the lanes module, so one gate and one review is cheaper than eight, with the collision risk named above.
## Risks and rollback
A shared change in the lanes or hooks code can break the launch path for every builder at once, including the unattended Agent launch kith used. The disk hold could refuse healthy launches, or let a Rust lane through at fail level if the fail-open edges misfire. Undo: revert the batch commit as one, since all members land together; SAMPO_DISK_HOLD=off lets a blocked launch through without a code revert. A wrong branch fix in the resume or recover brief can misname a branch, so reverting the commit restores the previous brief text.
## Execution prompt
## Steps
1. [ ] T-3146: fm lane merge says 'fm lane new ID re-attaches its kept branch X' when a held lane's…  <- CURRENT
2. [ ] T-4474: A recovery brief tells a builder to git merge trunk or an earlier branch, which the…
3. [ ] T-5081: failing tests: brief, new and the fm-builder Agent launch each refuse a fake Rust project at warn level over the cap with every folder used in the last hour, and at fail level under the cap; ok level, a non-Rust project, a prunable folder, the override, an unreadable mtime, a sizing error and the 5 s deadline each pass as the criteria say
4. [ ] T-5081: lanes.cargo_hold(project) joins disk_level, cargo_cap_bytes and prune_cargo_cache(dry=True) under a 5 s deadline; lane brief, lane new and the Agent branch of hooks._pre_tool_use (fm-builder only, after budget.check_subagent) call it
5. [ ] T-5081: the refusal text: free GB, the cap, each live lane folder's size, the way out; the smoke test on a real temp tree
6. [ ] T-5305: Rust builder lanes launch whatever the disk says: on 2026-11-18 kith ran 10 at once with…
7. [ ] T-5309: Merged lanes never get removed when they hold Sampo's own built fast binary:…
8. [ ] T-5760: Recover briefs tell builders to merge the old lane branch and foreman/build in their…
9. [ ] T-6340: test-first: ResumeTwiceKeepsBranch red on trunk
10. [ ] T-6340: resume carries the previous resume branch and tip forward when the lane has no builder start since
11. [ ] T-6346: test-first: CargoTargetOutside red on trunk
12. [ ] T-6346: lane env sets CARGO_TARGET_DIR outside the worktree (lanes.lane_env), and the pilot's scan skips nothing else
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:35Z created
- 2026-12-01T03:23:15Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_cargo_lanes.py', 'plugin/tests/test_cargo_disk.py', 'plugin/tests/test_lanes.py']
- 2026-12-03T05:18:45Z planning pass: wrote approach, criteria, risks from one model call
- 2026-12-03T12:49:44Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FIX: lanes.py:11290 _pm_off_trunk gives None on a transient git failure, so the else branch marks a pending merge that is still on trunk as reverted with no reopen or verify (pre-existing, found in T-8369 review) (f-95ad9596 discovered)
- [ ] FIX: plugin/lib/sampo/core.py _in_a_worktree duplicates the git worktree list parser that core.py:10382, lanes.py:550 and fits/big/landlock also carry; one shared helper (f-7fafda4d discovered)
- [ ] FIX: FIX: 4 test_lanes.py tests red on cb54c0e0bd (pre-existing, not from T-6675): test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, RecoverAfterStop::test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_… (f-0e095df3 discovered) — whole text: audits/T-6613.finding-0e095df3.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A batch of eight lane-lifecycle defects, each fixed in `plugin/lib/sampo/lanes.py` (plus the brief, recover, CLI and pilot callers), with duplicates merged: T-3146, T-6340 and T-5760 (prior work lost on re-attach or resume); T-4474 and T-5760 (briefs ordering forbidden merges); T-5081 and T-5305 (d…
- Eight independent tickets, each needing its own change and proof. This includes T-3146's silent `lane new` (T-3047, T-3034) and T-5760's second half, where 30 recovery builders refuse each other's file leases under one session id.
- Only the headline lines are in scope. The extras (`./target` second copies, silent output, lease collisions) are evidence or follow-ups. This is the weakest reading, since each extra describes a real loss or block.
- The old names in the tickets (`fm lane`, `foreman/ID`, `foreman/build`) may be historical. The fix targets the current `sampo lane` and its branch prefix, while still finding kept legacy `foreman/*` branches.
Approaches:
- **One shared start point (recommended):** `lane new`, `brief`, `resume` and `recover` all resolve the recorded `lane_branch` (or kept `worktree-agent-*` branch) through one function in `lanes.py`. The worktree is created at that branch, and the Resume section is derived from persisted task state, n…
- **Merge in the harness:** `recover` merges the old branch or trunk into the new lane before briefing, and aborts and reports on conflict. The brief then says the work is already present and contains no merge instruction. The alternative, "main thread merges", is a smaller change but leaves 30 recov…
- **Disk and build output:** one admission check, used by both `brief` and `new`, holds Rust lanes when `disk_level` is warn or worse, the cargo folders exceed the cap and the prune candidates are empty. Set a per-lane `CARGO_TARGET_DIR` under `cache/cargo-lanes`, so the prune and cap see it and no h…
- **Narrow alternative for T-6346:** the pilot deletes the git-ignored `plugin/native/target` before its scan. This also handles lanes that already exist, which an environment variable does not. The hard-link refusal itself should stay.
Failure modes:
- **Branch re-attach:**
- `lane new` still runs `worktree add -b foreman/ID main` when `lane_branch` is missing or stale, or overwrites `lane_branch` with the fresh branch, so a second resume (T-6340) loses the work again.
- The kept branch may still be registered to a vanished worktree and need pruning.
- If the branch is truly gone, silently falling back to main repeats the bug.
## Dissent
- [ ] rival reading: A batch of eight lane-lifecycle defects, each fixed in `plugin/lib/sampo/lanes.py` (plus the brief, recover, CLI and pilot callers), with duplicates merged: T-3146, T-6340 and T-5760 (prior work lost on re-attach or resume); T-4474 and T-5760 (briefs ordering forbidden merges); T-5081 and T-5305 (d…
- [ ] rival reading: Eight independent tickets, each needing its own change and proof. This includes T-3146's silent `lane new` (T-3047, T-3034) and T-5760's second half, where 30 recovery builders refuse each other's file leases under one session id.
- [ ] rival reading: Only the headline lines are in scope. The extras (`./target` second copies, silent output, lease collisions) are evidence or follow-ups. This is the weakest reading, since each extra describes a real loss or block.
- [ ] rival reading: The old names in the tickets (`fm lane`, `foreman/ID`, `foreman/build`) may be historical. The fix targets the current `sampo lane` and its branch prefix, while still finding kept legacy `foreman/*` branches.
- [ ] rival approach: **One shared start point (recommended):** `lane new`, `brief`, `resume` and `recover` all resolve the recorded `lane_branch` (or kept `worktree-agent-*` branch) through one function in `lanes.py`. The worktree is created at that branch, and the Resume section is derived from persisted task state, n…
- [ ] rival approach: **Merge in the harness:** `recover` merges the old branch or trunk into the new lane before briefing, and aborts and reports on conflict. The brief then says the work is already present and contains no merge instruction. The alternative, "main thread merges", is a smaller change but leaves 30 recov…
- [ ] rival approach: **Narrow alternative for T-6346:** the pilot deletes the git-ignored `plugin/native/target` before its scan. This also handles lanes that already exist, which an environment variable does not. The hard-link refusal itself should stay.
