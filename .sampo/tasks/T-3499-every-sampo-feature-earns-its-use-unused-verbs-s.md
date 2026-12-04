---
id: T-3499
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T19:05:56Z
updated: 2026-11-18T11:39:17Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:13:51Z
plan0_scope: []
predict_noted: 2026-11-06T19:26:36Z
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: a46b2b0b0b6cee9d4736fffbb73f2d2901a505bb
verified: strong
unproven: [docs]
---
# Every Sampo feature earns its use: unused verbs, skills and playbooks whose situation holds now are named, and the read-only ones run themselves
## Raw request
> Every Sampo feature earns its use: unused verbs, skills and playbooks whose situation holds now are named, and the read-only ones run themselves
## Interpretation
Reading 1 (chosen): name the unused features whose situation holds now, with numbers, in sampo next (a self-check), and let the night run the read-only ones; sampo usage counts unused features with no probe. Reading 2 (ruled out): auto-run every unused verb or trim unused features from the plugin; running write verbs unasked is unsafe and trimming loses features the user wants used, not removed.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo next names an unused verb, skill or playbook whose situation holds now with its numbers (tidy: stale worktrees and days since the last tidy; release: unreleased changelog lines and days since the version moved; debug-test: failed closes today with the skill never loaded; doctor: days since it ran), the drive runs the read-only ones itself, and sampo usage counts the features with no situation yet — verify with `python3 plugin/tests/run.py test_fits`
## Non-goals
## Approach (options → choice → why)
1) A new sampo fits verb the night calls. Likely outcome: works, but adds a verb to an already 171-verb CLI that itself goes unused. 2) Probes inline in selfcheck.py. Fails if: the night and usage need them too, then they're imported from a check module. 3) fits.py PROBES dict + selfcheck.feature_fit + night jobs named 'fits <verb>' through the existing night loop; cmd_usage's counting extracted as cost.counts(p, since) so fits shares it. Likely outcome: small diff, reuses the night's run/log/breaker and selfcheck's 5 min cache. 4) do less: only the self-check line, no night job. Fails if: read-only reports still never run, the user's ask. Choice 3 (80%): smallest diff covering all four asks; reuses doctor.check_release_age, ledger close_affected, meta last_tidy (+ doctor_at, written by cmd_doctor) and one git worktree list.
## Risks and rollback
## Execution prompt
## Steps
1. [x] situation probes (fits.py), each a cheap state read returning a line or None, test-first
2. [x] self-check line plus the drive running read-only verbs itself
3. [x] sampo usage: features with no situation, most-used-by-description first
## Resume here
## Docs impact
docs/map/files-lib-4.md: fits.py
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_fits` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 32.3s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree f7cbdd887db5] [world 2f1906870a] (2026-11-06T19:16:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_fits` → exit 0 · Ran 7 tests in 15.5s (1 jobs, 16 at a time; slowest: Fits 4s) / OK [ran] [tree e8d65afbda4f] [world 2f1906870a] (2026-11-06T19:26:09Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_fits test_selfcheck test_night` → exit 0 · Ran 68 tests in 5.9s (26 jobs, 16 at a time; slowest: Fits 4s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 2s, NightInstall 2s) / OK [ran] [tree e8d65afbda4f] [world 2f1906870a] (2026-11-06T19:26:19Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_fits test_cost` → exit 0 · Ran 29 tests in 3.8s (17 jobs, 16 at a time; slowest: Fits 3s, SkillUsage 2s, TaskCostCap.test_a_cap_hit_asks_for_a_checkpoint_and_no_cap_changes_nothing 1s) / OK [ran] [tree e8d65afbda4f] [world 2f1906870a] (2026-11-06T19:26:30Z)
- (audit intent) `reviewer read fits.py, selfcheck.feature_fit, night jobs and tests` → unused features whose situation holds are named; read-only ones run at night [tree 80e0a09bb135] (2026-11-18T04:04:48Z)
- (audit adversary) `reviewer checked the verbs the night may run` → only doctor, tidy (a dry run), usage and repeats; probe errors swallowed; cost 0 [tree 80e0a09bb135] (2026-11-18T04:04:49Z)
- (audit maintainer) `reviewer read the remerge diff for night, selfcheck, tests and docs map` → trunk's act code, spar and priority preexec kept [tree 80e0a09bb135] (2026-11-18T04:04:49Z)
- (audit intent) `re-read the lane tip a3e687dee against the criteria` → met: feature_fit still names the top 2 fits and now says how many more it left out (c.joinmore) [tree 65a653555d19] (2026-11-18T10:17:38Z)
- (audit adversary) `an empty or one-item fit list` → held: empty returns None as before; two or fewer adds no left-out suffix (joinmore) [tree 65a653555d19] (2026-11-18T10:17:38Z)
- (audit maintainer) `read a3e687dee (selfcheck.py and test_fits.py, one line each)` → held: the shared joinmore helper, the test pins the suffix; test_left_out green on trunk [tree 65a653555d19] (2026-11-18T10:17:38Z)
- (ac 1) `python3 plugin/tests/run.py test_fits` → exit 0 · Ran 7 tests in 7.7s (1 jobs, 8 at a time; slowest: Fits 4s; cpu 7.5 s) / OK [ran] [tree 1cd2d6e60479] [world c30dcdb9a4] (2026-11-18T11:37:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a3e687dee)` → as recorded before the merge, after lane tip a3e687dee [tree 1cd2d6e60479] (2026-11-18T11:37:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a3e687dee)` → as recorded before the merge, after lane tip a3e687dee [tree 1cd2d6e60479] (2026-11-18T11:37:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a3e687dee)` → as recorded before the merge, after lane tip a3e687dee [tree 1cd2d6e60479] (2026-11-18T11:37:05Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2, re-read at the lane tip at 04:17 (recorded on the task); landed through train 2's gate` → met; unused features whose situation holds are named, read-only ones run at night, and feature_fit says how many more it left out [tree 595525860cea] (2026-11-18T11:38:48Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2, re-read at the lane tip at 04:17 (recorded on the task); landed through train 2's gate` → the night runs only doctor, tidy (dry), usage and repeats; probe errors are swallowed; an empty or one-item fit list adds no suffix (held) [tree 595525860cea] (2026-11-18T11:38:48Z)
## Log
- 2026-11-06T19:05:56Z created
- 2026-11-06T19:06:15Z lane: ~/.claude/foreman.lanes/T-3499 on foreman/T-3499
- 2026-11-06T19:13:49Z focused
- 2026-11-06T19:13:51Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T09:46:57Z focused
- 2026-11-08T06:09:33Z land: parked: conflicts with an earlier lane in the train: docs/map/files-lib-3.md
- 2026-11-18T03:23:18Z focused
- 2026-11-18T03:26:37Z focused
- 2026-11-18T03:26:56Z focused
- 2026-11-18T04:04:50Z check started on c93e5a08c (pid 1196780, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3499.log)
- 2026-11-18T04:19:35Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged foreman/T-3499 in merge train
- 2026-11-18T10:07:39Z verified: the full suite is green on 598919ed6, which contains a46b2b0b0
- 2026-11-18T10:12:51Z land --merged: left active: its audits predate the lane tip a3e687dee: review it again
- 2026-11-18T11:37:36Z done
- 2026-11-18T11:37:39Z committed faa4f0b03 (1 file)
- 2026-11-18T11:37:46Z lane removed: ~/.claude/foreman.lanes/T-3499
- 2026-11-18T11:39:17Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- T-2878 [FEATURE L, planned, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- decision 2026-11-05: [costly] T-3219: the standing core yes now passes self-change gate holds made only of footprint, verb-count or hook-speed rows, per the user's 'I sa…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: Every Sampo feature earns its use: unused verbs, skills and playbooks whose situation holds now are named, and the read-only ones run themselves at night (fits.py, T-3499).
TITLE: Unused features whose situation holds are named; read-only ones run at night (T-3499)
LESSON: An unused feature is found by its situation, not its call count: name the situation it serves, check it holds now, and let only read-only verbs run unasked.
DOCS: docs/map/files-lib-4.md: fits.py
## Lessons
- An unused feature is found by its situation, not its call count: name the situation it serves, check it holds now, and let only read-only verbs run unasked.
- An unused feature is found by its situation, not its call count: name the situation it serves, check it holds now, and let only read-only verbs run unasked.
## Files touched
- CHANGELOG.md
- docs/map/files-lib-2.md
- plugin/lib/fmfits.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/fits.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_fits.py
- plugin/tests/test_night.py
