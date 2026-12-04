---
id: T-8439
type: FIX
tier: M
status: dropped
priority: urgent
scope: [plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py]
depends_on: []
source: trunk-red
created: 2026-11-29T23:28:16Z
updated: 2026-12-02T08:51:36Z
asked: derived
batch: [T-7711, T-7713, T-7714, T-7727, T-7732, T-7850, T-7854]
planned_by: run-plan
rival_at: 2026-12-01T05:33:31Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
---
# Batch: Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option…
## Raw request
> T-7711: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 334865a07; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7713: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at f0c3c405f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7714: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at cda1e9f20; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7727: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 043ee04a9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7732: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 0e30b623f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_option_inventory.OptionInventory, test_guard_overrefusal.HeredocFilterTail, test_guard_pipes.ScriptPipeShell
> 
> The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7854: Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, 12 left out
> 
> The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: do T-7711, T-7713, T-7714, T-7727, T-7732, T-7850, T-7854 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8439. The seven members are one red state reported at several SHAs (334865a07 to ae624bfa1, all 2026-11-28); the deliverable is one fix plus a record of the culprit commit. The inventory test files and fmguard.py changed again on 2026-11-30 (for example 939104701b, 294dcf4200), so the first step reads whether each red class still fails at HEAD before anything is changed. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7711: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7713: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7714: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7727: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7732: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_private_sink_inventory -k PrivateSinkInventory && python3 plugin/tests/run.py test_state_write_inventory -k StateWriteInventory && python3 plugin/tests/run.py test_map_room -k MapRoom && python3 plugin/tests/run.py test_private_terms -k Unreadable`
- [ ] T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory && python3 plugin/tests/run.py test_guard -k FrictionFalseBlocks && python3 plugin/tests/run.py test_guard -k InterpreterWrites && python3 plugin/tests/run.py test_guard -k PluginChanges && python3 plugin/tests/run.py test_guard_overrefusal -k HeredocFilterTail && python3 plugin/tests/run.py test_guard_pipes -k ScriptPipeShell`
- [ ] T-7854: Trunk red: test_guard_option_inventory.OptionInventory,… works — verify with `python3 plugin/tests/run.py test_guard_option_inventory -k OptionInventory`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write the failing tests for all seven members first, then fix the shared red classes (OptionInventory, PrivateSinkInventory, StateWriteInventory, MapRoom, Unreadable) where they are; likely outcome: most members close together, with FrictionFalseBlocks and its neighbours needing their own fixes. 2. do less: fix only the OptionInventory class that all seven share and leave the other classes red; fails if: members still refuse closes because of the other classes. 3. batch the seven members into one plan read and one commit, each with its own -k gate per step; fails if: a shared change breaks an unrelated member and the step gate misses it. Choice 1 (55%): the shared classes are the same across members, so one fix pass is cheaper, but FrictionFalseBlocks is a separate class and needs its own test. The 55% stands because the culprit and the current red state are read first (step 0), not assumed.
## Risks and rollback
Each repo-shape class compares a committed list with the tree, so a fix that edits a list must first show, by regenerating the inventory and diffing it, that every changed entry is intended. If a mismatch traces to plugin/lib/fmguard.py or plugin/lib/sampo/hooks.py, the source is fixed to restore the intended behaviour, and the test_guard.* assertions are not loosened to match. Unreadable (test_private_terms.py:204) makes the file unreadable with chmod 0, which denies only a non-root reader; if it is red, its mode and owner are checked before any fix. No test suite is run in the planning or in step 0; each step's -k case runs at its step.
## Execution prompt
## Steps
1. [ ] 0. read-only, no test run: for each red class, read whether it still fails at HEAD by comparing its committed list or assertion with the tree (git ls-files, grep); record the culprit commit (git log --oneline 334865a07..HEAD -- plugin/lib/fmguard.py plugin/lib/sampo/hooks.py plugin/tests/test_guard_option_inventory.py plugin/tests/test_private_sink_inventory.py plugin/tests/test_state_write_inventory.py plugin/tests/test_map_room.py plugin/tests/test_private_terms.py); the culprit goes into the close  <- CURRENT
2. [ ] 1. T-7711: Trunk red: test_guard_option_inventory.OptionInventory,…  <- regenerate the inventory from the tree and diff it against the committed list; update only the entries the diff explains and confirm each is intentional; red-first cases for the rest first
3. [ ] 2. T-7713: Trunk red: test_guard_option_inventory.OptionInventory,… ; for Unreadable (test_private_terms.py:204) check the mode and owner of the state file before any fix
4. [ ] 3. T-7714: Trunk red: test_guard_option_inventory.OptionInventory,… ; if a mismatch traces to plugin/lib/fmguard.py or plugin/lib/sampo/hooks.py, fix the source and keep the test_guard.* assertions
5. [ ] 4. T-7727: Trunk red: test_guard_option_inventory.OptionInventory,…
6. [ ] 5. T-7732: Trunk red: test_guard_option_inventory.OptionInventory,…
7. [ ] 6. T-7850: Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks,… (its own class, its own test)
8. [ ] 7. T-7854: Trunk red: test_guard_option_inventory.OptionInventory,… ; the full gates and the review run once at close
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:16Z created
- 2026-11-30T02:28:18Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:31Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:58Z planning pass: scope plugin/tests/test_guard_option_inventory.py, plugin/lib/fmguard.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/selfcheck.py
- 2026-12-02T08:51:36Z dropped: split into T-9978 and T-9979 (over the 8k brief cap)
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- The five repo-shape classes (`OptionInventory`, `PrivateSinkInventory`, `StateWriteInventory`, `MapRoom`, `Unreadable`) compare a committed list against the tree. A file was added or removed without updating the list, or the list was edited by hand. The same set fails across many SHAs, which points…
- The inventory tests are right and a source change broke the guard surface. `test_guard.FrictionFalseBlocks`, `InterpreterWrites`, and `PluginChanges` exercise `plugin/lib/fmguard.py`, the most-changed file, so a regression there would make them red. This fits the T-7850 and T-7854 tickets, which ad…
- The ten tickets are one red state reported at different SHAs. The deliverable is one fix plus the culprit commit, not ten separate changes.
- `test_private_terms.Unreadable` depends on the environment (file mode, owner, or encoding under `/run/user/1000`) rather than repo content. It may fail only in this sandbox.
Approaches:
- Run `python3 -m pytest -q` and `python3 plugin/tests/run.py` at HEAD `30cfae75` to confirm the failing set matches the tickets. Read each inventory class's assertion to see whether it compares a hardcoded list or a glob.
- Regenerate the inventory from the tree and diff it against the committed list. Update only the entries the diff explains, and confirm each one is intentional before changing it.
- If an inventory mismatch traces to `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`, fix the source so the intended behaviour is restored. Keep the `test_guard.*` assertions as they are.
- To find the culprit, check out each listed SHA and run the failing classes in order. The working directory is not a git repo, so the checkout has to be a fresh clone.
Failure modes:
- The working directory is not a git repo, so `git bisect` and `git show` on `334865a07`, `f0c3c405f`, `cda1e9f20`, `043ee04a9`, `0e30b623f`, and `ae624bfa1` fail here. Without a clone the culprit can't be named.
- Updating the inventory to match the current tree hides an unintended file addition, and the guard file `plugin/lib/fmguard.py` may have gained an option the inventory test was meant to catch.
- Loosening `test_guard.FrictionFalseBlocks`, `InterpreterWrites`, or `PluginChanges` to pass weakens the guard. Fix the source instead.
- The live train refuses only classes it turns red itself. A fix that passes `pytest` may still fail under `plugin/tests/run.py` or in a different working directory, so run both gates before calling it green.
## Dissent
- [x] rival reading: **One shared root cause across all seven tickets (likeliest).** The same five repo-shape classes fail at five different trunk SHAs (334865a07 → 0e30b623f → ae624bfa1). That pattern fits one landed change that all of them read. Examples: a new or renamed file under `plugin/` or `.sampo/`, or a non-U… — answered: adopted: five repo-shape classes failing at five different SHAs fits one shared input, so reproduce first to confirm before any per-class fix. Rival: **One shared root cause across all seven tickets …
- [x] rival reading: **The inventories are genuinely stale.** Commits added real entries that their inventories never recorded: — answered: adopted: some baselines may really be stale, and each new entry needs a real check before it is recorded. Rival: **The inventories are genuinely stale.** Commits added real entries that their invento…
- [x] rival reading: guard options in `plugin/lib/fmguard.py` — answered: adopted: the guard-option classes are a place the failing assertions may point to, so this is checked during reproduction. Rival: guard options in `plugin/lib/fmguard.py`
- [x] rival reading: state writes in `plugin/lib/sampo/lanes.py` and `core.py` — answered: adopted: state-write classes are a place the failing assertions may point to, so this is checked during reproduction. Rival: state writes in `plugin/lib/sampo/lanes.py` and `core.py`
- [x] rival approach: **Reproduce first.** Run `python3 plugin/tests/run.py` restricted to the listed classes at HEAD ea2d12bd, not the stale SHAs. If every assertion names the same path or helper, fix that single input or walker. Then close the duplicate tickets against T-7711. — answered: adopted: reproducing at HEAD ea2d12bd is the first step of the plan, and duplicates are closed against T-7711 after the cause is known. Rival: **Reproduce first.** Run `python3 plugin/tests/run.py` r…
- [x] rival approach: **Bisect.** Run `git bisect` from the last green trunk commit to 334865a07, using only the five shape classes as the predicate. Then bisect separately to ae624bfa1 using the T-7850 guard classes. — answered: rejected: bisecting five SHAs and then a second range is costly. Reproduce first, and bisect only if reproduction shows no common path. Rival: **Bisect.** Run `git bisect` from the last green trunk c…
- [x] rival approach: **For real inventory drift, update each baseline by hand.** Check every new entry, for example that a new state write really belongs in the allowlist. Do not regenerate the baselines wholesale. — answered: adopted: each new baseline entry is checked by hand, and the baselines are not regenerated wholesale. Rival: **For real inventory drift, update each baseline by hand.** Check every new entry, for exa…
- [x] rival approach: **For the guard group,** diff `fmguard.py` (one of the most-changed files) across the bisected commit. Restore the heredoc, pipe and interpreter-write handling that the tests pin down. — answered: adopted: the heredoc, pipe and interpreter-write handling is pinned by the guard tests, so restoring it from the bisected diff is the guard-group fix. Rival: **For the guard group,** diff `fmguard.py…
- [x] rival reading: The five repo-shape classes (`OptionInventory`, `PrivateSinkInventory`, `StateWriteInventory`, `MapRoom`, `Unreadable`) compare a committed list against the tree. A file was added or removed without updating the list, or the list was edited by hand. The same set fails across many SHAs, which points… — answered: adopted: step 0 reads whether each red class still fails at HEAD by comparing its committed list with the tree, and the culprit search covers plugin/lib/fmguard.py and plugin/lib/sampo/hooks.py since…
- [x] rival reading: The inventory tests are right and a source change broke the guard surface. `test_guard.FrictionFalseBlocks`, `InterpreterWrites`, and `PluginChanges` exercise `plugin/lib/fmguard.py`, the most-changed file, so a regression there would make them red. This fits the T-7850 and T-7854 tickets, which ad… — answered: adopted: step 0 reads whether each red class still fails at HEAD by comparing its committed list with the tree, and the culprit search covers plugin/lib/fmguard.py and plugin/lib/sampo/hooks.py since…
- [x] rival reading: The ten tickets are one red state reported at different SHAs. The deliverable is one fix plus the culprit commit, not ten separate changes. — answered: adopted in part: the plan's batch has seven members, not ten (T-7711, T-7713, T-7714, T-7727, T-7732, T-7850, T-7854), and the one fix plus the culprit record is now step 0 (the culprit goes into the…
- [x] rival reading: `test_private_terms.Unreadable` depends on the environment (file mode, owner, or encoding under `/run/user/1000`) rather than repo content. It may fail only in this sandbox. — answered: adopted: step 2 checks Unreadable's mode and owner before any fix: test_private_terms.py:204 makes the state file unreadable with chmod 0, which denies only a non-root reader, so an environment fact …
- [x] rival approach: Run `python3 -m pytest -q` and `python3 plugin/tests/run.py` at HEAD `30cfae75` to confirm the failing set matches the tickets. Read each inventory class's assertion to see whether it compares a hardcoded list or a glob. — answered: rejected: the brief for this planning forbids test runs and the machine is loaded; the planning reads the assertions and the committed lists (step 0), and each -k case runs at its own step.
- [x] rival approach: Regenerate the inventory from the tree and diff it against the committed list. Update only the entries the diff explains, and confirm each one is intentional before changing it. — answered: adopted: step 1 regenerates the inventory from the tree and diffs it against the committed list, updating only the entries the diff explains.
- [x] rival approach: If an inventory mismatch traces to `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`, fix the source so the intended behaviour is restored. Keep the `test_guard.*` assertions as they are. — answered: adopted: step 3 and the risks line keep the test_guard.* assertions as they are and fix the source in plugin/lib/fmguard.py or plugin/lib/sampo/hooks.py if a mismatch traces there.
- [x] rival approach: To find the culprit, check out each listed SHA and run the failing classes in order. The working directory is not a git repo, so the checkout has to be a fresh clone. — answered: rejected: ~/.claude/foreman is a git repository (git rev-parse --is-inside-work-tree is true) and the listed SHAs resolve (git cat-file), so step 0 reads each tree with git log and git show…
