---
id: T-6693
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/which.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_doctor_hook_fallback.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:29Z
updated: 2026-12-02T19:25:46Z
asked: derived
batch: [T-3876, T-6562]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_doctor.py -q, python3 -m pytest plugin/tests/test_doctor_hook_fallback.py -q]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T17:40:50Z
plan0_scope: [plugin/lib/sampo/which.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_doctor_hook_fallback.py]
builder_model: sonnet
review_tree: d4c4c8b806be
ptier: normal
ptier_why: claimed M; 6 files; 136 changed lines; no linked test for plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/which.py
verified: strong
unproven: [docs, meaning]
pilot_for: tip:bfc899fa90ee6dbdc865e2a321d9b20d42dbabfa
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:bfc899fa90ee6dbdc865e2a321d9b20d42dbabfa
pilot_done_tip: bfc899fa90ee6dbdc865e2a321d9b20d42dbabfa
pilot_done_at: 2026-11-30T18:39:50Z
pilot_exc_tip: bfc899fa90ee6dbdc865e2a321d9b20d42dbabfa
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T18:39:50Z
deferred_to: T-9001
deferred_tree: 79af10443722
reviewed_tip: e842fe980b3ff9eacf82a5c161c40528234ca793
accepted_tip: e842fe980b3ff9eacf82a5c161c40528234ca793
accepted_at: 1796228014.6
lane_stop: merged 2026-12-02T19:25:36Z
lane_stop_tip: bbccd1c8b3cc83c0230a6dd590db5cca06dff1b1
recoveries: [run_unfinished@2026-11-30T21:21:33Z, run_unfinished@2026-12-02T00:30:45Z, run_unfinished@2026-12-02T15:55:47Z]
builder_returned: 2026-12-02T16:16:11Z
returned_tip: e842fe980b3ff9eacf82a5c161c40528234ca793
---
# Batch: Sampo which lists a user-only skill (di…; Sampo doctor's hook log checks PASS whe…
## Raw request
> T-3876: sampo which lists a user-only skill (disable-model-invocation) as '(you type /sampo:NAME)', though the model can read its file and Sampo loads it by its triggers; name the file to read instead, and run doctor's description lint on user-only skills too
> T-6562: sampo doctor's hook log checks PASS when hooks.log can't be read (chmod 000) or two 1 MB rotations in 24 h dropped lines; WARN naming it instead (plugin/lib/sampo/doctor.py _hook_log)
> (a follow-up captured on T-5241)
## Interpretation
Reading 1: do T-3876, T-6562 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6693. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3876: Sampo which lists a user-only skill (disable-model-invocation) as '(you type… works — verify with `python3 plugin/tests/run.py test_which -k UserOnlySkill`
- [x] T-6562: Sampo doctor's hook log checks PASS when hooks.log can't be read (chmod 000) or two 1 MB… works — verify with `python3 plugin/tests/run.py test_doctor -k HookLogWarn`
## Non-goals
## Approach (options → choice → why)
1. One test-first pass for both members, then two fixes in one tree: fails if the which-listing change and the doctor change share a test module and one breaks the other's output; likely outcome: a small merge of two test edits, no real conflict. 2. use what exists: reuse Sampo's existing description lint and doctor's current _hook_log checks, adding only the user-only branch and the unreadable/rotation WARN path: fails if the lint's input is not available for user-only skills, in which case read the skill file frontmatter directly. 3. do less: fix only the doctor WARN (T-6562) and leave the which wording and the lint extension (T-3876) for later: likely outcome: the which listing stays misleading for user-only skills. Choice 1 (65%): fix both now with per-step -k runs, because both are small, touch separate functions, and the brief asks for one gate and one review.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/fmguard.py; past FIXes T-6441, T-6689, T-6706, T-6756, T-6757.
## Execution prompt
## Steps
1. [x] T-3876: Sampo which lists a user-only skill (disable-model-invocation) as '(you type…
2. [x] T-6562: Sampo doctor's hook log checks PASS when hooks.log can't be read (chmod 000) or two 1 MB…
## Resume here
<!-- auto -->
- 2026-12-02T00:35:30Z steps 2/2 done
- git: foreman/T-6693; 0 uncommitted
## Docs impact
docs/map/ops-1.md updated in bfc899fa90
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 4.5s (1 jobs, 16 at a time; slowest: UserOnlySkill 1s; cpu 1.9 s) / OK [ran] [tree e0d6898e4208] [world c30dcdb9a4] [rewound] (2026-11-30T18:06:08Z)
- (step 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: HookLogWarn 0s; cpu 1.4 s) / OK [ran] [tree e0d6898e4208] [world c30dcdb9a4] [rewound] (2026-11-30T18:06:13Z)
- `python3 plugin/tests/run.py test_which -k UserOnlySkill` → ✗ exit 1 · Ran 2 tests in 8.1s (1 jobs, 16 at a time; slowest: UserOnlySkill 1s; cpu 6.9 s) / FAILED (1 classes: test_which.UserOnlySkill) (start tree + this task's tests) [ran] [tree a99664644578] [world c30dcdb9a4] (2026-11-30T18:06:41Z)
- `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: UserOnlySkill 1s; cpu 1.7 s) / OK [ran] [tree a99664644578] [world c30dcdb9a4] (2026-11-30T18:06:41Z)
- `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → ✗ exit 1 · Ran 4 tests in 7.6s (1 jobs, 16 at a time; slowest: HookLogWarn 0s; cpu 6.7 s) / FAILED (1 classes: test_doctor.HookLogWarn) (start tree + this task's tests) [ran] [tree a99664644578] [world c30dcdb9a4] (2026-11-30T18:06:52Z)
- `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: HookLogWarn 0s; cpu 1.3 s) / OK [ran] [tree a99664644578] [world c30dcdb9a4] (2026-11-30T18:06:52Z)
- (audit intent) `sampo:fm-reviewer a49db14865c6feb3c` → approve with nits, 0 findings [tree a99664644578] (2026-11-30T18:11:02Z)
- (audit operator) `sampo:fm-reviewer a49db14865c6feb3c` → approve with nits, 0 findings [tree a99664644578] (2026-11-30T18:11:02Z)
- (audit intent) `fm-reviewer` → ok: both asks implemented in code; AC verify commands run green after the fixes [tree 9778a9762a28] (2026-11-30T18:11:46Z)
- (audit adversary) `fm-reviewer` → LOW which.py load line: raw path now passed through c.plain (fixed) [tree 9778a9762a28] (2026-11-30T18:11:47Z)
- (audit edge) `fm-reviewer` → LOW hooks.py: .dropped now appended only after os.replace succeeds (fixed); race of two rotations records one each [tree 9778a9762a28] (2026-11-30T18:11:47Z)
- (audit operator) `fm-reviewer` → ok: added work runs only on rotation (one stat, one append); doctor reads two files of at most 1 MB [tree 9778a9762a28] (2026-11-30T18:11:48Z)
- (audit maintainer) `fm-reviewer` → MEDIUM: chmod 000 tests skipped under root, so the AC could pass unexercised; fixed by patching doctor._read (no skip path left) [tree 9778a9762a28] (2026-11-30T18:11:49Z)
- (ac 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: UserOnlySkill 1s; cpu 1.7 s) / OK [ran] [tree 9778a9762a28] [world c30dcdb9a4] (2026-11-30T18:18:50Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: HookLogWarn 0s; cpu 1.3 s) / OK [ran] [tree 9778a9762a28] [world c30dcdb9a4] (2026-11-30T18:18:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7ef4acd7162c] (2026-11-30T18:35:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7ef4acd7162c] (2026-11-30T18:35:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 7ef4acd7162c] (2026-11-30T18:35:48Z)
- (ac 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 8.5s (1 jobs, 16 at a time; slowest: UserOnlySkill 1s; cpu 7.3 s) / OK [ran] [tree 814d2b3c7d941fb31699867984f6c60676e36088] [world c30dcdb9a4] (2026-11-30T18:38:45Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: HookLogWarn 0s; cpu 1.4 s) / OK [ran] [tree 814d2b3c7d941fb31699867984f6c60676e36088] [world c30dcdb9a4] (2026-11-30T18:38:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:39:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:39:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:39:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:39:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:42:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 814d2b3c7d94] (2026-11-30T18:42:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 79af10443722] (2026-11-30T18:46:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 79af10443722] (2026-11-30T18:46:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 79af10443722] (2026-11-30T18:46:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 79af10443722] (2026-11-30T18:46:08Z)
- (audit maintainer) `fm audit run (findings deferred to T-9001)` → ok [tree 79af10443722] (2026-11-30T18:46:08Z)
- (audit intent) `sampo:fm-reviewer a9d88cae6a000f639` → approve with nits, 1 finding [tree 79af10443722] (2026-12-02T00:36:13Z)
- (audit adversary) `sampo:fm-reviewer a9d88cae6a000f639` → approve with nits, 0 findings [tree 79af10443722] (2026-12-02T00:36:13Z)
- (audit edge) `sampo:fm-reviewer a9d88cae6a000f639` → approve with nits, 2 findings [tree 79af10443722] (2026-12-02T00:36:13Z)
- (audit operator) `sampo:fm-reviewer a9d88cae6a000f639` → approve with nits, 1 finding [tree 79af10443722] (2026-12-02T00:36:13Z)
- (audit maintainer) `sampo:fm-reviewer a9d88cae6a000f639` → approve with nits, 0 findings [tree 79af10443722] (2026-12-02T00:36:13Z)
- (audit intent) `fm-reviewer intent lens: read the brief and diff, checked both criteria against code, ran both lane acceptance commands` → clean: the CHANGELOG line nit fixed (dropped, convention 631a758db6) [tree df0f22fcdd83] (2026-12-02T00:37:09Z)
- (audit adversary) `fm-reviewer adversary lens: destructive sinks, kill_group path via killsafe, which.py load line, new subprocess or env` → clean: no findings [tree df0f22fcdd83] (2026-12-02T00:37:11Z)
- (audit edge) `fm-reviewer edge lens: clock moved back in _hook_log_gap; _unreadable cost; unreadable folders` → 2 LOW captured as T-9794 (clock skew, _unreadable reads whole log) [tree df0f22fcdd83] (2026-12-02T00:37:13Z)
- (audit operator) `fm-reviewer operator lens: hooks.log.dropped growth and pruning` → 1 LOW captured as T-9795 (dropped sidecar never pruned, ~180 KB/yr) [tree df0f22fcdd83] (2026-12-02T00:37:18Z)
- (audit maintainer) `fm-reviewer maintainer lens: root-independence of unreadable-log test, naming and docs` → clean: no findings [tree df0f22fcdd83] (2026-12-02T00:37:23Z)
- (step 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 10.2s (1 jobs, 14 at a time; slowest: UserOnlySkill 2s; cpu 2.0 s) / OK [ran] [tree df0f22fcdd83] [world c30dcdb9a4] [rewound] (2026-12-02T00:37:45Z)
- (step 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 9 tests in 19.3s (1 jobs, 14 at a time; slowest: HookLogWarn 1s; cpu 1.5 s; waited 15 s of 19 s wall for a slot (80%), 15 s summed over jobs) / OK [ran] [tree df0f22fcdd83] [world c30dcdb9a4] [rewound] (2026-12-02T00:38:08Z)
- (step 2) `python3 plugin/tests/run.py test_doctor test_doctor_hook_fallback test_which` → exit 0 · Ran 247 tests in 1750.2s (88 jobs, 14 at a time; slowest: ViewsRepair 40s, LockProbe 34s, HookFallback.test_sampo_doctor_reports_it 32s; cpu 176.1 s; waited 1701 s of 1750 s wall for a slot (97%), 14759 s summed over jobs; left free slots to others: a priority run 18 s of 1750 s wall) / OK [ran] [tree df0f22fcdd83] [world c30dcdb9a4] [rewound] (2026-12-02T01:18:52Z)
- (step 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 3.9s (1 jobs, 14 at a time; slowest: UserOnlySkill 1s; cpu 1.9 s) / OK [ran] [tree d4c4c8b806be] [world c30dcdb9a4] (2026-12-02T16:00:11Z)
- (step 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 9 tests in 2.7s (1 jobs, 14 at a time; slowest: HookLogWarn 0s; cpu 1.4 s) / OK [ran] [tree d4c4c8b806be] [world c30dcdb9a4] (2026-12-02T16:00:16Z)
- (audit intent) `merged foreman/build; test_which, test_doctor, test_doctor_hook_fallback green on the merged tree (247 tests)` → which names the file for user-only skills and doctor WARNs on unreadable/dropping hook log; both tests green [tree d4c4c8b806be] (2026-12-02T16:00:58Z)
- (audit edge) `merged foreman/build; test_which, test_doctor, test_doctor_hook_fallback green on the merged tree (247 tests)` → clock skew and _unreadable cost captured earlier as T-9794 [tree d4c4c8b806be] (2026-12-02T16:00:58Z)
- (audit operator) `merged foreman/build; test_which, test_doctor, test_doctor_hook_fallback green on the merged tree (247 tests)` → dropped sidecar pruning captured earlier as T-9795 [tree d4c4c8b806be] (2026-12-02T16:00:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d4c4c8b806be] (2026-12-02T16:12:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d4c4c8b806be] (2026-12-02T16:12:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d4c4c8b806be] (2026-12-02T16:12:36Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d4c4c8b806be] (2026-12-02T16:12:37Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d4c4c8b806be] (2026-12-02T16:12:39Z)
- (ac 1) `python3 plugin/tests/run.py test_which -k UserOnlySkill` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 14 at a time; slowest: UserOnlySkill 1s; cpu 1.9 s) / OK [ran] [tree d4c4c8b806be49451224a6fdefcf1ec2377d4ddc] [world c30dcdb9a4] (2026-12-02T16:16:22Z)
- (ac 2) `python3 plugin/tests/run.py test_doctor -k HookLogWarn` → exit 0 · Ran 9 tests in 2.9s (1 jobs, 14 at a time; slowest: HookLogWarn 0s; cpu 1.4 s) / OK [ran] [tree d4c4c8b806be49451224a6fdefcf1ec2377d4ddc] [world c30dcdb9a4] (2026-12-02T16:16:22Z)
## Log
- 2026-11-26T01:50:29Z created
- 2026-11-27T14:07:15Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:07:28Z planning pass: scope plugin/lib/sampo/which.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_doctor_hook_fallback.py
- 2026-11-30T17:40:47Z lane: ~/.claude/foreman.lanes/T-6693 on foreman/T-6693
- 2026-11-30T17:40:50Z focused
- 2026-11-30T17:40:50Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T17:41:05Z focused
- 2026-11-30T18:06:22Z scope: plugin/tests/test_which.py holds T-3876's UserOnlySkill tests (the which listing's own test file, beside test_which's existing user-only test that this change replaces)
- 2026-11-30T18:06:28Z scope: docs/map/ops-1.md states which's user-only load line, which T-3876 changes
- 2026-11-30T18:18:21Z follow-ups settled: f-1f363c29 captured T-8986
- 2026-11-30T18:19:09Z done
- 2026-11-30T18:19:20Z committed bfc899fa90 (7 files)
- 2026-11-30T18:38:31Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:39:50Z lane pilot: tip moved during review (lane was at 074c7c3f4268, now 236e7152969c); nothing accepted, rerun the pilot
- 2026-11-30T19:13:25Z land: parked: its change lands in CHANGELOG.md::* (task T-9010 (session bc38e64d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T00:36:43Z scope: CHANGELOG.md line added by bfc899fa90 removed (release notes are written at close: 631a758db6)
- 2026-12-02T01:19:28Z scope: CHANGELOG.md line restored; the close needs a changelog line and writes the release note (631a758db6 convention)
- 2026-12-02T01:20:43Z done
- 2026-12-02T15:55:59Z rewind: the working files (tree 79af10443722) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-12-02T16:01:40Z done
- 2026-12-02T16:16:11Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T19:25:36Z merged foreman/T-6693 in merge train
- 2026-12-02T19:25:46Z lane removed: ~/.claude/foreman.lanes/T-6693
## Follow-ups captured
- [captured T-8986] CLEAN: test_doctor.py ends its classes after the if __name__ == '__main__' block (line ~983): running the file directly skips about 20 classes; move the block to the end once their direct run is green (f-1f363c29 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_doctor.py, plugin/tests/test_hooks.py, plugin/tests/test_scratch_root.py, plugin/tests/test_which.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_doctor_hook_fallback.py; re-ground the plan against them before editing
## Measurements
none: hooks.py log_error stat+append runs only on rotation (once per 1 MB of errors), no timing taken
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_doctor HookLogWarn covers the chmod 000 unreadable log and the two-rotation drop, which was the original gap
## Lessons
- A check that skips when the platform lets it off (chmod 000 under root) passes without running; simulate the failure at the reader instead
- A changelog line added by hand in a builder commit goes out of convention; the close writes it, so one line per task
## Files touched
- CHANGELOG.md
- docs/map/ops-1.md
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/which.py
- plugin/tests/test_doctor.py
- plugin/tests/test_which.py
