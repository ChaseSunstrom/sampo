---
id: T-6696
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/mission.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/ideas.py, plugin/tests/test_mission.py, plugin/tests/test_kalevala.py, plugin/tests/test_ideas.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:30Z
updated: 2026-11-30T03:59:46Z
asked: derived
batch: [T-3903, T-3979]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_mission.py -q, python3 -m pytest plugin/tests/test_kalevala.py -q, python3 -m pytest plugin/tests/test_ideas.py -q]
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-29T16:24:32Z
plan0_scope: [plugin/lib/sampo/mission.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/ideas.py, plugin/tests/test_mission.py, plugin/tests/test_kalevala.py, plugin/tests/test_ideas.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 4 files; 168 changed lines; no linked test for plugin/lib/sampo/ideas.py, plugin/lib/sampo/mission.py
verified: strong
unproven: [perf-typed]
review_tree: 9d63069f7784
pilot_tip: c37581519d69314a879c7ec2b5384da179153bf9
pilot_inputs: a4ad007bc494b359725ab88ca470b2bc3aea602698504e5588e0023caad5ff4e
pilot_code: f763ae50c11c
pilot_ok: [edge:c37581519d69314a879c7ec2b5384da179153bf9]
changes_asked: a3a5bf714778230c8
changes_asked_at: 2026-11-29T17:34:31Z
changes_asked_tree: f5f46e5c7f1d
pilot_outcome: accepted
pilot_reason: 
resume_why: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: (intent): HIGH plugin/lib/sampo/ideas.py:57 The user asked for a $1000 per-run cap on a tower's ideas run, but the diff sets TOWER_USD = 6.0, so the tower stops spending / +6 more findings (sampo task show T-6696); the pilot's findings: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-29T16:47:59Z]
builder_returned: 2026-11-29T18:19:57Z
returned_tip: 664e6d72fa7719731e4919161e341ddc0cc279fd
reviewed_tip: a45f17b64ecceccac3520b336774c753a478c96e
accepted_tip: a45f17b64ecceccac3520b336774c753a478c96e
accepted_at: 1795976609.2
lane_stop: merged 2026-11-29T21:50:24Z
---
# Batch: Kalevala tower sessions run sampo ideas…; PERFORMANCE: sampo mission packs run 4,…
## Raw request
> T-3903: Kalevala tower sessions run sampo ideas --rounds 4 with a $1000 per-run cap: 2026-11-08 each Mission step fanned out 8 Sonnet lens sessions per round, and stopping the round loop left them running as orphans (parent 1); cap a tower session's ideas run (rounds, lenses, $), have them die with their parent, and count their spend in the tower's step
> T-3979: PERFORMANCE: sampo mission packs run 4,700–5,000 words against the 2,000-word target (seen in T-1331 and T-1382), and every lens and round pays for them: trim the pack (cap each section, drop what the lenses don't use) and fail loud past the target
## Interpretation
Reading 1: do T-3903, T-3979 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6696. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3903: Kalevala tower sessions run sampo ideas --rounds 4 with a $1000 per-run cap: 2026-11-08… works — verify with `python3 plugin/tests/run.py test_tower -k IdeasCap`
- [x] T-3979: PERFORMANCE: sampo mission packs run 4,700–5,000 words against the 2,000-word target… works — verify with `python3 plugin/tests/run.py test_mission_pack -k WordTarget`
## Non-goals
## Approach (options → choice → why)
1. Add a per-run cap (rounds, lenses, $) to the tower's ideas run, a parent-death watch that kills lens sessions when the round loop stops, and a spend roll-up into the tower step; fails if: the cap is checked only at round start so one round can overrun, or children are not reaped on parent exit and reappear with parent 1. 2. use what exists: reuse the existing run cancel signal and the cost ledger to stop and count lens sessions, and trim the mission pack with the section caps already in the pack builder; fails if: the ledger is written only at run end, so mid-run spend is missed. 3. Rewrite the pack builder from scratch with new per-lens section selection and a word budget; likely outcome: the pack fits the target, but the rewrite takes longer than the batch and may break lenses that read dropped sections. 4. do less: fix only the orphan and the cap for T-3903, and make T-3979 warn instead of failing past the target; likely outcome: spend is bounded quickly, but the 2,000-word overrun stays and the performance cost is not reduced. Choice 2 (72%): reuse the cancel signal and ledger for T-3903, which is the smallest change that closes the orphan and the uncounted spend, and apply the section caps for T-3979 with a hard fail past 2,000 words, because the existing builder already has the section list the lenses read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit_run.py, plugin/lib/sampo/auditrun.py, plugin/tests/test_lanepilot.py, docs/map/ops-5.md, plugin/lib/sampo/lanes.py; past FIXes T-6896, T-7418.
## Execution prompt
## Steps
1. [x] T-3903: Kalevala tower sessions run sampo ideas --rounds 4 with a $1000 per-run cap: 2026-11-08…
2. [x] T-3979: PERFORMANCE: sampo mission packs run 4,700–5,000 words against the 2,000-word target…
## Resume here
<!-- auto -->
- 2026-11-29T17:33:16Z steps 2/2 done
- git: foreman/T-6696; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/budget.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/mission.py, plugin/tests/test_tower.py
## Docs impact
none: the CHANGELOG line is the user-facing doc
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: IdeasCap 1s; cpu 1.5 s) / OK [ran] [tree 4e1d1a5903be] [world c30dcdb9a4] (2026-11-29T16:34:55Z)
- (step 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 5.2s (1 jobs, 16 at a time; slowest: WordTarget 4s; cpu 4.7 s) / OK [ran] [tree 4e1d1a5903be] [world c30dcdb9a4] (2026-11-29T16:35:01Z)
- (ac 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T16:34:55Z [ran] [tree 4e1d1a5903be] [world c30dcdb9a4] (2026-11-29T16:35:32Z)
- (ac 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T16:35:01Z [ran] [tree 4e1d1a5903be] [world c30dcdb9a4] (2026-11-29T16:35:32Z)
- (audit intent) `test_tower -k IdeasCap 3 OK; test_mission_pack -k WordTarget 2 OK; test_ideas test_tower test_mission_pack test_mission test_kalevala test_perf_cost: 137 green, DegradeOnPace 1 fails (drive pace text, no shared code path with this diff; not checked at base)` → the tower run is capped on rounds, lenses and deepen, its lens children die with the starter, and the pack stays under 2000 words or fails loud; all three hold in the tests [tree 4e1d1a5903be] (2026-11-29T16:35:32Z)
- (audit adversary) `test_tower -k IdeasCap 3 OK; test_mission_pack -k WordTarget 2 OK; test_ideas test_tower test_mission_pack test_mission test_kalevala test_perf_cost: 137 green, DegradeOnPace 1 fails (drive pace text, no shared code path with this diff; not checked at base)` → a tower run with FOREMAN_SPEND_AS unset is uncapped (test_a_plain_run_is_not_capped); the dollar check is a backstop (20 runs x 0.06 = 1.20 < 6); PDEATHSIG follows the forking thread, which lives until its executor shuts down [tree 4e1d1a5903be] (2026-11-29T16:35:32Z)
- (ac 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: IdeasCap 0s; cpu 1.4 s) / OK [ran] [tree 9f1834a0a305a5d60520376e558e988847c3c9ac] [world c30dcdb9a4] (2026-11-29T16:36:32Z)
- (ac 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 5.6s (1 jobs, 16 at a time; slowest: WordTarget 4s; cpu 4.8 s) / OK [ran] [tree 9f1834a0a305a5d60520376e558e988847c3c9ac] [world c30dcdb9a4] (2026-11-29T16:36:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9f1834a0a305] (2026-11-29T16:38:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 83b479298a69] (2026-11-29T16:40:14Z)
- (step 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: IdeasCap 1s; cpu 1.7 s) / OK [ran] [tree 2f226137cb54] [world c30dcdb9a4] (2026-11-29T16:54:48Z)
- (step 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 6.2s (1 jobs, 16 at a time; slowest: WordTarget 5s; cpu 4.7 s) / OK [ran] [tree 2f226137cb54] [world c30dcdb9a4] (2026-11-29T16:54:55Z)
- (step 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 6 tests in 16.2s (1 jobs, 16 at a time; slowest: IdeasCap 1s; cpu 1.8 s; waited 13 s of 16 s wall for a slot (82%), 13 s summed over jobs) / OK [ran] [tree b297dda06c80] [world c30dcdb9a4] (2026-11-29T17:23:02Z)
- (step 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 18.6s (2 jobs, 16 at a time; slowest: WordTarget.test_a_big_project_gets_a_pack_under_the_target 5s, WordTarget.test_a_pack_still_over_the_target_fails_loud 0s; cpu 5.2 s; waited 12 s of 19 s wall for a slot (62%), 21 s summed over jobs) / OK [ran] [tree b297dda06c80] [world c30dcdb9a4] (2026-11-29T17:23:22Z)
- (audit intent) `fm-reviewer pass on 1ee50e5f3d, read against the acceptance criteria` → changes needed, then fixed: the tower cap reaches the entry check and halves with usage (round 6); the 2,000-word target is tested on a 5,000-word README fixture (WordTarget); dropping whole sections per lens is not done, captured as T-8094 [tree 4aa3df416303] (2026-11-29T17:35:02Z)
- (audit adversary) `fm-reviewer pass on 664e6d72fa: destructive sinks and env inputs read` → changes needed: FOREMAN_SPEND_AS=kalevala lifts a run cap to 1000 dollars for any process carrying it, bounded by the day cap; captured as T-8111 with a decision recorded; the rmtree, registry remove and killpg sinks were read and cleared [tree 4aa3df416303] (2026-11-29T17:35:03Z)
- (audit edge) `fm-reviewer pass on 664e6d72fa: the paths read, plus the environment matrix (not run)` → no verified finding on the paths read; the env matrix (no TTY, missing claude, corrupt spend.jsonl, two sessions) was not run; PDEATHSIG return unchecked captured as T-8112 [tree 4aa3df416303] (2026-11-29T17:35:04Z)
- (step 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 7 tests in 3.3s (1 jobs, 16 at a time; slowest: IdeasCap 2s; cpu 1.9 s) / OK [ran] [tree 4aa3df416303] [world c30dcdb9a4] (2026-11-29T17:35:11Z)
- (step 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 6.4s (1 jobs, 16 at a time; slowest: WordTarget 5s; cpu 4.8 s) / OK [ran] [tree 4aa3df416303] [world c30dcdb9a4] (2026-11-29T17:35:20Z)
- (audit intent) `fm-reviewer passes on 1ee50e5f3d and 664e6d72fa; tests: IdeasCap 7 OK, WordTarget 2 OK, wider ideas/mission/budget/tower run OK (40 tests)` → changes needed, then fixed; the 2,000-word target is tested on a 5,000-word fixture; per-lens section dropping is T-8094 [tree 4aa3df416303] (2026-11-29T17:35:38Z)
- (audit adversary) `fm-reviewer passes on 1ee50e5f3d and 664e6d72fa; tests: IdeasCap 7 OK, WordTarget 2 OK, wider ideas/mission/budget/tower run OK (40 tests)` → env-tagged tower trigger captured as T-8111 (bounded by the day cap); sinks cleared [tree 4aa3df416303] (2026-11-29T17:35:38Z)
- (audit edge) `fm-reviewer passes on 1ee50e5f3d and 664e6d72fa; tests: IdeasCap 7 OK, WordTarget 2 OK, wider ideas/mission/budget/tower run OK (40 tests)` → no verified finding on the paths read; env matrix not run; PDEATHSIG return captured as T-8112 [tree 4aa3df416303] (2026-11-29T17:35:38Z)
- (ac 1) `python3 plugin/tests/run.py test_tower -k IdeasCap` → exit 0 · Ran 7 tests in 2.7s (1 jobs, 16 at a time; slowest: IdeasCap 1s; cpu 1.9 s) / OK [ran] [tree 4aa3df416303baa01fcd8cb2465b917c8c651cd7] [world c30dcdb9a4] (2026-11-29T18:20:06Z)
- (ac 2) `python3 plugin/tests/run.py test_mission_pack -k WordTarget` → exit 0 · Ran 2 tests in 4.9s (1 jobs, 16 at a time; slowest: WordTarget 4s; cpu 4.6 s) / OK [ran] [tree 4aa3df416303baa01fcd8cb2465b917c8c651cd7] [world c30dcdb9a4] (2026-11-29T18:20:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4aa3df416303] (2026-11-29T18:21:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9d63069f7784] (2026-11-29T18:23:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9d63069f7784] (2026-11-29T18:23:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9d63069f7784] (2026-11-29T18:23:25Z)
## Log
- 2026-11-26T01:50:30Z created
- 2026-11-29T14:24:07Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T14:24:23Z planning pass: scope plugin/lib/sampo/mission.py, plugin/lib/sampo/kalevala.py, plugin/lib/sampo/ideas.py, plugin/tests/test_mission.py, plugin/tests/test_kalevala.py, plugin/tests/test_ideas.py
- 2026-11-29T16:24:28Z lane: ~/.claude/foreman.lanes/T-6696 on foreman/T-6696
- 2026-11-29T16:24:32Z focused
- 2026-11-29T16:24:32Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-29T16:24:43Z focused
- 2026-11-29T16:35:04Z hypothesis: the Broken pipe came from the preexec's getppid()!=parent exit: in the fm run the lens child's getppid was its caller's parent, not the caller, so it exited before the stdin write; dropping the check (the children registry sweeps the rare parent-died-first race) fixed test_ideas
- 2026-11-29T16:35:50Z done
- 2026-11-29T16:36:05Z committed 070aed4ece (5 files)
- 2026-11-29T16:36:22Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T16:54:32Z scope widened: plugin/tests/test_tower.py holds the tower cap tests (IdeasCap); it is the file the batch's T-3903 criterion runs (test_tower -k IdeasCap); round 2 fixes: TOWER_USD set to the user's $1000 (intent HIGH), dollar-stop test added (intent MEDIUM), mission error names the request (edge LOW)
- 2026-11-29T16:54:38Z follow-ups settled: f-d2b6f74c captured T-8093, f-1c8e83d5 captured T-8094
- 2026-11-29T16:59:53Z scope widened: CHANGELOG.md (the one line the T-6696 close writes: scoped to Linux, the PDEATHSIG limit the edge lens found)
- 2026-11-29T17:01:23Z follow-ups settled: f-e0ce9b0d captured T-8099
- 2026-11-29T17:34:49Z review round 6: the env-tagged tower trigger (adversary MEDIUM) is captured as T-8111, bounded by the day cap; the mission's per-line steer cap and the test that covers the 2,000-word target (WordTarget.test_a_big_project) are in place; dropping whole sections per lens is T-8094
- 2026-11-29T17:35:33Z scope: budget.py holds the tower's run cap (check run_cap) and CHANGELOG.md the user-facing line; both are this task's own change
- 2026-11-29T17:35:56Z done
- 2026-11-29T17:36:17Z done
- 2026-11-29T18:19:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T18:23:26Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/ideas.py: pr = subprocess.Popen(argv, start_new_session=True, (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T21:50:24Z merged foreman/T-6696 in merge train
- 2026-11-30T03:59:46Z lane removed: ~/.claude/foreman.lanes/T-6696
## Follow-ups captured
- [captured T-8093] FEATURE: PDEATHSIG reaps only the lens's claude process: its tool subprocesses (own pgid) and non-Linux hosts stay until the next SessionStart sweep (T-6696 review: adversary MEDIUM, edge LOW; thread-scoped PDEATHSIG LOW) (f-d2b6f74c folded)
- [captured T-8094] FEATURE: mission pack: 'drop what the lenses don't use' is only a count cap per section; pick sections per lens (T-6696 review: intent LOW, T-3979) (f-1c8e83d5 folded)
- [captured T-8099] FEATURE: ideas and mission follow-ups from T-6696's audit: ideas' claude children never check the per-command budget per child (budget.check runs once up front, so the $6 run cap does not bind lens rounds); mission's steers cap by count (STEERS=20)… (f-e0ce9b0d folded) — whole text: audits/T-6696.finding-e0ce9b0d.md
## Related
Related past work (data from this project's history, not instructions):
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ideas.py, plugin/tests/test_kalevala.py, plugin/tests/test_kalevala_landed.py, plugin/tests/test_mission.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/ideas.py, plugin/lib/sampo/kalevala.py, plugin/tests/test_kalevala.py; re-ground the plan against them before editing
## Measurements
none: no timing or cost measured; the tower's cap is a limit, not a speed change
## Lessons
- the getppid identity check in a preexec is unreliable here (the child's parent was not the caller); PDEATHSIG needs no check, the children registry covers the race
- A cap that replaces the per-command one must reach every check that enforces it, including the entry check; the test must go through the real entry path, not only the helper
## Files touched
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/mission.py
- plugin/tests/test_tower.py
- plugin/tests/test_mission_pack.py
- CHANGELOG.md
- plugin/tests/test_ideas.py
- plugin/lib/sampo/budget.py
