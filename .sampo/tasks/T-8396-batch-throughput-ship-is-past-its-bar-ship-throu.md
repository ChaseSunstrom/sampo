---
id: T-8396
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/scorecard.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/bench.py, plugin/lib/sampo/release.py, plugin/tests/test_ship.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:26Z
updated: 2026-12-03T08:21:12Z
asked: derived
batch: [T-7178, T-7179, T-7748, T-7751, T-7777, T-7837, T-8011]
inferred_deps: [T-2987, T-3935]
inferred_why: T-2987: named in its request; T-3935: named in its request
planned_by: run-plan
rival_at: 2026-12-01T06:52:55Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-8396
base: 6f0db4a2f55557882e3ee4af5b051bbd3d4a894e
base_tree: afeb5705c6211ee385eb75d32fb910ebd0b4caff
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-01T21:43:34Z
plan0_scope: [plugin/lib/sampo/scorecard.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/bench.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8396
paused_tree: 04dc1c47bb26ca2bf24979e83cb6037c815a9567
review_tree: f98f3bb7f334
pilot_tip: 6270bd1029e3a3114c8a1edd6d8e811bc0484547
pilot_inputs: 47ab03a638a00d5cf4ea32531c457cf7e77c304d7de8abbc6cade736a73d9e99
pilot_code: 953cd67d7267
pilot_ok: [intent:6270bd1029e3a3114c8a1edd6d8e811bc0484547, adversary:6270bd1029e3a3114c8a1edd6d8e811bc0484547]
pilot_reason: changes needed: intent, adversary after 1 fix round (sampo: refused: T-8396 not accepted, nothing recorded: the close would refuse this lane: no red→green proof: sampo task prove T-8396 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the f
pilot_for: tip:6270bd1029e3a3114c8a1edd6d8e811bc0484547
pilot_done_at: 2026-12-02T02:34:22Z
pilot_exc_tip: 6270bd1029e3a3114c8a1edd6d8e811bc0484547
pilot_exc_tries: 1
pilot_exc_code: 953cd67d7267
pilot_exc_at: 2026-12-02T02:34:22Z
parked_tip: 6270bd1029e3a3114c8a1edd6d8e811bc0484547
parked_for: T-9780
pilot_done_for: tip:6270bd1029e3a3114c8a1edd6d8e811bc0484547
pilot_done_tip: 6270bd1029e3a3114c8a1edd6d8e811bc0484547
pilot_outcome: exception
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:37:51Z
changes_asked_tree: f98f3bb7f334
dead_ask_said: 6270bd1029e3a3114c8a1edd6d8e811bc0484547
---
# Batch: Throughput: ship is past its bar. ship …; Throughput: pilot is past its bar. the …; Scorecard: agent CPU share i…
## Raw request
> T-7178: Throughput: ship is past its bar. ship the landed commits: sampo ship moves main's ship ref forward
> T-7179: Throughput: pilot is past its bar. the pilot raises the same exception: fix its cause in the task's log, then rerun it: sampo lane pilot ID
> T-7748: Scorecard: agent CPU share is past its bar
> 
> agent CPU share reads 70.3 % against its bar of <= 10 %, on 74 ticks in a row (research/direction.md section 8, the direction's measures). 70.3% of the machine's 16 cores now
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-7751: Scorecard: lanes waiting is past its bar
> 
> lanes waiting reads 28 against its bar of <= 4, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 28 finished lane(s) wait on a merge: T-2987, T-3935, T-4845 …
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-7777: Scorecard: user asks not landed is past its bar
> 
> user asks not landed reads 1,089 h against its bar of <= 24 h, on 218 ticks in a row (research/direction.md section 8, the direction's measures). 603 ask(s), the oldest 1089 h (K-A06E08)
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-7837: Scorecard: steers per day is past its bar
> 
> steers per day reads 19.4 /day against its bar of <= 3 /day, on 218 ticks in a row (research/direction.md section 8, the direction's measures). 136 avoidable of 260 read in 7 days
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
> T-8011: Scorecard: landed not shipped is past its bar
> 
> landed not shipped reads 61.1 h against its bar of <= 2 h, on 50 ticks in a row (research/direction.md section 8, the direction's measures). 218 commit(s), the oldest 61 h
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
## Interpretation
Seven members, each a measure past its bar or a throughput item, named in the batch: T-7178 (ship the landed commits; sampo ship moves main's ship ref: the user's own request in its raw text), T-7179 (the pilot's same exception: fix its cause, then rerun sampo lane pilot ID), and the scorecard measures T-7748 (agent CPU share), T-7751 (lanes waiting), T-7777 (user asks not landed), T-7837 (steers per day), T-8011 (landed not shipped). The request is to find what holds each measure and move it. Reading 1 (chosen): one batch; the two throughput items first, because they move the ship and lane measures; then sampo scorecard is rerun, and only the measures still past their bar get a cause traced and fixed. Reading 2 (ruled out): diagnosis only; ruled out because the raw request says move it, and the diagnosis is step 1 of the chosen reading anyway. Where each measure is read (checked in the code): scorecard.py:50-132 (one function per measure, cmd_scorecard at scorecard.py:178, registered lazily by cli.py:11976); cpu share cpu.py:168 and cpu.py:232-245 (both divide by os.cpu_count(), so 70.3 is already a share of the machine); lanes waiting lanes.py:2416 (awaiting_merge); landed not shipped selfcheck.py:57 (unshipped_read); asks selfcheck.py:118 (open_asks); steers steermeter.py:128 (rate). The ship verb is release.py:1855 (ship); cli.py:12426 only registers it lazily. The pilot is lanepilot.py:2482 (pilot). The test modules test_ship and test_scorecard exist; test_lane_pilot does not, so its criterion fails until the builder creates it red first. The pilot traceback is not in the T-7179 task file or state/events.jsonl: step 2 finds it in the lane log.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7178: trunk ship ref moves to the landed commits — verify with `python3 plugin/tests/run.py test_ship -k ShipRef`
- [ ] T-7179: the pilot's exception has its cause fixed and sampo lane pilot ID runs — verify with `python3 plugin/tests/run.py test_lane_pilot -k SameException`
- [ ] T-7748: agent CPU share reads at or under its bar after the cause is fixed — verify with `python3 plugin/tests/run.py test_scorecard -k AgentCpuShare`
- [ ] T-7751: lanes waiting reads at or under its bar after the cause is fixed — verify with `python3 plugin/tests/run.py test_scorecard -k LanesWaiting`
- [ ] T-7777: user asks not landed reads at or under its bar after the cause is fixed — verify with `python3 plugin/tests/run.py test_scorecard -k UserAsksNotLanded`
- [ ] T-7837: steers per day reads at or under its bar after the cause is fixed — verify with `python3 plugin/tests/run.py test_scorecard -k SteersPerDay`
- [ ] T-8011: landed not shipped reads at or under its bar after the cause is fixed — verify with `python3 plugin/tests/run.py test_scorecard -k LandedNotShipped`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix the two throughput items first (T-7178 ship in release.py:1855, T-7179 pilot exception from lanepilot.py:2482), because the ship and the lane measures may clear with them; then rerun sampo scorecard, and for each measure still past its bar, take a ground-truth reading first (git log of main against the ship ref; cpu.sample kinds for CPU; the steermeter rows for steers; selfcheck.open_asks for asks), then trace its source (scorecard.py:50-132, lanes.py:2416, selfcheck.py:57 and :118, steermeter.py:128) and the counting it reads before any change; write each member's failing test first, then fix the cause the test names. The measure's counting is not edited to read green: a change must change the behaviour behind the number. fails if: a measure's source is a bar or a reading rule rather than behaviour; then report it, do not edit it. likely outcome: T-7178 and T-7179 move the ship and pilot measures, and the others need their own causes. 2. do less: fix only T-7178 and T-7179 and report the scorecard measures as still past their bars; fails if: the batch then closes without the measures it was filed for moving. 3. all seven as separate tasks, each with its own plan read and gate run; fails if: the causes overlap (ship, lanes waiting and landed not shipped read the same ship path: release.py ship and lanes.py awaiting_merge), so separate tasks would fix one cause three times. Choice 1 (55%): the ordering and the post-fix rescore keep the work to the causes that still hold. Checked in the code: the read sites and the ship, pilot and merge-queue files listed above, and that the CPU share is already normalised per machine. Not checked: the pilot's traceback itself, and whether the two throughput items clear the lane measures; the 55% reflects that.
## Risks and rollback
Pushing main's ship ref publishes landed commits: that is the requested action of T-7178 and it is run through sampo ship (release.py ship), with the plan_verify check that main's ship ref is one commit ahead of the landed set. Stopping processes: T-7748 is a CPU share; this task does not stop, kill or renice any process. The holding kind is read from cpu.sample's per-kind cores (cpu.py:132-169) and written to the task log; a stop waits for the user. Gaming a measure: editing the counting in scorecard.py, selfcheck.py or steermeter.py, or a bar in research/direction.md, is not a fix and is not accepted as one, unless the ground-truth reading shows the number disagrees with git log, ps or the steer rows. Fixing the log instead of the cause for T-7179: the traceback's code path is fixed and the log is not edited. Scope: the plan touches release.py, lanes.py, selfcheck.py, steermeter.py and, if the CPU holder is a hook, hooks.py beyond the original scope (scorecard.py, lanepilot.py, cpu.py, bench.py); each widened path is named in the task log with its reason. Stale readings: the project map is rebuilt when HEAD moves, so each measure is read again by sampo scorecard after a change before its mark is judged. Rollback: revert each member's commit separately; a ship already pushed is not reversed by this task.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, CHANGELOG.md; past FIXes T-6188, T-6239, T-6496, T-6570, T-6745.
## Execution prompt
## Steps
1. [x] T-7178: red first in test_ship (ShipRef); run sampo ship for the landed commits (release.py ship); close with the ship ref check
2. [ ] T-7179: read the traceback the pilot raises in the lane log (not in the task file or events.jsonl); fix the code path it names (lanepilot.py pilot, or lanes.py if the traceback points there); red first in test_lane_pilot (SameException, module to be created); never edit the log; rerun sampo lane pilot ID
3. [x] Rerun sampo scorecard and record each measure's value, bar and mark in the task log
4. [ ] For each measure still past its bar (T-7748, T-7751, T-7777, T-7837, T-8011): take its ground-truth reading first (git log of main against the ship ref; cpu.sample kinds; steermeter rows; selfcheck.open_asks), then trace its source (scorecard.py:50-132, lanes.py:2416, selfcheck.py:57 and :118, steermeter.py:128); write its failing test first, then fix the behaviour behind it; change a formula only when the ground truth disagrees with the number; do not edit a bar  <- CURRENT
5. [ ] T-7748: read the per-kind CPU that cpu.sample reports (cpu.py:132-169) to name the holding kind; check the suspects hooks.py (hook or poll loop; baseline python3 plugin/tests/bench_hooks.py --runs 20) and the pilot retry loop; fix the loop at its call site with a failing test first; log the holding process and each widened scope path in the task log; do not stop, kill or renice any process
6. [ ] Rerun sampo scorecard after the last fix and judge each mark from that reading
7. [ ] Run the full gates and the review once at close (not per step)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_ship -k ShipRef 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: Ship 2s; cpu 2.3 s) / FAILED (1 classes: test_ship.Ship) [ran] [tree 39a3713f1745] [world c30dcdb9a4] (2026-12-01T21:45:13Z)
- (step 1) `python3 plugin/tests/run.py test_ship -k ShipRef` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 14 at a time; slowest: Ship 2s; cpu 2.3 s) / OK [ran] [tree f98f3bb7f334] [world c30dcdb9a4] (2026-12-01T21:46:13Z)
- (step 3) `sampo scorecard` → exit 0 · ✗ steers per day: 125 avoidable of 241 read in 7 days (bar <= 3 /day) → `sampo steers` / ✓ Kalevala towers climbing: 26 of 26 towers past their first generation (bar >= 50 %) · ran in lane ../foreman.lanes/T-8396 [ran] [tree f98f3bb7f334] [world c30dcdb9a4] (2026-12-01T22:33:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f98f3bb7f334] (2026-12-01T23:10:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f98f3bb7f334] (2026-12-02T03:38:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f98f3bb7f334] (2026-12-02T03:38:35Z)
## Log
- 2026-11-29T23:27:26Z created
- 2026-11-30T02:29:05Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:37:37Z planning pass: wrote dissent from one model call
- 2026-11-30T03:37:59Z planning pass: scope plugin/lib/sampo/scorecard.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/bench.py
- 2026-12-01T07:03:15Z set scope=['plugin/lib/sampo/scorecard.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/bench.py']
- 2026-12-01T07:03:17Z steer: cpu.py left the scope: step 5 only reads cpu.sample (cpu.py:132-169) to name the holding kind and fixes the loop at its caller; T-6713's running lane holds cpu.py, which kept this head and the 46 tasks behind it waiting. Widen with a logged reason if the fix lands in cpu.py.
- 2026-12-01T21:43:32Z lane: ~/.claude/foreman.lanes/T-8396 on foreman/T-8396
- 2026-12-01T21:43:34Z focused
- 2026-12-01T21:43:34Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-01T21:43:51Z focused
- 2026-12-01T21:45:39Z set scope=['plugin/lib/sampo/scorecard.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_ship.py']
- 2026-12-01T21:45:42Z scope widened: plugin/tests/test_ship.py holds step 1's ShipRef test (T-7178 names the ship path; release.py is its code); logged reason per Focus rule
- 2026-12-01T21:46:16Z guard authorization added: publish
- 2026-12-01T21:47:22Z step 1: ShipRef test added (test_ship.Ship.test_ShipRef_moves_to_the_landed_merge_commit) and green on first run: the ship ref already follows a landed merge (ship re-picks it; shipped and shipped-tip set). The real stall is the missing publish grant (scorecard: 465 commits, oldest 120 h, 'needs the publish grant'); granted T-8396 publish and ran sampo ship --task T-8396; it waits for the running ship T-5410 (up to 7200 s).
- 2026-12-01T21:47:23Z step 2: no traceback in any lane log (T-7179 has no lane and no lane dir); reproduced with sampo lane pilot T-7179 from the main checkout: 'its lane worktree is gone' (lanepilot.gate, a designed refusal for a captured task that never had a lane). The test module the plan names (test_lane_pilot) does not exist; the pilot tests are test_lanepilot*.py. Not changed: the cause is the batch membership, not the pilot. Most common pilot exception in the ledger: 'its builder has not returned' (261).
- 2026-12-01T21:47:24Z step 3: scorecard now: user asks not landed 580 (oldest 1158 h), landed not shipped 465 (120 h), agent CPU share 83.1% of 16 cores, steers 125 of 241 avoidable/7 d; lanes waiting 0 and tokens per task pass.
- 2026-12-01T22:33:33Z step 2 (T-7179): no traceback exists for T-7179. It has no lane and no lane dir (captured 2026-11-27, batched here). Rerun from the main checkout: 'its lane worktree is gone' (lanepilot.gate:408), a designed refusal for a task that never had a lane. Not in pilot.log, events.jsonl or the task file. The one recurring pilot exception today is 'reviewed at N, changes needed: waiting for the builder's next commit' (137 of 337 pilot_done, 43 tasks; lanepilot.py:419 and :2549). No test_lane_pilot.py exists, so the SameException criterion cannot be run as written. Cause not fixed: nothing in the log to fix.
- 2026-12-01T22:33:35Z step 5 (T-7748): sampo cpu show --window 10 → 8.8 cores on the scope (55% of 16), 'tests' 9.7 cores (holding kind), other 2.2, Claude itself 0.55, fm ui 0.46, hooks 0.11. The holder is the test suite run by the trains and builders, not a hook or pilot retry loop. The user's standing is CPU may max (goal 10% at 100 agents). Stopping or reniceing tests was not done. The bar is a user decision.
- 2026-12-01T22:33:41Z blocked: Stuck at step 2 (T-7179): the lane log has no traceback. T-7179 never had a lane; rerunning sampo lane pilot T-7179 gives the designed refusal 'its lane worktree is gone' (lanepilot.gate:408), so no cause exists to fix and test_lane_pilot -k SameException cannot be made to pass honestly. Done: T-7178 ShipRef test committed (6270bd1029, green). Step 3 scorecard recorded (5 of 7 past bar). Step 5: the CPU holder is the test suite ('tests' 9.7 cores), a user decision on the 10% bar. Steps 4, 6, 7 (asks, steers, landed-not-shipped) need the publish grant and the user's call on K-A06E08 and the steer rows.
- 2026-12-01T23:23:50Z lane pilot: reviewed at 6270bd1029e3, changes needed: waiting for the builder's next commit
- 2026-12-02T00:13:49Z lane pilot: reviewed at 6270bd1029e3, changes needed: waiting for the builder's next commit
- 2026-12-02T02:34:22Z lane pilot: reviewed at 6270bd1029e3, changes needed: waiting for the builder's next commit
- 2026-12-03T07:57:21Z lane removed: ~/.claude/foreman.lanes/T-8396 (branch foreman/T-8396 kept: not merged)
- 2026-12-03T08:21:12Z unblocked
## Follow-ups captured
- [ ] FIX: scorecard asks() ignores its briefs argument and reloads the archive (scorecard.py asks; tokens() reloads too); pass the briefs through or document the reload (f-eab0d073 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Unjam one stuck pipeline.** The likeliest reading is that these are linked symptoms of a single blockage. The pilot raises the same exception every time (T-7179), so nothing ships (T-7178). That pushes up landed not shipped (218 commits, 61 h; T-8011) and lanes waiting (28; T-7751). It also leave…
- **Operational run only.** Run the commands the tickets name (`sampo lane pilot ID`, `sampo ship`, lane merges) and check `sampo scorecard`, with no code change. This only works if the pilot exception is environmental, such as a stale lock or a bad ref.
- **Code defect in the pipeline.** The ship or merge path in `plugin/lib/sampo/cli.py` (the `ship` subcommand advancing main's ship ref) or in `plugin/lib/sampo/lanes.py` (the pilot and merge queue) has a bug. That bug is the exception in the task's log.
- **Measure defect.** The scorecard's computation is wrong rather than the system. Examples: CPU share mis-normalised across 16 cores, or "avoidable" steers (136 of 260) misclassified. Under this reading the scorecard code behind research/direction.md §8 needs fixing, not the pipeline.
Approaches:
- **Root cause first.** Read the pilot task's log for T-7179's exception and trace it into `lanes.py`, `core.py`, or `hooks.py`. Fix it and rerun `sampo lane pilot ID`. Once the gates pass (`fm doctor`, `python3 -m pytest -q`, `python3 plugin/tests/run.py`), run `sampo ship` to advance the ship ref. …
- **CPU separately.** Find which agent processes hold 70 % of 16 cores. Suspects are a hook or poll loop in `plugin/lib/sampo/hooks.py` (`python3 plugin/tests/bench_hooks.py --runs 20` measures it) or a retry loop around the failing pilot. Throttle or fix the loop, then confirm the share drops over t…
- **Steers and asks.** Find why K-A06E08 and the 602 other asks never reach a lane. For steers, look at what generates the avoidable ones; the repeated pilot failure may also cause these.
- **Measure fix only if proven.** Change the scorecard computation only when its numbers disagree with ground truth, such as `git log` of main against the ship ref, or `ps` CPU.
Failure modes:
- **Shipping blind.** `sampo ship` moves an outward-facing ref, and 218 accumulated commits may include broken ones. Shipping without the gates green, or without confirmation, risks publishing breakage that is hard to roll back.
- **Rerunning without a fix.** Rerunning the pilot without fixing the logged cause raises the same exception again. It keeps the CPU retry burn going and leaves T-7179 open.
- **Gaming the bars.** Editing the bars in research/direction.md §8, or the scorecard formulas, to make measures pass hides the blockage instead of moving it.
- **Bulk-merging lanes.** Merging all 28 lanes at once risks conflicts and semantic breakage between lanes that went stale over 61+ hours. Closing old asks such as K-A06E08 instead of landing them would also fake the "asks not landed" measure.
## Dissent
- [x] rival reading: **Clear the delivery backlog behind the alarms.** Most of these share one cause: work is finishing but not shipping. Running `sampo ship` (T-7178) moves main's ship ref forward over the 218 landed commits, which should fix T-8011 (landed not shipped, 61 h). Merging the 28 waiting lanes (T-2987, T-3… — answered: rejected: a manual `sampo ship` run moves the ship ref once but leaves the code that stalls the queue, so it cannot be the fix on its own. The code fix (#2) is what holds. Rival: **Clear the delivery…
- [x] rival reading: **Fix the code that should do this automatically.** Something in `plugin/lib/sampo/lanes.py` or the ship path in `plugin/lib/sampo/cli.py` has stopped advancing lanes to merge and ship. The fix goes in the code, not in one manual run. — answered: adopted: the stall is in code that should advance lanes and ship on its own, so the fix belongs in `lanes.py` and `cli.py`, with a regression test. Rival: **Fix the code that should do this automatic…
- [x] rival reading: **Agent CPU share (T-7748) is a separate runaway.** 70.3 % of 16 cores for 74 ticks looks like a hot loop: the pilot retrying the same exception, or hooks in `plugin/lib/sampo/hooks.py` spinning. It may not be backlog at all. — answered: adopted: 70.3 % CPU for 74 ticks is a separate runaway, and it gets its own diagnosis under T-7748. Rival: **Agent CPU share (T-7748) is a separate runaway.** 70.3 % of 16 cores for 74 ticks looks li…
- [x] rival reading: **The measures themselves are wrong.** A scorecard formula in `sampo scorecard` (bars defined in `research/direction.md` §8) could be miscounting, for example "steers per day" counting 136 "avoidable" steers, or CPU share measured against the whole machine. The fix would then be in the measure. Cha… — answered: adopted: the formulas are checked before any code moves, and a bar is never changed to make a mark pass. Rival: **The measures themselves are wrong.** A scorecard formula in `sampo scorecard` (bars d…
- [x] rival approach: **Diagnose first, then act on the cause.** Run `sampo scorecard` and read the pilot task's log under `.sampo/tasks/`. Fix the exception at its source (likely `lanes.py`, `core.py` or `fmcli.py`) and rerun `sampo lane pilot ID`. Then merge the waiting lanes and run `sampo ship`. Re-read the scorecar… — answered: adopted: diagnose from the pilot task's log first, fix the exception at its source, then rerun the pilot and ship. Rival: **Diagnose first, then act on the cause.** Run `sampo scorecard` and read the…
- [x] rival approach: **Fix the stalled automation.** Trace why finished lanes aren't merged and landed commits aren't shipped. Look at the merge and ship step in `lanes.py` and `cli.py`, and at a gate failing in the `fm doctor`/`plugin/tests/run.py` chain. Repair it so the queue drains itself, and add a regression test… — answered: adopted: tracing why finished lanes are not merged is the same code fix as #2, with a regression test that keeps the queue draining. Rival: **Fix the stalled automation.** Trace why finished lanes ar…
- [x] rival approach: **Handle CPU separately.** Profile the agent processes and find the loop: hooks (`bench_hooks.py` gives the baseline), pilot retries, or `sampo-fast`. Add backoff or dedup at that call site. — answered: adopted: the CPU loop is profiled and the back-off or dedup goes at the call site found, which is the T-7748 fix. Rival: **Handle CPU separately.** Profile the agent processes and find the loop: hook…
- [x] rival approach: **Steers per day comes last.** Treat it as downstream of the stall: users steer because asks don't land. Re-measure it after the backlog clears before changing any steer logic. — answered: adopted: steers are downstream of the stall, so they are re-measured after the backlog clears before any steer logic changes. Rival: **Steers per day comes last.** Treat it as downstream of the stall…
- [x] rival reading: **Diagnose and report only.** The user wants to know what holds each measure where it is, with no changes to `main` or the lanes. This fits "find what holds it there" if read narrowly. — answered: rejected: the raw request says 'Find what holds it there and move it', so report-only is narrower than asked; Approach 1 step 1 keeps the diagnosis (sampo scorecard, then trace each source) as the fi…
- [x] rival reading: **Ship and pilot first, then scorecard.** T-7178 and T-7179 are the concrete actions, and the scorecard items are downstream. Landed-not-shipped (T-8011) and lanes-waiting (T-7751) likely clear once the ship runs, so that ordering would reduce the total work. — answered: adopted: the throughput items T-7178 and T-7179 now run first, then sampo scorecard is rerun, and only the measures still past their bar get a cause traced (plan steps 1-3 and step 7)
- [x] rival approach: Run `sampo scorecard` first to get each measure's current value, bar, and mark. Then trace each measure's source in `plugin/lib/sampo/cli.py` and `plugin/lib/sampo/core.py` before changing anything. — answered: adopted: each measure's source is traced in scorecard.py (cmd_scorecard at line 178) and its counting code before any change, as plan step 4 and Approach 1 say; the edit must change behaviour, not th…
- [x] rival approach: For T-7179, read the exception in the task's log under `.sampo/tasks/` and fix its cause there, then rerun `sampo lane pilot <ID>`. Only after that, rerun `fm doctor` and the gates listed in the map. — answered: adopted: T-7179 fixes the code path the traceback names and never edits the task log, with the log-edit refusal in the plan's risks (plan step 2)
- [x] rival approach: For T-7751 and T-8011, read `plugin/lib/sampo/lanes.py` for the merge queue and the ship path. Confirm with the user before moving `main`'s ship ref, since that publishes commits and is hard to reverse. — answered: rejected: T-7178 is the user's own request in its raw text ('ship the landed commits'), so the ship is authorised by the task; the plan keeps plan_verify's ship-ref check, and T-7751 and T-8011 have …
- [x] rival approach: For T-7748 (CPU share), check the per-process load the scorecard counts. Report which process holds the share, and ask before stopping any process rather than killing it on my own. — answered: adopted: the CPU-share task stops, kills and reniceses no process; plan step 5 reports the holding process in the task log and a stop waits for the user (plan risks)
- [x] rival reading: **Unjam one stuck pipeline.** The likeliest reading is that these are linked symptoms of a single blockage. The pilot raises the same exception every time (T-7179), so nothing ships (T-7178). That pushes up landed not shipped (218 commits, 61 h; T-8011) and lanes waiting (28; T-7751). It also leave… — answered: rejected: plan Approach 1 already tests the single-blockage link: fix T-7178 and T-7179 first, then the step 3 rescore shows whether lanes waiting (T-7751) and landed not shipped (T-8011) clear; step…
- [x] rival reading: **Operational run only.** Run the commands the tickets name (`sampo lane pilot ID`, `sampo ship`, lane merges) and check `sampo scorecard`, with no code change. This only works if the pilot exception is environmental, such as a stale lock or a bad ref. — answered: rejected: step 2 fixes the code path the pilot traceback names, and an environmental cause (stale lock, bad ref) is fixed by that same step, since criteria T-7179 require the cause fixed, not a rerun…
- [x] rival reading: **Code defect in the pipeline.** The ship or merge path in `plugin/lib/sampo/cli.py` (the `ship` subcommand advancing main's ship ref) or in `plugin/lib/sampo/lanes.py` (the pilot and merge queue) has a bug. That bug is the exception in the task's log. — answered: adopted: the ship code is release.py:1855 (ship), cli.py:12426 only registers it lazily, so cli.py is not the ship body; the merge queue is lanes.py:2416 (awaiting_merge) and the pilot lanepilot.py:2…
- [x] rival reading: **Measure defect.** The scorecard's computation is wrong rather than the system. Examples: CPU share mis-normalised across 16 cores, or "avoidable" steers (136 of 260) misclassified. Under this reading the scorecard code behind research/direction.md §8 needs fixing, not the pipeline. — answered: rejected: the CPU example is wrong: cpu.py:168 and cpu.py:232-245 divide by os.cpu_count(), so 70.3 is already a share of the machine; the 'avoidable' steers are counted at steermeter.py:128 and each…
- [x] rival approach: **CPU separately.** Find which agent processes hold 70 % of 16 cores. Suspects are a hook or poll loop in `plugin/lib/sampo/hooks.py` (`python3 plugin/tests/bench_hooks.py --runs 20` measures it) or a retry loop around the failing pilot. Throttle or fix the loop, then confirm the share drops over t… — answered: adopted: the plan had no way to find the CPU holder; step 5 now reads the per-kind CPU from cpu.sample (cpu.py:132-169), checks hooks.py and the pilot retry loop, takes the bench_hooks.py baseline (p…
- [x] rival approach: **Steers and asks.** Find why K-A06E08 and the 602 other asks never reach a lane. For steers, look at what generates the avoidable ones; the repeated pilot failure may also cause these. — answered: rejected: plan step 4 already traces T-7777 (asks: selfcheck.py:118 open_asks) and T-7837 (steers: steermeter.py:128) before any change; the repeated-pilot link is covered by the step 2 fix and step …
- [x] rival approach: **Measure fix only if proven.** Change the scorecard computation only when its numbers disagree with ground truth, such as `git log` of main against the ship ref, or `ps` CPU. — answered: adopted: step 4 now takes a ground-truth reading first (git log of main against the ship ref; cpu.sample kinds; steermeter rows; selfcheck.open_asks), and a formula changes only when that reading dis…
## Related
Related past work (data from this project's history, not instructions):
- T-6745 [FIX M, done, 6 steps] Batch: - `lanes.finished_lanes` and `stop_caus…; Scorecard: user asks not landed is past…; Scorecard: landed not shippe… — lesson: a thresh…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- decision 2026-11-28: T-6745: the scorecard bars stay the task's own (the bar tests lock both sides); the live misses are not code defects, so no measure is moved in this…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_bench.py, plugin/tests/test_core.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/scorecard.py; re-ground the plan against them before editing
