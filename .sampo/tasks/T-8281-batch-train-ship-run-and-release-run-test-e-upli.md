---
id: T-8281
type: CLEAN
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/rune.py, plugin/tests/test_drill.py, plugin/tests/test_release.py, plugin/tests/test_big_plan.py, plugin/tests/test_land_ship.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_genesis.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:09Z
updated: 2026-12-02T09:45:22Z
asked: derived
batch: [T-4264, T-7393, T-7461, T-7507, T-7508, T-7697, T-7698, T-7699]
inferred_deps: [T-3971, T-6736]
inferred_why: T-3971: named in its request; T-6736: named in its request
---
# Batch: train._ship_run and release._run_test e…; Uplift rows live in the tower-shared re…; CLEAN: the no-lead drill ded…
## Raw request
> T-4264: CLEAN: train._ship_run and release._run_test each hand-roll 'child output to a file, wait(timeout), killpg' (the T-2255 hazard: a read loop on a pipe is not a deadline): one shared helper in core, used by both and by any other caller that reads a child's pipe in a for loop
> T-7393: uplift rows live in the tower-shared research/uplift.jsonl and are separated only by the tower tag; key the file by tower or document the sharing (T-3971 review, maintainer LOW)
> (a follow-up captured on T-3971)
> T-7461: CLEAN: the no-lead drill dedupes gaps by the whole normalized reason, so a random token in a reason defeats dedupe; key on the stage and the first stable line. child_stops reads the whole ledger, so a concurrent drill's stops can suppress this one's close stop: scope it to this run's session. (T-5771 review, LOW)
> T-7507: CLEAN: no-lead drill tests use only stub runners; add one test that runs a real sampo run child through a fake FM_BIN (T-5771 review, LOW, plausible)
> (a follow-up captured on T-5771)
> T-7508: CLEAN: drop the review-round comments and test names ('T-6342 review: …') from the lead context code and tests; keep the why, not the round
> T-7697: CLEAN: test_mirror_env lint misses computed SAMPO_ reads (a loop over a tuple of names); flag tuple-literal loops or route them through env_value (T-6736 review, LOW)
> T-7698: CLEAN: test_big_plan T4304 asserts a private _clash call count (<2000); assert a public measure instead (T-6736 review, LOW)
> T-7699: CLEAN: test_land_ship Marker.run_child repeats the marker JSON that ShipCase.child writes; share one writer. Also measure or cut the 3 x 30 s (~90 s) marker lock wait per phase before a busy ship gives up (T-6736 review, LOW)
## Interpretation
Reading 1 (chosen): one CLEAN lane for the eight members (T-4264 shared child-output and deadline helper; T-7393 uplift rows keyed by tower; T-7461 no-lead drill dedupe key and this-run child_stops; T-7507 one real sampo run child test; T-7508 drop review-round tags; T-7697, T-7698, T-7699 test hygiene). One plan read, one gate run, one review and one commit; each keeps its criterion and is closed done in T-8281. Reading 2: eight lanes; ruled out because the drill, release and land-ship tests share fixtures. Reading 3: T-4264 alone, since it is the only one that touches the kill path; ruled out because it is the one needing the most care and is cheapest to review in the same diff.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4264: train._ship_run and release._run_test share one child-output and deadline helper — verify with `python3 plugin/tests/run.py test_release -k shared_run_helper`
- [ ] T-7393: uplift rows are keyed by tower in the shared research file — verify with `python3 plugin/tests/run.py test_genesis -k uplift_keyed_by_tower`
- [ ] T-7461: no-lead drill dedupes gaps by stage and first stable line, and child_stops reads only this run — verify with `python3 plugin/tests/run.py test_drill -k gap_dedupe_stage`
- [ ] T-7507: one no-lead drill test runs a real sampo run child through a fake FM_BIN — verify with `python3 plugin/tests/run.py test_drill -k real_run_child`
- [ ] T-7508: no review-round tags remain in the lead context code and tests — verify with `python3 plugin/tests/run.py test_suite_hygiene -k no_review_round_tags`
- [ ] T-7697: the env lint flags computed SAMPO_ reads from a tuple-literal loop — verify with `python3 plugin/tests/run.py test_builder_wide_check -k mirror_env`
- [ ] T-7698: test_big_plan asserts a public measure instead of the private _clash count — verify with `python3 plugin/tests/run.py test_big_plan -k clash_public_measure`
- [ ] T-7699: test_land_ship shares one marker writer, and the marker lock wait is measured — verify with `python3 plugin/tests/run.py test_land_ship -k marker_writer_shared`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing core helper (core.py killsafe and deadline code near line 3434) into one run-and-deadline helper and call it from train._ship_run (train.py:4254) and release._run_test (release.py:1032); the drill fix stays in drill.py. fails if: the shared helper changes the kill order, so a train child survives its deadline. 2. do less: take only T-4264 and T-7461, the two with behaviour, and leave the test-hygiene members open; likely outcome: five small reds remain and are refiled. 3. a new helper module; fails if: it duplicates core's killpg guard, two kill paths to audit. Choice 1 (65%): the helper already exists in core, so extending it keeps one kill path under the T-5900 guard; option 2 leaves hygiene debt that the review named; option 3 adds a second kill path.
## Risks and rollback
The helper sits on the release and train kill path, so a wrong deadline can leave a child running or kill an unrelated process; each caller keeps its own timeout and the killpg guard. Dedupe by the first stable line can merge two real gaps if the key is too coarse. Rollback: revert the lane's merge commit; each member is its own commit inside the batch.
## Execution prompt
## Steps
1. [ ] Red first: one failing test per member in its own test module (eight tests); they fail on trunk now  <- CURRENT
2. [ ] T-4264: the shared helper in core.py beside killsafe; train._ship_run and release._run_test call it with their own timeouts
3. [ ] T-7461: drill dedupe key from stage and first stable line; child_stops scoped to this run
4. [ ] T-7393: tower key on each uplift row in rune.py UPLIFT_FILE writes
5. [ ] T-7507: one real sampo run child test through a fake FM_BIN
6. [ ] T-7508, T-7697, T-7698, T-7699: hygiene edits in the named tests and the lead context code
7. [ ] Close: sampo task finish T-8281 with the lens edge: a child that ignores SIGTERM is still killed at the deadline
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:25:09Z created
- 2026-12-01T03:29:38Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/drill.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_drill.py', 'plugin/tests/test_release.py', 'plugin/tests/test_big_plan.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_builder_wide_check.py', 'plugin/tests/test_genesis.py']
## Follow-ups captured
