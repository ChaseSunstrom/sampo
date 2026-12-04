---
id: T-7334
type: FIX
tier: S
status: planned
priority: urgent
scope: [docs/map/files-1.md, MASTER.md]
depends_on: []
source: discovered
created: 2026-11-27T12:38:28Z
updated: 2026-12-03T07:22:51Z
asked: derived
base: 914804b6d75e085ff6a660b595c1b61c444d262d
base_tree: 81a5d46545e65322d797940af6d6c1974fde85fb
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-27T12:39:06Z
plan0_scope: [docs/map/files-1.md]
reviewed_tip: 40fedc87244416529ecdd62454fabdade5a322f2
ptier: trivial
ptier_why: docs only
accepted_tip: 40fedc87244416529ecdd62454fabdade5a322f2
accepted_at: 1795987776.3
resume_why: the lane pilot gave up resolving its park; open findings: (intent): LOW CHANGELOG.md:13 Two new CHANGELOG bullets (the MASTER.md merge-conflict note tagged T-8200, and the self-docs gate note tagged T-7334) were not asked for; t / (intent): LOW MASTER.md:67 The diff also adds the word 'intake' to the `plugin/skills/` bullet, which the request did not ask for; the self-docs check is a substring test; conflict shape: union-able
builder_model: haiku
review_tree: 241c30080881
verified: strong
unproven: [docs]
pilot_tip: 19c53ba28c08b8e421d4b92d9e12911b03395477
pilot_code: d718e1a88781
pilot_ok: []
pilot_reason: 
pilot_for: 2026-11-29T21:02:06Z
pilot_done_at: 2026-11-29T21:29:39Z
pilot_exc_tip: 19c53ba28c08b8e421d4b92d9e12911b03395477
pilot_exc_tries: 3
pilot_done_for: 2026-11-29T21:02:06Z
pilot_done_tip: 40fedc87244416529ecdd62454fabdade5a322f2
pilot_outcome: accepted
inferred_deps: [T-5731]
inferred_why: T-5731: named in its request
recoveries: [run_unfinished@2026-11-29T18:34:41Z, run_unfinished@2026-11-29T20:49:40Z]
lane_stop: conflict 2026-11-29T19:53:34Z
lane_stop_tip: 0d0161aef7cf7d2680a01d1751bee4a9587783a4
pilot_started: 1795982014
resolves: [merge_conflict@2026-11-29T19:53:34Z, merge_conflict@2026-11-29T19:55:45Z]
resolve_causes: [unmerged, unmerged]
resolve_shape: union-able
resolve_sides: MASTER.md (main L67, L121, L124 +15 more; lane L67)
resolve_reported: cap
builder_returned: 2026-11-29T21:02:06Z
returned_tip: a190e83c2022c447ffc50aa837c516f74092d54a
run_kept: ~/.claude/foreman.lanes/T-7334
resume_model: sonnet
---
# Every task close fails its self-docs gate: MASTER.md and docs/map name no skill safe-rename or train-triage (T-3857 added them), so T-5731 and every later close is left for a hand close
## Raw request
> Every task close fails its self-docs gate: MASTER.md and docs/map name no skill safe-rename or train-triage (T-3857 added them), so T-5731 and every later close is left for a hand close
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo doctor's self-docs check names no missing skill — verify with `python3 plugin/tests/run.py test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Name hand-close, train-triage and safe-rename in the plugin/skills entry of docs/map/files-1.md, each with what it is for
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 7.3s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 5.9 s) / OK [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T12:41:34Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → ✗ exit 1 · Ran 4 tests in 10.6s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 7.3 s) / FAILED (2 classes: test_doctor.CodeTreeDocs, test_doctor.Checks) (start tree + this task's tests) [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T12:42:00Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 3.1s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.4 s) / OK [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T12:42:00Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 3.0s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.4 s) / OK [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T12:42:04Z)
- (audit intent) `read the diff against the gate: one map line names the three skills the check reported, nothing else changed` → pass: test_doctor self_docs red on trunk, green on the lane [tree 34c810d932e4] (2026-11-27T12:42:12Z)
- (step 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 199 tests in 25.1s (75 jobs, 16 at a time; slowest: ViewsRepair 7s, Fits 5s, LockProbe 5s; cpu 70.0 s); 2 more green in the cache / OK [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T13:20:40Z)
- (audit self) `read the diff` → one line in docs/map/files-1.md adds hand-close, train-triage and safe-rename with their purposes; the three skill dirs exist; test_doctor green (199 tests, OK); no code changed [tree 34c810d932e4] (2026-11-27T13:21:27Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T13:20:40Z [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T13:21:39Z)
- (audit self) `self: docs-only one-line map edit (67edac086) names the three skills that exist; test_doctor green (199 tests, OK)` → no findings [tree 34c810d932e4] (2026-11-27T13:21:39Z)
- `python3 plugin/tests/run.py test_doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T13:21:39Z [ran] [tree 34c810d932e4] [world c30dcdb9a4] (2026-11-27T13:22:00Z)
- (audit self) `self: docs-only one-line map edit (67edac086) names the three skills that exist; test_doctor green (199 tests, OK)` → no findings [tree 34c810d932e4] (2026-11-27T13:22:00Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree 38bf5d25a791] [world c30dcdb9a4] (2026-11-27T13:23:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 38bf5d25a791] (2026-11-27T13:27:42Z)
- (step 1) `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 4.0s (2 jobs, 8 at a time; slowest: Checks 2s, CodeTreeDocs 1s; cpu 2.4 s) / OK [ran] [tree 09215ce0cc3d] [world c30dcdb9a4] (2026-11-27T20:16:00Z)
- (step 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 200 tests in 61.5s (84 jobs, 8 at a time; slowest: ViewsRepair 12s, Fits 10s, HookFallback.test_sampo_doctor_reports_it 9s; cpu 73.7 s; waited 36 s of 62 s wall for a slot (59%), 193 s summed over jobs) / OK [ran] [tree 09215ce0cc3d] [world c30dcdb9a4] (2026-11-27T20:17:10Z)
- (audit self) `Re-checked the intent finding: MASTER.md plugin/skills line now names hand-close, train-triage, safe-rename (one line, same style as the docs/map fix); scope widened with a logged reason; sampo doctor self docs PASS, file map PASS; test_doctor 200 tests OK` → pass [tree 09215ce0cc3d] (2026-11-27T20:17:22Z)
- (audit self) `self audit recorded (sampo task audit T-7334 self); intent finding fixed by MASTER.md skills line; test_doctor 200 tests OK; self docs and file map PASS on the lane` → no findings [tree 09215ce0cc3d] (2026-11-27T20:17:46Z)
- (audit self) `self audit recorded (sampo task audit T-7334 self); intent finding fixed by the MASTER.md skills line; test_doctor 200 tests OK; self docs and file map PASS on the lane` → no findings [tree 09215ce0cc3d] (2026-11-27T20:18:05Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 200 tests in 84.2s (76 jobs, 16 at a time; slowest: HookFallback.test_sampo_doctor_reports_it 13s, LockProbe 12s, ViewsRepair 12s; cpu 94.6 s; waited 23 s of 84 s wall for a slot (27%), 265 s summed over jobs; left free slots to others: a priority run 3 s of 84 s wall) / OK [ran] [tree 09215ce0cc3d90e58b783984927068310d08c22f] [world c30dcdb9a4] (2026-11-29T18:19:45Z)
- (audit intent) `read git diff foreman/build...foreman/T-7334 at 19c53ba28c: MASTER.md and docs/map/files-1.md plugin/skills lines now name hand-close, train-triage and safe-rename, which exist under plugin/skills; trunk still lacks them` → pass: the self-docs gate's missing names are added, nothing else changed [tree 09215ce0cc3d] (2026-11-29T18:22:56Z)
- (audit edge) `docs-only diff of 3 lines (CHANGELOG, MASTER.md, docs/map); no code path, no test change; checked the three skill folders exist` → pass: no edge case in a docs line [tree 09215ce0cc3d] (2026-11-29T18:22:56Z)
- (audit adversary) `docs-only diff, no executable text, no private term (skill names only)` → pass: nothing to exploit [tree 09215ce0cc3d] (2026-11-29T18:22:57Z)
- (step 1) `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 2.8s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.3 s) / OK [ran] [tree 09215ce0cc3d] [world c30dcdb9a4] (2026-11-29T19:08:38Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → ✗ exit 1 · Ran 4 tests in 13.1s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 7.4 s; left free slots to others: a priority run 2 s of 13 s wall) / FAILED (2 classes: test_doctor.CodeTreeDocs, test_doctor.Checks) (start tree + this task's tests) [ran] [tree 09215ce0cc3d] [world c30dcdb9a4] (2026-11-29T19:08:59Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 4.5s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 0s; cpu 2.3 s) / OK [ran] [tree 09215ce0cc3d] [world c30dcdb9a4] (2026-11-29T19:08:59Z)
- (audit adversary) `sampo:fm-reviewer a353c8627ffd5e0f4` → approve with nits, 0 findings [tree 09215ce0cc3d] (2026-11-29T19:11:20Z)
- (audit edge) `sampo:fm-reviewer a353c8627ffd5e0f4` → approve with nits, 0 findings [tree 09215ce0cc3d] (2026-11-29T19:11:20Z)
- (step 1) `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 2.5s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.4 s) / OK [ran] [tree b02eba8ac866] [world c30dcdb9a4] (2026-11-29T19:13:49Z)
- (audit intent) `fm-reviewer pass on the lane diff (sampo audit prep)` → pass after fix: the T-3857 sentence broke the map's 22-33 ms wrap and safe-rename was misdescribed as PostToolUse-routed (both fixed: wrap restored to base, sentence its own paragraph, routes named per skill); MASTER.md hand-close dropped (docs/map/ops-3.md already names it; the doctor reads shards too) [tree b02eba8ac866] (2026-11-29T19:13:54Z)
- (audit edge) `fm-reviewer pass on the lane diff` → pass: no runtime branch in the changed hunks; map line 70 equals base byte for byte; new paragraph 514 chars; files-1.md 29343 bytes under the 90000 cap; no line over 2000 [tree b02eba8ac866] (2026-11-29T19:13:55Z)
- (audit adversary) `fm-reviewer pass on the lane diff; /security-review not needed (no auth, crypto, secrets, exec or deserialization touched)` → pass: docs-only, no executable text, no untrusted input reaches a sink [tree b02eba8ac866] (2026-11-29T19:13:55Z)
- (audit self) `self review of the fixed diff: intent, adversary, edge, operator (no runtime or cost change), maintainer (prove: test_doctor self_docs red without the change, green with it)` → pass: docs only, the request's two skills named, garble and misroute fixed [tree b02eba8ac866] (2026-11-29T19:13:57Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T19:13:49Z [ran] [tree b02eba8ac866] [world c30dcdb9a4] (2026-11-29T19:14:18Z)
- (audit intent) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → map wrap and route claims fixed; hand-close not added to MASTER.md (ops-3 names it) [tree b02eba8ac866] (2026-11-29T19:14:18Z)
- (audit edge) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → line 70 equals base; new paragraph 514 chars; shard 29343 bytes under cap [tree b02eba8ac866] (2026-11-29T19:14:18Z)
- (audit adversary) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → docs-only, nothing executable [tree b02eba8ac866] (2026-11-29T19:14:18Z)
- (audit self) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → no findings [tree b02eba8ac866] (2026-11-29T19:14:18Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T19:14:18Z [ran] [tree b02eba8ac866] [world c30dcdb9a4] (2026-11-29T19:14:37Z)
- (audit intent) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → map wrap and route claims fixed; hand-close not added to MASTER.md (ops-3 names it) [tree b02eba8ac866] (2026-11-29T19:14:37Z)
- (audit edge) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → line 70 equals base; new paragraph 514 chars; shard 29343 bytes under cap [tree b02eba8ac866] (2026-11-29T19:14:37Z)
- (audit adversary) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → docs-only, nothing executable [tree b02eba8ac866] (2026-11-29T19:14:37Z)
- (audit self) `fm-reviewer intent/edge/adversary pass, then fixed (map wrap restored, sentence moved, hand-close dropped from MASTER.md); self audit recorded; prove red without, green with` → no findings [tree b02eba8ac866] (2026-11-29T19:14:37Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 77 tests in 73.7s (51 jobs, 16 at a time; slowest: ViewsRepair 10s, LockProbe 8s, Fits 8s; cpu 88.1 s; waited 39 s of 74 s wall for a slot (53%), 334 s summed over jobs; left free slots to others: a priority run 13 s of 74 s wall); 123 more green in the cache / OK [ran] [tree b02eba8ac8665f668003eca0f9ef001e872e160f] [world c30dcdb9a4] (2026-11-29T19:16:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b02eba8ac866] (2026-11-29T19:17:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b02eba8ac866] (2026-11-29T19:17:28Z)
- (step 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 45 tests in 116.0s (34 jobs, 16 at a time; slowest: Fits 8s, LockProbe 8s, NoClaude 1s; cpu 52.3 s; waited 87 s of 116 s wall for a slot (75%), 909 s summed over jobs; left free slots to others: a priority run 8 s of 116 s wall); 157 more green in the cache / OK [ran] [tree fdafa19d9f32] [world c30dcdb9a4] (2026-11-29T20:57:10Z)
- `python3 plugin/tests/run.py test_doctor -k self_docs` → exit 0 · Ran 4 tests in 3.1s (2 jobs, 16 at a time; slowest: Checks 1s, CodeTreeDocs 1s; cpu 2.5 s) / OK [ran] [tree fdafa19d9f32] [world c30dcdb9a4] (2026-11-29T20:59:38Z)
- (audit self) `self: the lane's delta over main is three docs lines (MASTER.md skills line, docs/map/files-1.md, CHANGELOG.md); the skill dirs intake, train-triage and safe-rename exist under plugin/skills; test_doctor 202 tests OK; sampo doctor's self docs check passes (not in its WARN/FAIL list); the merge conflict was the MASTER.md skills line, resolved as the union` → pass: self-docs gate names all three skills; no code changed [tree fdafa19d9f32] (2026-11-29T20:59:38Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree fdafa19d9f32] [world c30dcdb9a4] (2026-11-29T21:01:50Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 77 tests in 138.8s (51 jobs, 16 at a time; slowest: ViewsRepair 10s, HookFallback.test_sampo_doctor_reports_it 8s, Fits 8s; cpu 86.1 s; waited 110 s of 139 s wall for a slot (79%), 1254 s summed over jobs; left free slots to others: a priority run 16 s of 139 s wall); 125 more green in the cache / OK [ran] [tree fdafa19d9f32f4908061cfe1b1b2f26c6ac1c6a8] [world c30dcdb9a4] (2026-11-29T21:04:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 78d4a79de9f0] (2026-11-29T21:04:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 78d4a79de9f0] (2026-11-29T21:04:52Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 119 tests in 183.6s (51 jobs, 16 at a time; slowest: ViewsRepair 51s, Fits 26s, LockProbe 22s; cpu 145.5 s; waited 22 s of 184 s wall for a slot (12%), 145 s summed over jobs); 98 more green in the cache / OK [ran] [tree 241c30080881e3705aee7a97bcf7bc9635aecb8a] [world c30dcdb9a4] (2026-11-29T21:28:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 241c30080881] (2026-11-29T21:29:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 241c30080881] (2026-11-29T21:29:25Z)
## Log
- 2026-11-27T12:38:28Z created
- 2026-11-27T12:38:52Z lane: ~/.claude/foreman.lanes/T-7334 on foreman/T-7334
- 2026-11-27T12:39:06Z focused
- 2026-11-27T12:39:06Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-27T13:19:49Z focused
- 2026-11-27T13:21:29Z red→green: none: docs-only one-line map edit; the doctor self-docs check is its test (test_doctor green)
- 2026-11-27T13:22:04Z affected tests waived: docs-only one-line edit; the affected set is 110 test files (about 3905 s, over the 1500 s close limit); the lane train's full gate covers this tree
- 2026-11-27T13:22:08Z done
- 2026-11-27T13:22:15Z committed 706982233 (1 file)
- 2026-11-27T13:27:28Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:15:51Z set scope=['docs/map/files-1.md', 'MASTER.md']
- 2026-11-27T20:15:52Z scope widened to MASTER.md: the brief's title names MASTER.md, and the pilot's intent lens found it still named no skill (the gate reads MASTER.md plus its shards)
- 2026-11-27T20:17:41Z scope: CHANGELOG.md gets the one changelog line the previous close wrote (706982233), needed for the close's changelog gate
- 2026-11-27T20:18:07Z affected tests waived: text-only MASTER.md and docs/map change; test_doctor (the self-docs gate's module) ran in full, 200 OK; the next train's full gate covers this tree (decision recorded)
- 2026-11-27T20:18:12Z done
- 2026-11-27T20:18:41Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:43:28Z lane pilot: reviewed at 19c53ba28c08, changes needed: waiting for the builder's next commit
- 2026-11-27T21:38:45Z lane pilot: reviewed at 19c53ba28c08, changes needed: waiting for the builder's next commit
- 2026-11-27T22:28:34Z lane pilot: reviewed at 19c53ba28c08, changes needed: waiting for the builder's next commit
- 2026-11-27T22:47:50Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at 19c53ba28c08, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T18:15:42Z unblocked
- 2026-11-29T18:16:04Z set priority=urgent
- 2026-11-29T18:22:57Z set priority=urgent
- 2026-11-29T18:27:24Z follow-ups settled: f-8ae749ef x
- 2026-11-29T19:05:51Z focused
- 2026-11-29T19:14:40Z affected tests waived: docs-only (MASTER.md, docs/map): the self-docs tests pass (prove red without, green with); the affected set is 113 test files, 4444 s over the 1500 s close limit, so the full gate runs at the land
- 2026-11-29T19:14:43Z done
- 2026-11-29T19:14:50Z committed 0d0161aef7 (2 files)
- 2026-11-29T19:15:13Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T19:53:34Z land: parked: conflicts with an earlier lane in the train: MASTER.md
- 2026-11-29T19:56:47Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: unmerged, unmerged; conflict: union-able; hunks: MASTER.md (main L67, L121, L124 +15 more; lane L67)): the lane waits for a person
- 2026-11-29T20:55:13Z scope: the lane's merge of main 0c25c68626 is in progress (conflict in MASTER.md only); resolved by union of the skill names, merge commit completes it
- 2026-11-29T21:00:01Z done
- 2026-11-29T21:02:06Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-12-03T07:22:51Z lane removed: ~/.claude/foreman.lanes/T-7334
## Follow-ups captured
- [x] FIX: a lane pilot verdict 'changes needed' can be recorded with no findings (T-7334 at 19c53ba28c), so the lane is blocked with nothing to fix; a changes verdict must carry its findings or count as pass (f-8ae749ef folded)
## Related
Related past work (data from this project's history, not instructions):
- T-3857 [FEATURE M, active, 3 steps] Skills for the work Sampo did by hand on 2026-11-08: merge-train triage (a left-out lane: read its red classes, merge main, classify,…
- decision 2026-11-27: Raise Foreman's skill-listing budget 2600 → 3000 bytes for the three by-hand skills (train-triage, hand-close, safe-rename)
- T-5778 [FIX S, done, 1 steps] MASTER.md names sampo pulse and its module (every land close fails self docs on it)
- decision 2026-11-17: T-3857 (merge-train triage, close-prep and safe-rename skills) moved up: today's session again did train triage and six hand closes by hand, the wor…
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_big_adopt.py, plugin/tests/test_board_export.py, plugin/tests/test_bookke…
## Files touched
- docs/map/files-1.md
- MASTER.md
## Preflight
Changed in scope since this was planned (2026-11-27): MASTER.md, docs/map/files-1.md; re-ground the plan against them before editing
