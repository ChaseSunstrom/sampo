---
id: T-8397
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/sinks.py, plugin/lib/sampo/new.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:27Z
updated: 2026-12-03T06:38:52Z
asked: derived
batch: [T-7180, T-7183]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_sinks]
lane_branch: foreman/T-8397
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:29:50Z
plan0_scope: [plugin/lib/sampo/sinks.py, plugin/lib/sampo/new.py]
builder_model: haiku
paused_tree: 7cf04cf8a512252b34b5a3b629259058d38d3f3a
run_kept: ~/.claude/foreman.lanes/T-8397
parked_tip: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
parked_for: T-9550
---
# Batch: The sink walk misses the mkstemp plus o…; fm new tool|skill writes into the user'…
## Raw request
> T-7180: FIX: the sink walk misses the mkstemp plus os.fdopen write idiom (T-5033 adversary, verified): tempfile.mkstemp(dir=root) then os.fdopen(fd,'w').write(body) is never a sink. Add the branch, then review the eight fdopen sites it flags (edit, new, release, smith, core, cli, py)
> T-7183: FIX: fm new tool|skill writes into the user's project (new.py:285-303, 432) and the walk does not treat it as repo-bound (T-5033 intent). Mark the scaffold base repo-bound, then route or list the sites
## Interpretation
Reading 1: do T-7180, T-7183 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8397. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7180: The sink walk misses the mkstemp plus os.fdopen write idiom (T-5033 adversary,… works — verify with `python3 -m unittest plugin.tests.test_sink_walk -k T7180 2>&1 | grep -qx OK`
- [ ] T-7183: fm new tool|skill writes into the user's project (new.py:285-303, 432) and the walk does… works — verify with `python3 -m unittest plugin.tests.test_sink_walk -k T7183 2>&1 | grep -qx OK`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing sink walk with one branch for tempfile.mkstemp(dir=...) followed by os.fdopen(fd,'w').write, fails if: the walk tracks only direct open() calls and the fd flow needs a small dataflow step; likely outcome: one new branch plus a review of the eight flagged fdopen sites. 2. do less: add an allowlist of the eight known fdopen sites without changing the walk, fails if: a ninth site appears and is missed again; likely outcome: the gap reopens on the next edit. 3. replace the walk with a full taint analysis, fails if: it takes longer than this batch and changes unrelated findings; likely outcome: scope creep. Choice 1 (70%): a branch in the existing walk closes the idiom at its source. For T-7183, mark the scaffold base as repo-bound and route or list new.py:285-303 and 432 in the same walk. Runner: python3 -m unittest form from the listed verify commands; plugin.tests.test_sink_walk is new and its name must be confirmed on the plan read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-8.md, plugin/lib/sampo/cli.py, plugin/tests/test_sinks.py, MASTER.md, plugin/lib/fmsinks.py.
## Execution prompt
## Steps
1. [x] T-7180: The sink walk misses the mkstemp plus os.fdopen write idiom (T-5033 adversary,…
2. [x] T-7183: fm new tool|skill writes into the user's project (new.py:285-303, 432) and the walk does…
## Resume here
<!-- auto -->
- 2026-11-30T06:39:50Z steps 2/2 done
- git: foreman/T-8397; 2 uncommitted: plugin/lib/sampo/new.py, plugin/tests/test_private_sink_inventory.py
- touched since last checkpoint: plugin/lib/sampo/new.py, plugin/tests/test_private_sink_inventory.py
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && PYTHONPATH=../lib python3 -m unittest test_private_sink_inventory.PrivateSinkInventory.test_a_mkstemp_then_fdopen_write_is_a_sink_by_the_folder_it_is_made_in test_private_sink_inventory.PrivateSinkInventory.test_a_synthetic_unwrapped_sink_is_caught` → exit 0 · Ran 2 tests in 0.004s / OK [ran] [tree 7cf04cf8a512] [world c30dcdb9a4] (2026-11-30T06:39:31Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib python3 -m unittest test_private_sink_inventory.PrivateSinkInventory.test_fm_new_writes_into_the_folder_the_user_gave_are_repo_bound_and_listed test_scaffold` → exit 0 · Ran 15 tests in 7.913s / OK [ran] [tree 7cf04cf8a512] [world c30dcdb9a4] (2026-11-30T06:39:50Z)
## Log
- 2026-11-29T23:27:27Z created
- 2026-11-30T05:37:13Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:37:46Z planning pass: scope plugin/lib/sampo/sinks.py, plugin/lib/sampo/new.py
- 2026-11-30T06:29:48Z lane: ~/.claude/foreman.lanes/T-8397 on foreman/T-8397
- 2026-11-30T06:29:50Z focused
- 2026-11-30T06:29:50Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:38:10Z scope widened to plugin/tests/test_private_sink_inventory.py (the T-5033 write-site walk T-7180 names; the planning scope had the destructive sinks file) and plugin/lib/sampo/new.py
- 2026-11-30T06:41:02Z blocked: Both batched items are fixed and their step tests pass (T-7180: mkstemp+fdopen write detected, target = mkstemp dir; T-7183: fm new scaffold writes repo-bound by repo_root and listed in REVIEWED_UNROUTED). The class gates stay red at HEAD and are not caused by this change: test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed fails on custompanels.py _edit and cmd_board (unrouted, unreviewed); test_the_target_the_walk_cannot_place_does_not_grow counts 245 against cap 242 (HEAD 246). Raising the cap is forbidden by its own comment and custompanels belongs to another owner. Also the planning verify 'python3 -m unittest plugin.tests.test_sinks' fails from repo root (needs plugin/tests cwd with PYTHONPATH=../lib), and the criterion check 'plugin.tests.test_sink_walk' does not exist. Needs an owner decision on custompanels routing/review and the ratchet. No commit made.
- 2026-12-03T06:36:31Z lane removed: ~/.claude/foreman.lanes/T-8397 (branch foreman/T-8397 kept: not merged)
- 2026-12-03T06:38:52Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8275 [FIX M, done, 2 steps] Batch: A task whose fix lives in a sibling rep…; Scope map freshness: _map_links compare… — lesson: A bare .. scope entry matched every ../…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_sinks.py
