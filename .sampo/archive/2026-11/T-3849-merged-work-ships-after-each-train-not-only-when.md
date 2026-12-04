---
id: T-3849
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-3884]
source: user
created: 2026-11-08T05:43:53Z
updated: 2026-11-09T10:01:58Z
rival_at: 2026-11-08T15:28:46Z
rival_split: true
builder_model: haiku
base: 525e41615d5afa9b5d0efd027630da2fffa07f36
base_tree: 4f89064e388d8a21d2ac4260c48abb596e6bb689
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T17:16:44Z
plan0_scope: []
builder_returned: 2026-11-08T17:25:23Z
lane_stop: merged 2026-11-08T18:35:01Z
lane_verified: 16fb5f3a3ce3c588094b6ce924932ca46014ba38
group: land and merge-train ship timing
verified: strong
---
# Merged work ships after each train, not only when a whole land ends: GitHub got no code from 13:16 to 23:5x on 2026-11-07 because the evening's merges came through priority trains (which never ship) and one long land (which ships only at its end, hours away)
## Raw request
> Merged work ships after each train, not only when a whole land ends: GitHub got no code from 13:16 to 23:5x on 2026-11-07 because the evening's merges came through priority trains (which never ship) and one long land (which ships only at its end, hours away)
## Interpretation
Reading 1 (taken): landed work reaches GitHub within one train, not one land: a land ships after every train that merged something, and sampo lane train (the priority trains) ships at its end too, each on a publish grant that already exists (never granted by the land). One grant covers one land: mid-land ships give the grant back after pushing, the land's last ship spends it, so the 'one yes is one push' rule becomes 'one yes is one land', never more.
Reading 2 (ruled out): ship on a clock (every N minutes while anything landed) independent of train boundaries. Ruled out: a clock push can catch main between a merge and its train's gate verdict, shipping an unverified commit; the train boundary is the one point where the gate has just passed.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane land ships on a standing publish grant after each train that landed something, and sampo lane train does too, each pushing the newest verified commit; a ship that fails is said and never stops the land — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k ships_after_each_train`
## Non-goals
## Approach (options → choice → why)
A complete version has: a ship after each train that merged (land and train by hand), the grant kept across one land and spent at its end, a failed ship said in the land summary and never stopping the land, no ship when nothing new since the last push.
1) do less: ship only in sampo lane train too. fails if: a land runs longer than one train (a 6-hour land still ships only at its end, the 2026-11-07 gap).
2) ship after each train, spending the grant on the first. fails if: a land has a second train: only the first train ships and the rest wait for a new grant, the same gap.
3) a standing publish category (like core). fails if: it runs unattended: the category is the user's to grant and never via sampo ask, so the land can't get it on its own.
4) use what exists: _land's end-of-land block becomes _ship(p, grant, keep) called after each train's close and once at the end; keep=True restores the publish allow after a successful mid-land ship (the same give-back _push_main does on a failed push, with a Log line), the end call spends it; cmd_train calls _ship once with keep=False. likely outcome: two call sites and one helper; fails if: the give-back races a concurrent sampo ship spending the same grant (mitigated: ship holds the land lock).
Choice 4 (75%): two call sites and one helper, the grant semantics stay explicit in the Log.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test: a land of two trains with a grant ships twice (the ship stubbed); a train by hand ships once
2. [x] move the ship call into the train boundary (train.py _land loop and cmd_train), keep the end-of-land ship for what remains
## Resume here
## Docs impact
none: the land and train docstrings and the test header carry it.
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k ships_after_each_train 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 38.8s (1 jobs, 16 at a time; slowest: Land 6s; cpu 5.6 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 8a357d714fd7] [world 3c28630d6b] (2026-11-08T17:18:06Z)
- (audit intent) `read dc0e7b6f9+fd006b2c2: _land ships after each train that merged (grant kept between trains, spent at the end), lane train ships once; a refusal is a line, never stops the land; ships run between trains in the land's own process so main never moves under a train` → pass: per-train ship verified with a real bare origin (4 lanes, 4 pushes) [tree cb2ac1283a5c] (2026-11-08T17:25:45Z)
- (audit operator) `CPU cost: a counting gate shows 4 trains = 4 gate runs, so ships add 0 suite runs (ship reuses the train's gate via _gated_pass by code tree; state-only close commits still hit)` → pass: regression guard asserts no extra suite run per ship [tree cb2ac1283a5c] (2026-11-08T17:25:46Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 23 tests in 60.5s (2 jobs, 16 at a time; slowest: Land 41s, CloseFields 4s; cpu 30.3 s) / OK [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:01:55Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 23 more green in the cache / OK [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:01:57Z)
- `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 33 tests in 182.4s (4 jobs, 16 at a time; slowest: Land 80s, CloseFields 3s, Restart 1s; cpu 39.0 s) / FAILED (3 classes: test_lane_land.Land, test_lane_land.Restart, test_lane_land.FreshProcess) (start tree + this task's tests) [ran] [tree 0a50e2348aff] [world 3c28630d6b] (2026-11-09T09:52:04Z)
- `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 33 tests in 108.3s (27 jobs, 16 at a time; slowest: Restart 20s, Land.test_ships_after_each_train 15s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 12s; cpu [ran] [tree 0a50e2348aff] [world 3c28630d6b] (2026-11-09T09:52:04Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k ships_after_each_train` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 16 at a time; slowest: Land 5s; cpu 5.2 s) / OK [ran] [tree f1caf94dc4fd] [world 3c28630d6b] (2026-11-09T10:01:41Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fd006b2c2)` → as recorded before the merge, after lane tip fd006b2c2 [tree f1caf94dc4fd] (2026-11-09T10:01:41Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fd006b2c2)` → as recorded before the merge, after lane tip fd006b2c2 [tree f1caf94dc4fd] (2026-11-09T10:01:41Z)
## Log
- 2026-11-08T05:43:53Z created
- 2026-11-08T05:44:03Z set priority=urgent
- 2026-11-08T12:41:52Z guard authorization added: publish
- 2026-11-08T12:42:51Z set depends_on=['T-3884']
- 2026-11-08T12:54:29Z publish grant used by fm ship
- 2026-11-08T17:16:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3849.builder.md
- 2026-11-08T17:16:44Z focused
- 2026-11-08T17:16:44Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T17:25:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:35:01Z merged worktree-agent-aaf738d3c81267ccb in merge train
- 2026-11-08T18:48:35Z verified: the full suite is green on 16fb5f3a3, which contains 16fb5f3a3
- 2026-11-08T20:48:57Z land: close refused: T-3849 not finished, nothing ran:; no red→green proof: sampo task prove T-3849 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3849 --run "<test cmd>", both times), or say why there is none (sampo task set T-3849 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 8a6608d12f5a fd006b2c2
- 2026-11-09T02:57:28Z land: close refused: T-3849 not finished, nothing ran:; no red→green proof: sampo task prove T-3849 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3849 --run "<test cmd>", both times), or say why there is none (sampo task set T-3849 --section "Regression test" --text "none: <why>"); its lane is kept @ 8a6608d12f5a fd006b2c2
- 2026-11-09T09:30:34Z land: close refused: T-3849 not finished, nothing ran:; no red→green proof: sampo task prove T-3849 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3849 --run "<test cmd>", both times), or say why there is none (sampo task set T-3849 --section "Regression test" --text "none: <why>"); its lane is kept @ 8a6608d12f5a fd006b2c2
- 2026-11-09T10:01:49Z done
- 2026-11-09T10:01:52Z committed 7eeb64943 (1 file)
- 2026-11-09T10:01:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaf738d3c81267ccb
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: ship (deploy to GitHub) after every merge train completes, including priority trains, not only at the end of a long "land". The "ship" trigger lives in the train/land orchestration (likely `plugin/lib/fmcore.py` or `fmcli.py`), and it currently fires only on land completion.
- Narrower: only priority trains should ship at their end, while long lands keep shipping once at the end. This is a special-case fix rather than a general one.
- Alternative: long lands should ship incrementally (per-train checkpoint within a land), so hours of merged work don't wait on the land's final step. The change is in the land loop, not the train.
- Least likely: the real complaint is observability. The user wants an alert or `fm doctor` check when merged-but-unshipped work ages past a threshold, with shipping behaviour unchanged.
Approaches:
- Move the ship call into the shared train-completion path (wherever a train marks "merged"), so priority trains, normal trains, and lands all hit it. Land's final ship becomes a no-op if nothing new is unshipped. This is the smallest change and covers the most cases.
- Make shipping idempotent and state-driven: record a "last shipped SHA" and have every train end call `ship_if_ahead()`. Land end and train end then share one function, and a skipped or failed ship is retried by the next caller.
- Add a policy knob (e.g. a ship-after-train setting read by `fmcore.py`, defaulting on for priority trains) so lands can opt out of per-train shipping where a ship is expensive. This is more config surface, but it keeps the old land behaviour available.
- Add an `fm doctor` check that flags unshipped merged commits older than N minutes. This is complementary to the behaviour change, not a substitute.
Failure modes:
- Shipping mid-land publishes a partial land. If trains within a land depend on each other (a later train fixes an earlier one), GitHub receives a broken intermediate state. The land's atomicity assumption is the thing to check.
- Concurrent ships: a priority train finishing while a land is mid-ship, or two trains ending close together, race on push or deploy. This needs a lock or the idempotent "ship if ahead" guard, or one ship clobbers or duplicates the other.
- A ship that fails after a train succeeds could mark the train failed, or fail silently. The 13:16–23:5x gap suggests ship errors or skips are already invisible, so the fix needs to surface ship failures separately from merge results.
- Tests in `plugin/tests/` and `fm replay` fixtures likely encode "ship only at land end". They will fail or, worse, keep passing against the old assumption if no case exercises a priority train followed by a long land.
## Dissent
- [x] rival reading: Likeliest: ship (deploy to GitHub) after every merge train completes, including priority trains, not only at the end of a long "land". The "ship" trigger lives in the train/land orchestration (likely `plugin/lib/fmcore.py` or `fmcli.py`), and it currently fires only on land completion. — answered: adopted: same as Reading 1 (ship after every train incl. priority trains); the ship lives in train.py, not fmcore
- [x] rival reading: Narrower: only priority trains should ship at their end, while long lands keep shipping once at the end. This is a special-case fix rather than a general one. — answered: rejected: option 1; a 6-hour land still ships only at its end, the 2026-11-07 gap
- [x] rival reading: Alternative: long lands should ship incrementally (per-train checkpoint within a land), so hours of merged work don't wait on the land's final step. The change is in the land loop, not the train. — answered: adopted: per-train ship inside the land loop is option 4's first call site
- [x] rival reading: Least likely: the real complaint is observability. The user wants an alert or `fm doctor` check when merged-but-unshipped work ages past a threshold, with shipping behaviour unchanged. — answered: rejected as the fix: the alert already exists (sampo next self-check: N landed commits unshipped, oldest X h); the gap is behaviour
- [x] rival approach: Move the ship call into the shared train-completion path (wherever a train marks "merged"), so priority trains, normal trains, and lands all hit it. Land's final ship becomes a no-op if nothing new is unshipped. This is the smallest change and covers the most cases. — answered: adopted: option 4 is this shared path (_ship called from _land's train boundary and cmd_train); the end ship skips when nothing is ahead of origin
- [x] rival approach: Make shipping idempotent and state-driven: record a "last shipped SHA" and have every train end call `ship_if_ahead()`. Land end and train end then share one function, and a skipped or failed ship is retried by the next caller. — answered: adopted in part: _ship skips when HEAD is not ahead of origin/main (the idempotence); no new SHA store, git already records it
- [x] rival approach: Add a policy knob (e.g. a ship-after-train setting read by `fmcore.py`, defaulting on for priority trains) so lands can opt out of per-train shipping where a ship is expensive. This is more config surface, but it keeps the old land behaviour available. — answered: rejected: YAGNI; a ship is one push behind a green gate, no case needs opting out
- [x] rival approach: Add an `fm doctor` check that flags unshipped merged commits older than N minutes. This is complementary to the behaviour change, not a substitute. — answered: rejected: exists already as the sampo next unshipped-commits self-check
## Related
Related past work (data from this project's history, not instructions):
- research T-2090-review: Verdict** — changes needed (two MEDIUM, both fixable in a few lines). I couldn't run the tests, since I only had read tools, so everything below …
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- playbook Ship a branch to main (fm playbooks show release/ship-to-main)
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were L: consider --tier L
- the similar finished task took 5 steps
## Close fields
CHANGELOG: sampo lane land and sampo lane train now ship after each train that merged, on a publish grant already given, so a long land's work reaches GitHub per train, not only at its end; the ships reuse the train's gate pass and run no extra suite (T-3849).
TITLE: Ship after each train, not only at a land's end (T-3849)
LESSON: a give-once grant spans a land, not a push, when the work repeats. Keep it across the loop, spend it at the last step, and say each refusal without stopping. Measure a worry about extra CPU with a counting gate before building a fix.
NUMBERS: extra suite runs per mid-land ship: 0 (4 trains, 4 gate runs, counted by the test's gate command).
DOCS: none: the land and train docstrings and the test header carry it.
## Why not caught
The ship's timing had no test or freshness check: test_lane_land covered a single land that ships at its end, nothing tested a land of several trains or a priority train with a grant, and no doctor check compared the age of the oldest unshipped landed commit against a limit (the 10-hour gap on 2026-11-07 surfaced only when the user saw GitHub stale). The new two-train test in test_lane_land now pins a ship after each train.
## Measurements
extra suite runs per mid-land ship: 0 (4 trains, 4 gate runs, counted by the test's gate command).
## Lessons
- a give-once grant spans a land, not a push, when the work repeats. Keep it across the loop, spend it at the last step, and say each refusal without stopping. Measure a worry about extra CPU with a counting gate before building a fix.
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
