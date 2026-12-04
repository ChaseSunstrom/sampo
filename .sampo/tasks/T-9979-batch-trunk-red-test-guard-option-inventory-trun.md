---
id: T-9979
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py]
depends_on: [T-9978]
source: user
created: 2026-12-02T08:51:18Z
updated: 2026-12-02T09:20:45Z
asked: derived
rival_at: 2026-12-02T08:54:04Z
rival_split: true
builder: 2026-12-02T09:20:45Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
inferred_deps: [T-7711, T-7850, T-7854]
inferred_why: T-7711: named in its request; T-7850: named in its request; T-7854: named in its request
---
# Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 2/2)
## Raw request
> > T-7711: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at 334865a07; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7713: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at f0c3c405f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7714: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at cda1e9f20; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7727: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at 043ee04a9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7732: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> > 
> > The repo-shape classes fail on trunk at 0e30b623f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_option_inventory.OptionInventory, test_guard_overrefusal.HeredocFilterTail, test_guard_pipes.ScriptPipeShell
> > 
> > The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> > T-7854: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, 12 left out
> > 
> > The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: do T-7711, T-7713, T-7714, T-7727, T-7732, T-7850, T-7854 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8439. The seven members are one red state reported at several SHAs (334865a07 to ae624bfa1, all 2026-11-28); the deliverable is one fix plus a record of the culprit commit. The inventory test files and fmguard.py changed again on 2026-11-30 (for example 939104701b, 294dcf4200), so the first step reads whether each red class still fails at HEAD before anything is changed. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7732: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks && python3 plugin/tests/run.py test_guard -k InterpreterWrites && python3 plugin/tests/run.py test_guard -k PluginChanges && python3 plugin/tests/run.py test_guard_overrefusal -k HeredocFilterTail && python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell`
- [ ] T-7854: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory`
- [ ] T-7727: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] Fix them or find what turned them red: the repo-shape classes of the raw request pass on trunk, and a live train lands past them and refuses only a class it turns red itself (OptionInventory, PrivateSinkInventory, StateWriteInventory, MapRoom, Unreadable, FrictionFalseBlocks, InterpreterWrites, PluginChanges, HeredocFilterTail, ScriptPipeShell) — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks && python3 plugin/tests/run.py test_guard -k InterpreterWrites && python3 plugin/tests/run.py test_guard -k PluginChanges && python3 plugin/tests/run.py test_guard_overrefusal -k HeredocFilterTail && python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write the failing tests for all seven members first, then fix the shared red classes (OptionInventory, PrivateSinkInventory, StateWriteInventory, MapRoom, Unreadable) where they are; likely outcome: most members close together, with FrictionFalseBlocks and its neighbours needing their own fixes. 2. do less: fix only the OptionInventory class that all seven share and leave the other classes red; fails if: members still refuse closes because of the other classes. 3. batch the seven members into one plan read and one commit, each with its own -k gate per step; fails if: a shared change breaks an unrelated member and the step gate misses it. Choice 1 (55%): the shared classes are the same across members, so one fix pass is cheaper, but FrictionFalseBlocks is a separate class and needs its own test. The 55% stands because the culprit and the current red state are read first (step 0), not assumed.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] 4. T-7727: Trunk red: test_guard_option_inventory.OptionInventory,…  <- CURRENT
2. [ ] 5. T-7732: Trunk red: test_guard_option_inventory.OptionInventory,…
3. [ ] 6. T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks,… (its own class, its own test)
4. [ ] 7. T-7854: Trunk red: test_guard_option_inventory.OptionInventory,… ; the full gates and the review run once at close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable` → ✗ exit 1 · Ran 7 tests in 163.9s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_revie … place_does_not_grow 49s, PrivateSinkInventory.test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper 0s; cpu 47.2 s; waited 34 s of 164 s wall for a slot (21%), 127 s summed over jobs) / FAILED (2 classes: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow, test_private_sink_inventory.PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed) [ran] [world c30dcdb9a4] (2026-12-02T09:20:00Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks && python3 plugin/tests/run.py test_guard -k InterpreterWrites && python3 plugin/tests/run.py test_guard -k PluginChanges && python3 plugin/tests/run.py test_guard_overrefusal -k HeredocFilterTail && python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell` → ✗ exit 1 · Ran 18 tests in 88.1s (1 jobs, 14 at a time; slowest: InterpreterWrites 21s; cpu 13.3 s; waited 34 s of 88 s wall for a slot (39%), 34 s summed over jobs) / FAILED (1 classes: test_guard.InterpreterWrites) [ran] [world c30dcdb9a4] (2026-12-02T09:20:00Z)
- (ac 4) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable` → ✗ exit 1 · Ran 7 tests in 163.9s (7 jobs, 14 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_revie … place_does_not_grow 49s, PrivateSinkInventory.test_the_walk_follows_a_wrap_through_an_alias_a_name_and_a_helper 0s; cpu 47.2 s; waited 34 s of 164 s wall for a slot (21%), 127 s summed over jobs) / FAILED (2 classes: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow, test_private_sink_inventory.PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed) [ran] [world c30dcdb9a4] (2026-12-02T09:20:00Z)
- (ac 5) `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable && python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks && python3 plugin/tests/run.py test_guard -k InterpreterWrites && python3 plugin/tests/run.py test_guard -k PluginChanges && python3 plugin/tests/run.py test_guard_overrefusal -k HeredocFilterTail && python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell` → ✗ exit 124 (timed out after 109.959s) · run.py: waiting for a CPU slot, 5 s / timed out after 109.959s [ran] [world c30dcdb9a4] (2026-12-02T09:20:00Z)
## Log
- 2026-12-02T08:51:18Z created
- 2026-12-02T09:20:40Z held (lead): T-9977 fixes the same trunk reds; recheck after it lands
- 2026-12-02T09:20:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9979.builder.md
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a single shared root cause turned the repo-shape inventory classes red (test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable). These tickets are …
- Second: the failures are not caused by code, but by the test environment, e.g. a file `test_private_terms.Unreadable` cannot read, an unreadable or oversized path under `.sampo/`, or a stale generated map consumed by `test_map_room.MapRoom`. The red persists across SHAs because the environment is t…
- Third: T-7850 and the wider T-7854 list (test_guard.FrictionFalseBlocks, InterpreterWrites, PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_pipes.ScriptPipeShell) are a separate regression in `plugin/lib/fmguard.py` behaviour that began at ae624bfa1. The inventory set is only a …
- Fourth: the train policy itself is the ask, i.e. make the train refuse these classes or stop reporting them. Unlikely, since the ticket says to fix them or find the culprit.
Approaches:
- Bisect: run `python3 -m pytest -q` on the five inventory classes at the oldest ticket SHA (334865a07) and walk forward to the first red commit. Note the earliest SHA across tickets and the last known green, then read that diff. This is the "find what turned them red" route and must be done first, s…
- Diff the inventories against the code: for `test_guard_option_inventory`, `test_private_sink_inventory`, and `test_state_write_inventory`, compare the declared inventory with what `plugin/lib/fmguard.py` and `plugin/lib/sampo/` now contain. Add the missing entries, or remove the new sink or write i…
- Read the error text of `test_map_room.MapRoom` and `test_private_terms.Unreadable` directly. They likely name the offending path, which tells you whether it is a map-freshness issue (regenerate it) or a file-permission or encoding issue (fix the file).
- Handle the guard behaviour failures (T-7850/T-7854) as their own change, so the inventory fix is not blocked on them.
Failure modes:
- Treating six tickets as six bugs and landing six fixes, or editing inventories to match code without checking whether the new option, sink or write was intended, which hides a real guard regression in `plugin/lib/fmguard.py`.
- Bisecting here is impossible as given: the working directory is not a git repository, so the SHAs cannot be checked out, and a bisect on a different clone may use a different map, so `test_map_room.MapRoom` can fail for reasons that do not exist on trunk.
- Fixing `test_private_terms.Unreadable` by skipping or excluding the unreadable file, which silences the check and could let private terms through.
- Folding the T-7854 "12 left out" classes into the inventory fix without seeing them, so the fix is claimed complete while unseen classes stay red, or the train refuses because a fix turned a new class red.
## Dissent
- [x] rival reading: Second: the failures are not caused by code, but by the test environment, e.g. a file `test_private_terms.Unreadable` cannot read, an unreadable or oversized path under `.sampo/`, or a stale generated map consumed by `test_map_room.MapRoom`. The red persists across SHAs because the environment is t… — answered: adopted as a check, not an assumption: step 1 reads each class error text at HEAD first, so an environment cause (unreadable path, stale map) is found there, not assumed
- [x] rival reading: Third: T-7850 and the wider T-7854 list (test_guard.FrictionFalseBlocks, InterpreterWrites, PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_pipes.ScriptPipeShell) are a separate regression in `plugin/lib/fmguard.py` behaviour that began at ae624bfa1. The inventory set is only a … — answered: adopted: step 3 reads the fmguard.py and hooks.py changes since 334865a07 as a second cause
- [x] rival reading: Fourth: the train policy itself is the ask, i.e. make the train refuse these classes or stop reporting them. Unlikely, since the ticket says to fix them or find the culprit. — answered: rejected: the ticket says fix them or find the culprit; changing what the train refuses is not the deliverable
- [x] rival approach: Bisect: run `python3 -m pytest -q` on the five inventory classes at the oldest ticket SHA (334865a07) and walk forward to the first red commit. Note the earliest SHA across tickets and the last known green, then read that diff. This is the "find what turned them red" route and must be done first, s… — answered: adopted: step 0 is the bisect, in git worktrees at each listed sha, run with plugin/tests/run.py (the repo runner, not pytest)
- [x] rival approach: Diff the inventories against the code: for `test_guard_option_inventory`, `test_private_sink_inventory`, and `test_state_write_inventory`, compare the declared inventory with what `plugin/lib/fmguard.py` and `plugin/lib/sampo/` now contain. Add the missing entries, or remove the new sink or write i… — answered: adopted: step 1 regenerates the inventory from the tree and diffs it; only entries the diff explains are updated
- [x] rival approach: Read the error text of `test_map_room.MapRoom` and `test_private_terms.Unreadable` directly. They likely name the offending path, which tells you whether it is a map-freshness issue (regenerate it) or a file-permission or encoding issue (fix the file). — answered: adopted: step 1 reads the MapRoom and Unreadable assertion text before any change
