---
id: T-6725
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_batch.py, plugin/tests/test_finished_lanes_batch.py, plugin/lib/sampo/bus.py, plugin/tests/test_claims.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:45Z
updated: 2026-11-30T19:23:29Z
asked: derived
batch: [T-4208, T-4244, T-4475]
planned_by: run-plan
rival_at: 2026-11-29T14:32:01Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_batch, python3 plugin/tests/run.py test_finished_lanes_batch]
base: be110f7518fcb2c35794613640d387305dd44732
base_tree: c2b75ba270a65cad8143aadc091bee53b0d70e23
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-30T09:20:19Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_batch.py, plugin/tests/test_finished_lanes_batch.py]
builder_model: haiku
review_tree: 2122b80dbdca
changes_asked: af9149e8003dc0999
changes_asked_at: 2026-11-30T11:42:37Z
changes_asked_tree: 2122b80dbdca
ptier: normal
ptier_why: claimed M; 116 changed lines; no linked test for plugin/lib/sampo/bus.py
verified: strong
reviewed_tip: a63fe0752425055b8eca368ee046b8bef7b0f33d
accepted_tip: a63fe0752425055b8eca368ee046b8bef7b0f33d
accepted_at: 1796039189.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T12:01:35Z
lane_stop_tip: a1c181415b9f9aa61504c0b2ed93db8eb7ea2862
recoveries: [run_unfinished@2026-11-30T11:31:56Z]
builder_returned: 2026-11-30T11:44:27Z
returned_tip: a63fe0752425055b8eca368ee046b8bef7b0f33d
---
# Batch: FIX: sampo lease drop with no arguments…; Sampo lease drop with no arguments drop…; Sampo lease drop <paths> pri…
## Raw request
> T-4208: FIX: sampo lease drop with no arguments released leases other tasks held (guided_profile, phase, loop_break) from a builder that claimed three: it should drop only the caller's own
> T-4244: sampo lease drop with no arguments drops only the lease of the last take: say so in its output or drop all of the session's (T-4221 builder)
> T-4475: sampo lease drop <paths> printed 'Dropped 0 lease(s)' after a builder's leases had already cleared: say they were already gone, or check whether drop misses explicit paths
## Interpretation
Reading 1: do T-4208, T-4244, T-4475 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6725. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4208: FIX: sampo lease drop with no arguments released leases other tasks held… works — verify with `python3 -I plugin/tests/run.py -k t4208`
- [x] T-4244: Sampo lease drop with no arguments drops only the lease of the last take: say so in its… works — verify with `python3 -I plugin/tests/run.py -k t4244`
- [x] T-4475: Sampo lease drop <paths> printed 'Dropped 0 lease(s)' after a builder's leases had… works — verify with `python3 -I plugin/tests/run.py -k t4475`
## Non-goals
## Approach (options → choice → why)
1. use what exists: scope the existing no-argument drop to the caller's own lease rows and print the count it released, using the owner field the lease already stores; fails if: older lease rows lack an owner, so the scope cannot be applied to them. 2. do less: change only the output text for T-4244 and T-4475 and leave the drop scope as it is; likely outcome: T-4208's harm, releasing other tasks' leases, still happens. 3. add a drop-by-task verb and keep the no-argument form unchanged; fails if: callers keep using the no-argument form, so the bug stays. Choice 1 (72%): scoping the existing verb fixes the cause, while option 2 leaves the harm in place.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_audit.py, plugin/tests/test_evidence_quality.py; past FIXes T-5906, T-5907, T-6188, T-6332, T-6548.
## Execution prompt
## Steps
1. [x] T-4208: FIX: sampo lease drop with no arguments released leases other tasks held…
2. [x] T-4244: Sampo lease drop with no arguments drops only the lease of the last take: say so in its…
3. [x] T-4475: Sampo lease drop <paths> printed 'Dropped 0 lease(s)' after a builder's leases had…
## Resume here
<!-- auto -->
- 2026-11-30T09:27:46Z steps 3/3 done
- git: foreman/T-6725; 2 uncommitted: plugin/lib/sampo/bus.py, plugin/tests/test_claims.py
- touched since last checkpoint: plugin/tests/test_zz_probe_t6725.py, plugin/lib/sampo/bus.py, plugin/tests/test_claims.py
- failures met: cat: out.txt: no such file or directory
## Docs impact
none: no user-facing doc describes lease drop output beyond the CLI help
## Verification evidence
- (step 1) `python3 -I plugin/tests/run.py -k t4208 test_claims` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: LeaseDropScope 2s; cpu 2.3 s) / OK [ran] [tree 52a64cd7e0c2] [world c30dcdb9a4] (2026-11-30T09:27:38Z)
- (step 2) `python3 -I plugin/tests/run.py -k t4244 test_claims` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.9 s) / OK [ran] [tree 52a64cd7e0c2] [world c30dcdb9a4] (2026-11-30T09:27:42Z)
- (step 3) `python3 -I plugin/tests/run.py -k t4475 test_claims` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.8 s) / OK [ran] [tree 52a64cd7e0c2] [world c30dcdb9a4] (2026-11-30T09:27:45Z)
- `python3 -I plugin/tests/run.py -k t4208 -k t4244 -k t4475 test_claims` → ✗ exit 1 · Ran 5 tests in 13.9s (1 jobs, 16 at a time; slowest: LeaseDropScope 3s; cpu 9.3 s) / FAILED (1 classes: test_claims.LeaseDropScope) (start tree + this task's tests) [ran] [tree 52a64cd7e0c2] [world c30dcdb9a4] (2026-11-30T09:31:06Z)
- `python3 -I plugin/tests/run.py -k t4208 -k t4244 -k t4475 test_claims` → exit 0 · Ran 5 tests in 4.8s (1 jobs, 16 at a time; slowest: LeaseDropScope 3s; cpu 3.7 s) / OK [ran] [tree 52a64cd7e0c2] [world c30dcdb9a4] (2026-11-30T09:31:06Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4208 test_claims` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.3 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:01Z)
- (step 2) `python3 -I plugin/tests/run.py -k t4244 test_claims` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.6 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:03Z)
- (step 3) `python3 -I plugin/tests/run.py -k t4475 test_claims` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.2 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:07Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4208` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: LeaseDropScope 2s; cpu 2.3 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:22Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t4244` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.9 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:22Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t4475` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.7 s) / OK [ran] [tree 610f1da214a2] [world c30dcdb9a4] (2026-11-30T09:36:22Z)
- (audit intent) `criteria -k t4208/t4244/t4475 test_claims OK; test_claims+test_bus OK (134 run + cached); test_batch OK; test_finished_lanes_batch 12 OK; red->green proof for the lease tests; review pass (fm-reviewer) fixed: other holder's whole-file lease under --force, lane with closed task` → all three asks met in code and by tests [tree 610f1da214a2] (2026-11-30T09:36:22Z)
- (audit adversary) `criteria -k t4208/t4244/t4475 test_claims OK; test_claims+test_bus OK (134 run + cached); test_batch OK; test_finished_lanes_batch 12 OK; red->green proof for the lease tests; review pass (fm-reviewer) fixed: other holder's whole-file lease under --force, lane with closed task` → a symbol drop with --force took another holder's whole-file lease; fixed to exact-symbol match and a regression test [tree 610f1da214a2] (2026-11-30T09:36:22Z)
- (audit edge) `criteria -k t4208/t4244/t4475 test_claims OK; test_claims+test_bus OK (134 run + cached); test_batch OK; test_finished_lanes_batch 12 OK; red->green proof for the lease tests; review pass (fm-reviewer) fixed: other holder's whole-file lease under --force, lane with closed task` → a lane's closed own task's leases freed again (regression test); kept wording says 'or none' [tree 610f1da214a2] (2026-11-30T09:36:22Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4208` → exit 0 · Ran 3 tests in 3.3s (1 jobs, 16 at a time; slowest: LeaseDropScope 2s; cpu 2.9 s) / OK [ran] [tree 6726d29be60f7b2029cc1ca80f0932dd0814a84a] [world c30dcdb9a4] (2026-11-30T09:45:07Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t4244` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.0 s) / OK [ran] [tree 6726d29be60f7b2029cc1ca80f0932dd0814a84a] [world c30dcdb9a4] (2026-11-30T09:45:07Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t4475` → exit 0 · Ran 3 tests in 2.8s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.3 s) / OK [ran] [tree 6726d29be60f7b2029cc1ca80f0932dd0814a84a] [world c30dcdb9a4] (2026-11-30T09:45:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6726d29be60f] (2026-11-30T09:46:49Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6726d29be60f] (2026-11-30T09:46:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6726d29be60f] (2026-11-30T09:46:49Z)
- (step 1) `python3 -I plugin/tests/run.py -k t4208` → exit 0 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: LeaseDropScope 2s; cpu 2.9 s) / OK [ran] [tree 2122b80dbdca] [world c30dcdb9a4] (2026-11-30T11:39:15Z)
- (step 2) `python3 -I plugin/tests/run.py -k t4244` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 1.9 s) / OK [ran] [tree 2122b80dbdca] [world c30dcdb9a4] (2026-11-30T11:39:21Z)
- (step 3) `python3 -I plugin/tests/run.py -k t4475` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.4 s) / OK [ran] [tree 2122b80dbdca] [world c30dcdb9a4] (2026-11-30T11:39:25Z)
- (audit intent) `sampo:fm-reviewer pass on audit brief` → changes needed: test_watchdog hunks out of scope (logged, needed for the parked land); bus.py symbol-drop release kept by decision; test_claims nit skipped [tree 2122b80dbdca] (2026-11-30T11:43:12Z)
- (audit edge) `sampo:fm-reviewer pass on audit brief` → ok: no verified edge findings (no-active-task, closed own task, expired leases each handled at bus.py:1041-1044, 1102) [tree 2122b80dbdca] (2026-11-30T11:43:13Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t4208` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 16 at a time; slowest: LeaseDropScope 3s; cpu 2.9 s) / OK [ran] [tree 2122b80dbdca69b03c960cb2dd34b89345a1e138] [world c30dcdb9a4] (2026-11-30T11:44:42Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t4244` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: LeaseDropScope 1s; cpu 2.0 s) / OK [ran] [tree 2122b80dbdca69b03c960cb2dd34b89345a1e138] [world c30dcdb9a4] (2026-11-30T11:44:42Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t4475` → exit 0 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: LeaseDropScope 2s; cpu 2.3 s) / OK [ran] [tree 2122b80dbdca69b03c960cb2dd34b89345a1e138] [world c30dcdb9a4] (2026-11-30T11:44:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2122b80dbdca] (2026-11-30T11:46:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2122b80dbdca] (2026-11-30T11:46:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2122b80dbdca] (2026-11-30T11:46:26Z)
## Log
- 2026-11-26T01:50:45Z created
- 2026-11-29T14:30:33Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:02:13Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:32:42Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:05:34Z planning pass: wrote dissent from one model call
- 2026-11-29T17:05:41Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_batch.py, plugin/tests/test_finished_lanes_batch.py
- 2026-11-30T09:20:15Z lane: ~/.claude/foreman.lanes/T-6725 on foreman/T-6725
- 2026-11-30T09:20:19Z focused
- 2026-11-30T09:20:19Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-30T09:25:20Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_batch.py', 'plugin/tests/test_finished_lanes_batch.py', 'plugin/lib/sampo/bus.py', 'plugin/tests/test_claims.py']
- 2026-11-30T09:25:22Z scope widened to plugin/lib/sampo/bus.py (cmd_lease holds the lease drop: fm lease) and plugin/tests/test_claims.py (lease drop tests); the planned scope names cli/lanes/core, which do not hold it
- 2026-11-30T09:30:45Z scope: test_zz_probe_t6725.py was a temporary probe, created and deleted during this task; not in the diff (git status clean of it)
- 2026-11-30T09:33:57Z hypothesis: (1) a symbol drop's hit matches another holder's whole-file lease, so --force drops it; fix: match other holders on exact symbol only, keep the broad match for the already-gone check. (2) a lane whose own task is closed loses its closed-task leases (old code freed task in closed_ids); fix: a lane frees its own closed tasks' leases too, not the parent's taskless ones. Red tests first.
- 2026-11-30T09:36:38Z done
- 2026-11-30T09:36:47Z committed f420b5a229 (3 files)
- 2026-11-30T09:44:51Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:43:43Z left out of a merge train: its merge turns the repo-shape classes red (test_watchdog.Ticks)
- 2026-11-30T10:43:45Z land: parked: its merge turns the repo-shape classes red (test_watchdog.Ticks)
- 2026-11-30T11:39:00Z scope: widened to plugin/tests/test_watchdog.py: trunk red in Ticks since 68e9b25b53 removed idle from crossings; three tests rewritten onto a pilot crossing and planned() stubs (hoist reads status)
- 2026-11-30T11:43:53Z done
- 2026-11-30T11:44:03Z committed a63fe07524 (1 file)
- 2026-11-30T11:44:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:01:35Z merged foreman/T-6725 in merge train
- 2026-11-30T19:23:29Z lane removed: ~/.claude/foreman.lanes/T-6725
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- `sampo lease drop` is the CLI command in `plugin/lib/sampo/cli.py`, backed by lease state in `plugin/lib/sampo/lanes.py`/`plugin/lib/sampo/core.py`; `guided_profile`, `phase`, and `loop_break` are lease keys, not separate drop targets.
- “caller’s own” most likely means leases owned by the current builder/session, e.g. the T-4221 builder process, not all rows matching those keys; a builder may hold three such leases.
- T-4244 allows two fixes: make no-arg drop clearly mean “only the last take,” or change no-arg drop to release all leases owned by the current session; the safer reading is the latter because T-4208 expects the caller’s own leases to be dropped.
- T-4475 is both a messaging and lookup issue: `drop <paths>` must distinguish “already gone” from “drop missed the paths,” so the return value, not just the printed count, changes.
Approaches:
- Make `plugin/lib/sampo/lanes.py` lease rows owner/session-scoped and change `drop(owner, paths=None)` so no `paths` deletes all rows for that `owner`; no owner should mean no-op/error, not global delete.
- Update the `sampo lease drop` handler in `plugin/lib/sampo/cli.py` to resolve the active T-4221 builder/session id and call the owner-scoped drop, printing `Dropped N lease(s) for <session>` or `No leases held by <session>`.
- For explicit paths, make `drop(paths=...)` return `released` and `already_gone` path sets; the CLI prints `Dropped 0 lease(s); already gone: <paths>` when the builder’s leases were already cleared.
- Add a behavior check in `plugin/tests/e2e/roundtrip.py` where one builder claims `guided_profile`, `phase`, and `loop_break` while another task holds the same keys, then no-arg drop from the builder removes only its rows and later explicit drop reports `already_gone`.
Failure modes:
- If `plugin/lib/sampo/lanes.py` stores leases by path only, or `drop` ignores `owner`, the CLI fix will still release other tasks’ `guided_profile`, `phase`, and `loop_break` leases.
- If `plugin/lib/sampo/cli.py` derives the owner from the wrong cwd, task file, or stale `task.json` instead of the process/session env, the T-4221 builder can drop another session’s leases or drop nothing.
- If `take` and `drop <paths>` normalize paths differently, e.g. relative vs absolute or different `.sampo/tasks/T-4221/...` key forms, explicit drop can report `already_gone` for a live lease or miss a path.
- If the command still returns only `Dropped 0 lease(s)` without an `already_gone` status, `plugin/lib/sampo/hooks.py` and e2e checks cannot tell cleared leases from never-taken leases.
## Dissent
- [x] rival reading: `sampo lease drop` is the CLI command in `plugin/lib/sampo/cli.py`, backed by lease state in `plugin/lib/sampo/lanes.py`/`plugin/lib/sampo/core.py`; `guided_profile`, `phase`, and `loop_break` are lease keys, not separate drop targets. — answered: adopted: the CLI in plugin/lib/sampo/cli.py is the entry point, and lease state in plugin/lib/sampo/lanes.py and core.py holds the rows. guided_profile, phase and loop_break are lease keys, not drop …
- [x] rival reading: “caller’s own” most likely means leases owned by the current builder/session, e.g. the T-4221 builder process, not all rows matching those keys; a builder may hold three such leases. — answered: adopted: 'the caller's own' means leases whose stored owner is the current builder or session. A builder that claimed three leases drops those three, and no others.
- [x] rival reading: T-4244 allows two fixes: make no-arg drop clearly mean “only the last take,” or change no-arg drop to release all leases owned by the current session; the safer reading is the latter because T-4208 expects the caller’s own leases to be dropped. — answered: adopted: no-argument drop releases all leases owned by the current session, because T-4208 expects the caller's own leases to go. The alternative of only documenting 'last take' is rejected: it keeps…
- [x] rival reading: T-4475 is both a messaging and lookup issue: `drop <paths>` must distinguish “already gone” from “drop missed the paths,” so the return value, not just the printed count, changes. — answered: adopted: drop(paths) must tell 'already gone' apart from 'missed the paths', so it returns released and already_gone sets. A printed count alone cannot separate those two cases, so the return value c…
- [x] rival approach: Make `plugin/lib/sampo/lanes.py` lease rows owner/session-scoped and change `drop(owner, paths=None)` so no `paths` deletes all rows for that `owner`; no owner should mean no-op/error, not global delete. — answered: adopted: drop(owner, paths=None) deletes only rows whose owner matches. A missing owner is a no-op or an error, never a global delete. Legacy rows without an owner are left alone, which narrows the f…
- [x] rival approach: Update the `sampo lease drop` handler in `plugin/lib/sampo/cli.py` to resolve the active T-4221 builder/session id and call the owner-scoped drop, printing `Dropped N lease(s) for <session>` or `No leases held by <session>`. — answered: adopted: the handler resolves the active session id, calls the owner-scoped drop, and prints the released count with the session name, or a 'no leases held' message when there are none. This is the o…
- [x] rival approach: For explicit paths, make `drop(paths=...)` return `released` and `already_gone` path sets; the CLI prints `Dropped 0 lease(s); already gone: <paths>` when the builder’s leases were already cleared. — answered: adopted: drop(paths=...) returns released and already_gone, and the CLI prints the already-gone paths so a builder can see why a drop reported zero. This covers T-4475 without a new verb.
- [x] rival approach: Add a behavior check in `plugin/tests/e2e/roundtrip.py` where one builder claims `guided_profile`, `phase`, and `loop_break` while another task holds the same keys, then no-arg drop from the builder removes only its rows and later explicit drop reports `already_gone`. — answered: adopted: a roundtrip check in plugin/tests/e2e/roundtrip.py reproduces the T-4208 harm: one builder claims guided_profile, phase and loop_break while another task holds the same keys, and no-argument…
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_batch.py, plugin/tests/test_finished_lanes_batch.py; re-ground the plan against them before editing
## Why not caught
a gate run on the trunk after 68e9b25b53 (test_watchdog.Ticks would have failed at the merge)
## Lessons
- A drop's match rule must be the take's rule: the file-wide match was broader than the claim check
- A review round that removes a measure must move its tests in the same commit; test_watchdog.Ticks sat red on trunk for weeks
## Files touched
- plugin/tests/test_zz_probe_t6725.py
- plugin/tests/test_claims.py
- plugin/lib/sampo/bus.py
- CHANGELOG.md
- plugin/tests/test_watchdog.py
