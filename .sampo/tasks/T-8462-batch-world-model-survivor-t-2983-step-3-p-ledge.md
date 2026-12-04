---
id: T-8462
type: RESEARCH
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/ledger.py, plugin/tests/test_models.py, plugin/tests/test_ledger_kinds.py, plugin/tests/test_world_model_survivor.py, plugin/tests/test_ledger_person_label.py, research/models/survivor_lib.py, research/models/ledger_surprise.py, research/models/person_label.py, research/T-2983-world-model-survivor.md, research/T-2983-ledger-person-label.md, research/models/T-2983-world-model-survivor.txt, research/models/T-2983-ledger-person-label.txt]
depends_on: []
source: followup
created: 2026-11-29T23:28:42Z
updated: 2026-11-30T19:23:49Z
asked: derived
batch: [T-8220, T-8221]
inferred_deps: [T-2983]
inferred_why: T-2983: named in its request
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_visual_variety -k VisualVarietyNoRepeat, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: 2da332f03226f3dabf3baadd88f3dd939047951a
base_tree: ed317f39124c4dd158fcb9e87c6e2193b95268b5
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-30T17:32:48Z
plan0_scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/ledger.py, plugin/tests/test_models.py, plugin/tests/test_ledger_kinds.py]
builder_model: haiku
review_tree: 7ae249d11ce6
changes_asked: af346ac962e2242db
changes_asked_at: 2026-11-30T17:42:08Z
changes_asked_tree: e21e9cfe5ec0
ptier: normal
ptier_why: claimed M; 9 files; 507 changed lines; no linked test for research/models/ledger_surprise.py, research/models/person_label.py, research/models/survivor_lib.py
verified: strong
unproven: [meaning, research-uncited]
pilot_for: tip:75ab24c5b462f99d1d20cd64c836a5b159c456e2
deferred_to: T-8977
deferred_tree: 7ae249d11ce6
reviewed_tip: daf8f07478287abfe18003bd922d0d5d19d26455
accepted_tip: daf8f07478287abfe18003bd922d0d5d19d26455
accepted_at: 1796061608.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:75ab24c5b462f99d1d20cd64c836a5b159c456e2
pilot_done_tip: 75ab24c5b462f99d1d20cd64c836a5b159c456e2
pilot_done_at: 2026-11-30T18:00:12Z
builder_returned: 2026-11-30T18:26:40Z
returned_tip: daf8f07478287abfe18003bd922d0d5d19d26455
lane_stop: merged 2026-11-30T18:59:35Z
---
# Batch: World model survivor (T-2983 step 3): p…; Ledger surprise needs a person-only lab…
## Raw request
> T-8220: world model survivor (T-2983 step 3): predict exam tool-call failures at 0.85 balanced accuracy; test whether it gates or rehearses a plan. Modelling result text is not measured yet. Criteria: a rehearsal kill test on held-out runs, +15 points over majority in balanced accuracy again, and a use-case that acts before a call
> (a follow-up captured on T-2983)
> T-8221: ledger surprise needs a person-only label (T-2983 step 2): the 0.69 precision is a 1.13x lift over a 0.61 base rate; the label is file-overlap re-fixes, not a person's revert. Criteria: a label from human reverts only, precision at 10% recall at least 0.5 over base rate + 0.2
> (a follow-up captured on T-2983)
## Interpretation
Reading 1: do T-8220, T-8221 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8462. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8220: World model survivor (T-2983 step 3): predict exam tool-call failures at 0.85 balanced… works — verify with `python3 -m unittest plugin.tests.test_world_model_survivor -k rehearsal`
- [x] T-8221: Ledger surprise needs a person-only label (T-2983 step 2): the 0.69 precision is a 1.13x… works — verify with `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one batch with one shared plan read and one gate run, each member keeping its own test module; fails if: none of the three listed runners covers world model survivor or ledger label tests, so the two new modules (test_world_model_survivor and test_ledger_person_label) must be created in the first step before any criterion can run. 2. do less: take T-8220 alone and defer T-8221; likely outcome: T-8221 stays open and the T-2983 chain stalls at step 2. 3. one commit per member: likely outcome: four review and gate cycles instead of one, which costs more than the batch. Choice 1 (65%): the batch matches Reading 1, the shared gate is cheaper, and the runner gap is handled by creating the two test modules first.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_claude_gate.py, plugin/lib/sampo/smith.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/louhi.py; past FIXes T-6677, T-7781.
## Execution prompt
## Steps
1. [x] T-8220: World model survivor (T-2983 step 3): predict exam tool-call failures at 0.85 balanced…
2. [x] T-8221: Ledger surprise needs a person-only label (T-2983 step 2): the 0.69 precision is a 1.13x…
## Resume here
<!-- auto -->
- 2026-11-30T17:42:50Z steps 2/2 done
- git: foreman/T-8462; 9 uncommitted: research/models/ledger_surprise.py, plugin/tests/test_ledger_person_label.py, plugin/tests/test_world_model_survivor.py, research/T-2983-ledger-person-label.md, research/T-2983-world-model-survivor.md, research/models/T-2983-ledger-person-label.txt, research/models/T-2983-world-model-survivor.txt, research/models/person_label.py, research/models/survivor_lib.py
- touched since last checkpoint: plugin/tests/test_ledger_person_label.py, research/models/person_label.py
## Docs impact
research/T-2983-world-model-survivor.md and research/T-2983-ledger-person-label.md updated with the regenerated outputs; no user-facing docs changed (research only)
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_world_model_survivor -k rehearsal` → exit 0 · Ran 5 tests in 3.5s (1 jobs, 16 at a time; slowest: WorldModelRehearsal 0s; cpu 1.3 s) / OK [ran] [tree 14322c1d1945] [world c30dcdb9a4] (2026-11-30T17:37:34Z)
- (step 2) `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: PersonOnlyLabel 0s; cpu 1.2 s) / OK [ran] [tree e21e9cfe5ec0] [world c30dcdb9a4] (2026-11-30T17:37:46Z)
- (ac 2) `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only 2>&1 | tail -3` → exit 0 · Ran 6 tests in 0.000s / OK [ran] [tree 03691fdeaaa2] [world c30dcdb9a4] (2026-11-30T17:43:42Z)
- (step 1) `python3 -m unittest plugin.tests.test_world_model_survivor -k rehearsal` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 16 at a time; slowest: WorldModelRehearsal 0s; cpu 1.3 s) / OK [ran] [tree daf85dc57211] [world c30dcdb9a4] (2026-11-30T17:45:52Z)
- (step 2) `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: PersonOnlyLabel 0s; cpu 1.3 s) / OK [ran] [tree daf85dc57211] [world c30dcdb9a4] (2026-11-30T17:45:55Z)
- (audit intent) `Read the T-8220 and T-8221 briefs against the printed numbers and the results notes` → Criteria met on literal bars: T-8220 SURVIVES (bacc 0.853 vs 0.500 majority, +35.3 over +15; lift 4.65x over 2x; 342 held-out failures over 30). It is a pre-call gate, not a rehearsal simulator; the note says so. Reviewer SURVIVES-wording finding kept as caveated. T-8221 NOT-YET (underpowered): 17 human reverts, 2 in test, 10 needed; not claimed as no signal. [tree daf85dc57211] (2026-11-30T17:46:34Z)
- (audit edge) `Each reviewer edge case plus the revert-filter edge: hand revert logged by lane_reopened_by_revert kept as human; red-after-merge reopen stays automatic; trunk ref with main fallback; git timeout and GIT_* stripped; non-object JSON skipped; empty or one-class train raises; split by run hash before fitting` → Each has a test or a run: test_person_only_label_keeps_a_hand_revert..., the person_only and rehearsal suites (6 and 5 OK), a byte-identical world-model regeneration, the regenerated person-label report. [tree daf85dc57211] (2026-11-30T17:46:35Z)
- (audit adversary) `Exec, path and input surfaces: git via list-argument subprocess (no shell), fixed ref string, timeout, GIT_* stripped; ledger and event files are local state, parse errors skipped, non-object lines skipped; revert-sha prefix match, short shas 7+ hex only` → No shell, no user-controlled argv, no network. A forged revert commit could add one person positive to a local research measurement; it cannot change a gate or a shipped behaviour. [tree daf85dc57211] (2026-11-30T17:46:37Z)
- (ac 1) `python3 -m unittest plugin.tests.test_world_model_survivor -k rehearsal` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T17:45:52Z [ran] [tree daf85dc57211] [world c30dcdb9a4] (2026-11-30T17:47:04Z)
- (ac 2) `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T17:45:55Z [ran] [tree daf85dc57211] [world c30dcdb9a4] (2026-11-30T17:47:04Z)
- (audit intent) `Both criteria rerun with fresh evidence after the last change (rehearsal 5 OK, person_only 6 OK); verify commands pass (VisualVarietyNoRepeat OK, lanepilot 111 OK, GIL standing grep ok); world-model output regenerated byte-identical; person-label output regenerated after the revert filter fix; reviewer's 7 findings reported with outcomes (6 fixed with tests or runs, 1 skipped with caveat)` → both bars read against the printed numbers; SURVIVES is a gate, NOT-YET is underpowered, caveated [tree daf85dc57211] (2026-11-30T17:47:04Z)
- (audit edge) `Both criteria rerun with fresh evidence after the last change (rehearsal 5 OK, person_only 6 OK); verify commands pass (VisualVarietyNoRepeat OK, lanepilot 111 OK, GIL standing grep ok); world-model output regenerated byte-identical; person-label output regenerated after the revert filter fix; reviewer's 7 findings reported with outcomes (6 fixed with tests or runs, 1 skipped with caveat)` → hand revert kept, trunk ref with fallback, timeout and env scrub, non-object JSON, empty or one-class train, held-out split before fit [tree daf85dc57211] (2026-11-30T17:47:04Z)
- (audit adversary) `Both criteria rerun with fresh evidence after the last change (rehearsal 5 OK, person_only 6 OK); verify commands pass (VisualVarietyNoRepeat OK, lanepilot 111 OK, GIL standing grep ok); world-model output regenerated byte-identical; person-label output regenerated after the revert filter fix; reviewer's 7 findings reported with outcomes (6 fixed with tests or runs, 1 skipped with caveat)` → list-arg git with no shell, fixed ref, local state only; a forged revert can add one research positive, no gate effect [tree daf85dc57211] (2026-11-30T17:47:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4cf5681ff50c] (2026-11-30T17:56:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4cf5681ff50c] (2026-11-30T17:56:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7ae249d11ce6] (2026-11-30T17:59:52Z)
- (audit intent) `fm audit run (findings deferred to T-8977)` → ok [tree 7ae249d11ce6] (2026-11-30T17:59:54Z)
- (audit edge) `fm audit run (findings deferred to T-8977)` → ok [tree 7ae249d11ce6] (2026-11-30T17:59:57Z)
- (ac 1) `python3 -m unittest plugin.tests.test_world_model_survivor -k rehearsal` → exit 0 · Ran 5 tests in 8.1s (1 jobs, 16 at a time; slowest: WorldModelRehearsal 0s; cpu 6.9 s) / OK [ran] [tree 7ae249d11ce65041043fb86e2b140548f9db6ce3] [world c30dcdb9a4] (2026-11-30T18:26:52Z)
- (ac 2) `python3 -m unittest plugin.tests.test_ledger_person_label -k person_only` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: PersonOnlyLabel 0s; cpu 1.3 s) / OK [ran] [tree 7ae249d11ce65041043fb86e2b140548f9db6ce3] [world c30dcdb9a4] (2026-11-30T18:26:52Z)
## Log
- 2026-11-29T23:28:42Z created
- 2026-11-30T17:20:16Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T17:20:32Z planning pass: scope plugin/lib/sampo/models.py, plugin/lib/sampo/ledger.py, plugin/tests/test_models.py, plugin/tests/test_ledger_kinds.py
- 2026-11-30T17:32:44Z lane: ~/.claude/foreman.lanes/T-8462 on foreman/T-8462
- 2026-11-30T17:32:48Z focused
- 2026-11-30T17:32:48Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-30T17:33:04Z focused
- 2026-11-30T17:34:45Z set scope=['plugin/lib/sampo/models.py', 'plugin/lib/sampo/ledger.py', 'plugin/tests/test_models.py', 'plugin/tests/test_ledger_kinds.py', 'plugin/tests/test_world_model_survivor.py', 'plugin/tests/test_ledger_person_label.py', 'research/models/survivor_lib.py', 'research/models/ledger_surprise.py', 'research/models/person_label.py', 'research/T-2983-world-model-survivor.md', 'research/T-2983-ledger-person-label.md']
- 2026-11-30T17:36:39Z set scope=['plugin/lib/sampo/models.py', 'plugin/lib/sampo/ledger.py', 'plugin/tests/test_models.py', 'plugin/tests/test_ledger_kinds.py', 'plugin/tests/test_world_model_survivor.py', 'plugin/tests/test_ledger_person_label.py', 'research/models/survivor_lib.py', 'research/models/ledger_surprise.py', 'research/models/person_label.py', 'research/T-2983-world-model-survivor.md', 'research/T-2983-ledger-person-label.md', 'research/models/T-2983-world-model-survivor.txt', 'research/models/T-2983-ledger-person-label.txt']
- 2026-11-30T17:46:47Z scope: new research/models files (survivor_lib, person_label), their tests, the research notes and the two generated outputs; all are this task's research for T-2983 steps 2 and 3
- 2026-11-30T17:47:17Z done
- 2026-11-30T17:47:29Z committed 75ab24c5b4 (10 files)
- 2026-11-30T18:26:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:59:35Z merged foreman/T-8462 in merge train
- 2026-11-30T19:23:49Z lane removed: ~/.claude/foreman.lanes/T-8462
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- decision 2026-11-29: T-2983 criterion 2 verdict: literal PASS, weak (supersedes the earlier NOT-YET call)
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py
## Decision
Recommendation: T-8220 keep as a pre-call warning gate (SURVIVES on its literal bars; it flags 18% of calls, so measure the false-alarm cost before any blocking use). T-8221 NOT-YET: do not use the person-only label to rank tasks until at least 10 test-split human reverts exist. Would change if: a blocking use is proposed (measure false alarms first), or the ledger gains human re-fix events beyond reverts.
## Lessons
- A ledger event that serves two purposes (lane_reopened_by_revert covers both Sampo's red-after-merge reopen and a hand revert) cannot be filtered by event type; filter by its why field and test it with the real event shape
## Files touched
- plugin/tests/test_world_model_survivor.py
- plugin/tests/test_ledger_person_label.py
- research/models/survivor_lib.py
- research/models/person_label.py
- research/models/ledger_surprise.py
- research/models/T-2983-world-model-survivor.txt
- research/models/T-2983-ledger-person-label.txt
- research/T-2983-world-model-survivor.md
- research/T-2983-ledger-person-label.md
