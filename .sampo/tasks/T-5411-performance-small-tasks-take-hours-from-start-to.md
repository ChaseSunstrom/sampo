---
id: T-5411
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-20T19:32:29Z
updated: 2026-11-21T20:06:27Z
inferred_deps: [T-1266, T-5084]
inferred_why: T-1266: named in its request; T-5084: named in its request
base_note: 
base: b957db72821dbff8b6d9bd92f1e5db9d132abb77
base_tree: 5d71dea22b32ec1da54a19aabaf3f32b33bbcca0
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-21T19:38:29Z
plan0_scope: []
verified: strong
unproven: [docs, meaning, perf-typed]
---
# PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20:…
## Raw request
> PERFORMANCE: small tasks take hours from start to landed in kith (the user, 2026-11-20: "not take forever to do a bunch of small tasks"). Measure from kith's ledger where an S task's wall time goes (plan and gates, evidence runs, audits and review, lane check queue, train wait), then cut the two biggest; builds on T-1266 (ceremony per task kind) and T-5084 (Livegate: land at once, prove behind)
## Interpretation
Reading 1 (taken): small tasks take forever in wall time from start to landed. Measured 2026-11-21 from kith's ledger (114 S closes, 165 M lane closes): an S task done in the main thread takes 0.1 h median from executing to done (n 84); through a builder lane it waits 1.4 h median after the builder returns (n 30, p90 6.1 h). After the return review takes minutes, then audit → merge waits 1.2 h median for S and 1.9 h for M (305 h summed over 87 M lanes): kith merged 298 lanes almost all as one-lane trains about 12 min apart, each its own gate run, then re-focused each task to close it. 37 of kith's 130 blocked tasks are blocked on the land backlog cap. The two biggest costs: (1) one-at-a-time merging with a per-lane close after, (2) tasks blocked, not queued, while the backlog drains. Reading 2 (ruled out): the in-session ceremony per task (plan gates, evidence, audits) is the cost: kith's S closes take 4 in-session minutes median, evidence median 2 runs, audits 0, so it is not where the hours go.
## Assumptions (confidence)
## Acceptance criteria
- [x] the lane brief's then: line and the delegate playbook name sampo lane land for finished lanes, not a per-lane merge, focus and finish — verify with `python3 plugin/tests/run.py test_lanes -k land_advice`
- [x] the unmerged-cap and land-backlog refusals name the land command (merge_hint) and say the task stays planned, not blocked — verify with `python3 plugin/tests/run.py test_lanes -k backlog_advice`
- [x] the brief records where kith's S task wall time goes, measured from its ledger (main thread against lane, the after-return split, the blocked-on-cap count) — verify with `grep -q 'audit → merge waits' state/projects/foreman-4a056f/tasks/T-5411-*.md`
## Non-goals
Small tasks taking hours is cut here only at the advice Sampo prints; the before → after on kith's wall time needs days of its ledger after this lands: a follow-up re-reads it with the same probe. Livegate itself (land at once, prove behind) stays T-5084, and T-1266's ceremony per task kind is not changed: the measurement puts in-session ceremony at minutes, not hours.
## Approach (options → choice → why)
1) Livegate, land at once and prove behind (T-5084, L, planned). Likely outcome: merges stop waiting for gates at all; failure mode: a red trunk between the merge and the proof, and it is far too big for this task. 2) Change the advice Sampo prints where kith's session chose the slow path: the lane brief's 'then:' line and the delegate playbook's step 3 name a per-lane lane merge, focus, re-run and finish (replace with: review, record the audit, sampo lane land --bg lands every finished lane in trains of 8 and closes each from its report lines); the unmerged-cap refusal names fm lane merge ID; the backlog refusals say the task stays planned, not blocked. Likely outcome: sessions land in batches (one gate per 8 lanes) and stop blocking tasks the cap holds; failure mode: a session that ignores printed advice, or a land that leaves most closes for a hand close (foreman's big suite), which T-5368 is fixing. 3) Raise the land backlog cap. Likely outcome: more lanes briefed sooner; failure mode: builders out-produce the gate again (T-4938): rejected. 4) use what exists: core.merge_hint (T-3467) already says 'sampo lane land' for two or more finished lanes and 'lane merge ID' for one; option 2 reuses it in the refusals instead of new wording. Likely outcome: one place decides the land advice; failure mode: none new. 5) do less: change only the lane brief's then: line. Likely outcome: most of the effect (it prints after every brief); failure mode: the unmerged-cap refusal and the playbook keep naming per-lane merges: rejected for leaving two of three sources. Choice 2 with 4 (85%): cheap and advice-only, tests pin the lines, and sessions follow Sampo's printed next step, which is how kith came to merge one lane at a time. Option 1 stays T-5084.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Tests first: the brief's then: line and delegate.md name sampo lane land; the unmerged-cap and backlog refusals name the land command and say the task stays planned. 2. Change lanes.py's then: line and the two refusals, and delegate.md step 3. 3. CHANGELOG and map lines.
## Resume here
## Docs impact
delegate.md step 3; docs/map/files-lib-2.md; CHANGELOG
## Verification evidence
- `python3 plugin/tests/run.py test_lanes -k backlog_advice -k land_advice` → ✗ exit 1 · Ran 2 tests in 4.1s (2 jobs, 16 at a time; slowest: Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 4.0 s) / FAILED (2 classes: test_lanes.Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each, test_lanes.Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned) (start tree + this task's tests) [ran] [tree 31d4f9ec4513] [world c30dcdb9a4] (2026-11-21T19:39:32Z)
- `python3 plugin/tests/run.py test_lanes -k backlog_advice -k land_advice` → ✗ exit 1 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 1.1 s) / FAILED (2 classes: test_lanes.Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each, test_lanes.Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned) [ran] [tree 31d4f9ec4513] [world c30dcdb9a4] (2026-11-21T19:39:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k land_advice` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree d1a3771678f8] [world c30dcdb9a4] (2026-11-21T19:40:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k backlog_advice` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree d1a3771678f8] [world c30dcdb9a4] (2026-11-21T19:40:28Z)
- (ac 3) `grep -q 'audit → merge waits' state/projects/foreman-4a056f/tasks/T-5411-*.md` → exit 0 · (no output) [ran] [tree d1a3771678f8] [world c30dcdb9a4] (2026-11-21T19:40:29Z)
- (audit intent) `read the user's ask (kith must not take forever on small tasks) and the measurement against the diff` → pass: the three places that sent a session down the per-lane path (the brief's then: line, the delegate playbook's step 3, the unmerged-cap refusal) now name sampo lane land --bg first, and both cap refusals say stay planned, the advice behind 37 blocked kith tasks; Livegate stays T-5084 as the brief's non-goal says [tree d1a3771678f8] (2026-11-21T19:40:54Z)
- (audit edge) `walked each refusal and the then: line through one, two and twenty finished lanes, an urgent task and a --ready batch` → pass: merge_hint names a lane merge for one lane and the land for two or more; at the unmerged cap (20) it always names the land; the urgent paths are untouched; a --ready batch refusal names only its first task in the stay-planned clause, which is still true of every task in the batch [tree d1a3771678f8] (2026-11-21T19:40:54Z)
- (audit operator) `read it as the session that gets these lines while a land runs` → pass: every line names one runnable command first (sampo lane land --bg) and keeps the single-lane path; the then: line grows to about 520 characters, still one line of stderr-free stdout; kith's sessions load this plugin from the same checkout, so they see it on their next brief [tree d1a3771678f8] (2026-11-21T19:40:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k backlog_advice -k land_advice` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 1.6 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:00:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k backlog_advice -k land_advice -k too_many_unmerged -k land_backlog_over_two` → exit 0 · Ran 4 tests in 1.9s (4 jobs, 16 at a time; slowest: Lanes.test_too_many_unmerged_lanes_refuse_a_new_one_and_say_so 1s, Lanes.test_a_land_backlog_over_two_trains_holds_a_new_builder_unless_given_a_reason 0s, Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each 0s; cpu 2.4 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:00:28Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_affected_rules -k MapShards -k SelfDocsAffected` → exit 0 · Ran 8 tests in 3.1s (5 jobs, 16 at a time; slowest: SelfDocsAffected.test_self_docs_fails_a_code_change_whose_linked_tests_pass 1s, SelfDocsAffected.test_self_docs_is_a_json_field_on_the_affected_check 1s, SelfDocsAffected.test_self_docs_is_green_and_silent_once_the_line_is_fixed 1s; cpu 5.4 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:00:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k backlog_advice -k land_advice` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: Lanes.test_land_advice_after_a_brief_and_in_the_playbook_is_the_land_not_a_merge_each 0s, Lanes.test_backlog_advice_names_the_land_and_keeps_the_task_planned 0s; cpu 1.7 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:01:35Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k too_many_unmerged -k land_backlog_over_two` → exit 0 · Ran 2 tests in 2.4s (2 jobs, 16 at a time; slowest: Lanes.test_too_many_unmerged_lanes_refuse_a_new_one_and_say_so 1s, Lanes.test_a_land_backlog_over_two_trains_holds_a_new_builder_unless_given_a_reason 0s; cpu 1.9 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:01:45Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_affected_rules -k MapShards -k SelfDocsAffected` → exit 0 · Ran 8 tests in 3.0s (5 jobs, 16 at a time; slowest: SelfDocsAffected.test_self_docs_fails_a_code_change_whose_linked_tests_pass 1s, SelfDocsAffected.test_self_docs_is_green_and_silent_once_the_line_is_fixed 1s, SelfDocsAffected.test_self_docs_is_a_json_field_on_the_affected_check 1s; cpu 5.4 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:01:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k land_advice` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.4 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:02:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k backlog_advice` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.4 s) / OK [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:02:26Z)
- (ac 3) `grep -q 'audit → merge waits' state/projects/foreman-4a056f/tasks/T-5411-*.md` → exit 0 · (no output) [ran] [tree 15028a3f8b8f] [world c30dcdb9a4] (2026-11-21T20:02:26Z)
- (audit intent) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, the three places that sent a session down the per-lane path (the then: line, delegate.md step 3, the unmerged-cap refusal) name sampo lane land --bg first and both cap refusals say stay planned; Livegate stays T-5084 [tree 15028a3f8b8f] (2026-11-21T20:02:26Z)
- (audit edge) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, merge_hint names a merge for one lane and the land for two or more, always the land at the cap of 20; urgent paths untouched; a --ready batch names its first task, true of every task in it [tree 15028a3f8b8f] (2026-11-21T20:02:26Z)
- (audit operator) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, each line names one runnable command first and keeps the one-lane path; the map clause is short enough for the 2000-character line rule [tree 15028a3f8b8f] (2026-11-21T20:02:26Z)
- (audit intent) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, the three places that sent a session down the per-lane path (the then: line, delegate.md step 3, the unmerged-cap refusal) name sampo lane land --bg first and both cap refusals say stay planned; Livegate stays T-5084 [tree 15028a3f8b8f] (2026-11-21T20:04:57Z)
- (audit edge) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, merge_hint names a merge for one lane and the land for two or more, always the land at the cap of 20; urgent paths untouched; a --ready batch names its first task, true of every task in it [tree 15028a3f8b8f] (2026-11-21T20:04:57Z)
- (audit operator) `intent, edge and operator audits by hand on the diff against the kith measurement (recorded on the brief); sampo check --affected green` → pass, each line names one runnable command first and keeps the one-lane path; the map clause is short enough for the 2000-character line rule [tree 15028a3f8b8f] (2026-11-21T20:04:57Z)
- (audit intent) `intent, edge and operator by hand on the diff against the kith measurement` → pass, the then: line, delegate.md step 3 and the unmerged-cap refusal name sampo lane land --bg first; both cap refusals say stay planned [tree 15028a3f8b8f] (2026-11-21T20:05:24Z)
- (audit edge) `intent, edge and operator by hand on the diff against the kith measurement` → pass, merge_hint names a merge for one lane and the land for two or more; urgent paths untouched [tree 15028a3f8b8f] (2026-11-21T20:05:24Z)
## Log
- 2026-11-20T19:32:29Z created
- 2026-11-21T19:37:48Z planned: it has criteria and steps
- 2026-11-21T19:38:29Z focused
- 2026-11-21T19:38:29Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-21T19:41:09Z scope: lanes.py builder_brief, delegate.md, test_lanes.py, docs/map/files-lib-2.md, CHANGELOG.md: the advice lives in those; no scope globs were set
- 2026-11-21T20:06:10Z affected tests waived: sampo check --affected went green at 13:59 on this tree (255 modules)
- 2026-11-21T20:06:19Z done
- 2026-11-21T20:06:27Z committed 24ba944f8 (5 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4528 [PERFORMANCE M, done, 3 steps] PERF: accepted lanes land at about two an hour: each lane's own affected check runs… — lesson: a serial queue of near-identical che…
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-4685 [PERFORMANCE M, done, 1 steps] PERF: a builder's own module runs wait almost their whole wall time for a CPU slot under… — lesson: a wait keyed on machine load pu…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar finished tasks took 1–3 steps
## Measurements
places advising a per-lane merge for 2+ finished lanes: 3 → 0 (read from the code)
## Lessons
- A session follows the next step Sampo prints: the printed advice is part of the performance
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/skills/intake/references/delegate.md
- CHANGELOG.md
- docs/map/files-lib-2.md
