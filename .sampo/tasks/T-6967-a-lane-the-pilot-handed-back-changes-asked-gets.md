---
id: T-6967
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: discovered
created: 2026-11-26T22:37:13Z
updated: 2026-12-03T17:40:52Z
asked: derived
builder_model: haiku
base: e6b66b4e6f294b29f2618ac6da652e39ed5b01ed
base_tree: 58b6913cde6306fd74c47c4891d1493e39dda3d0
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T22:43:51Z
plan0_scope: [plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py]
pilot_for: 2026-11-26T22:47:36Z
review_tree: a19605167692
deferred_to: T-7873
deferred_tree: a19605167692
reviewed_tip: 62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9
ptier: normal
ptier_why: claimed M; 204 changed lines; no linked test for plugin/lib/sampo/pilotsig.py
accepted_tip: 62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9
accepted_at: 1795931625.6
pilot_outcome: accepted
pilot_done_for: 2026-11-26T22:47:36Z
pilot_done_tip: 1f8ff4e83f828b7920aeae3e3114143017437721
lane_stop: merged 2026-11-29T06:35:17Z
inferred_deps: [T-5378, T-5960, T-6149, T-6159, T-6161]
inferred_why: T-5378: named in its request; T-5960: named in its request; T-6149: named in its request; T-6159: named in its request; T-6161: named in its request
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T04:54:35Z
changes_asked_tree: a19605167692
verified: strong
unproven: [meaning]
builder_returned: 2026-11-29T04:54:10Z
returned_tip: 62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9
pilot_tip: 62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9
pilot_inputs: 022840b0208632b97abbfbc6b0415f03489c1cf9f731131cdc754dc0458a9a37
pilot_code: 6c6e5872a31c
pilot_ok: [intent:62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9, adversary:62ee37cbf75b5f8bf7a4a7f0c40cca6c295573b9]
pilot_reason: 
---
# A lane the pilot handed back changes_asked gets no fix round: the relay is only a sampo next line for the lead
## Raw request
> Split from T-6966 class A. Live 2026-11-26: 17 finished lanes (T-5378 T-5960 T-6149 T-6159 T-6161 T-6187 T-6231 T-6237 T-6238 T-6300 T-6308 T-6311 T-6342 T-6343 T-6361 T-6387 T-6524) sit at 'not reviewed at this tip': lanepilot._hand_back set changes_asked=lane-pilot and returned exception; lanes.stop_causes reports them no_report (changes_asked needs _changes_asked_ended, pilot-only commits); pilotsig.tick only resolves uncommitted and merge_conflict; nothing starts a fix round.
## Interpretation
Reading 1 (chosen): a quiet lane the pilot marked changes_asked=lane-pilot, with no live builder and no pilot held, gets one headless fix round automatically from pilotsig.tick (fm-builder, the review's findings as data), whose commit re-arms the review; after RESOLVE_TRIES it reports stuck once. Reading 2 (ruled out): leave it to the lead's sampo next relay line, which is what stalls today.
## Assumptions (confidence)
## Acceptance criteria
- [x] a quiet changes_asked=lane-pilot lane gets one fix round from pilotsig.tick, its commit re-arms the review, and past the cap it reports stuck once — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay`
## Non-goals
## Approach (options → choice → why)
1) use what exists: lanes.stop_causes 'changes_asked' + recover. fails: needs pilot-only commits, never true for a hand-back. 2) do less: a sampo next line louder. fails: still needs the lead. 3) chosen: pilotsig.plan returns ('changes the review asked for', fm-builder, 'changes_asked', prompt) for a quiet changes_asked=lane-pilot lane (clean tree, builder not alive, not held); the prompt names audits/<id>.builder.md and the last pilot_changes findings for the tip, framed as data; tick takes that cause; _resolve_run's _returned + spawn re-reviews the new tip; resolves counted per cause so conflict tries don't eat the cap. Likely outcome: the 17 held hand-backs get a fix commit each within a tick or two and re-enter review; failure mode: a finding the builder cannot fix loops, which the per-cause cap (2 rounds) and the one stuck report bound. Confidence 80%.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_pilotsig.py, plugin/lib/sampo/train.py, docs/map/files-lib-2.md, plugin/tests/test_train.py, plugin/lib/sampo/hooks.py; past FIXes T-5899.
## Execution prompt
## Steps
1. [x] red tests ChangesAskedRelay
2. [x] pilotsig.plan/tick: changes_asked fix round, per-cause cap
## Resume here
<!-- auto -->
- 2026-11-29T04:51:06Z steps 2/2 done
- git: foreman/T-6967; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/pilotsig.py
## Docs impact
none: the relay is internal to the pilot; no user-facing doc describes the fix round
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ChangesAskedRelay [ran] [world c30dcdb9a4] (2026-11-26T22:38:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ChangesAskedRelay [ran] [world c30dcdb9a4] (2026-11-26T22:39:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ChangesAskedRelay [ran] [world c30dcdb9a4] (2026-11-26T22:39:46Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ChangesAskedRelay [ran] [world c30dcdb9a4] (2026-11-26T22:40:12Z)
- (step 1) `prlimit --data=6000000000 timeout 900 python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.4 s) / FAILED (1 classes: test_lanepilot_trigger.ChangesAskedRelay) [ran] [tree 3bef3d23813c] [world c30dcdb9a4] (2026-11-26T22:44:44Z)
- (step 2) `prlimit --data=6000000000 timeout 900 python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.3 s) / OK [ran] [tree da63f34eec77] [world c30dcdb9a4] [rewound] (2026-11-26T22:45:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree be92ae907631] (2026-11-26T22:49:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree be92ae907631] (2026-11-26T22:49:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2e07e9fe29f6] (2026-11-26T22:51:07Z)
- (audit intent) `fm audit run (findings deferred to T-6981)` → ok [tree 2e07e9fe29f6] (2026-11-26T22:51:08Z)
- (audit edge) `fm audit run (findings deferred to T-6981)` → ok [tree 2e07e9fe29f6] (2026-11-26T22:51:08Z)
- (audit intent) `read the merged pilotsig.py diff (plan branch for _asked_ready, tick ids, _resolve_run unask after a returned commit) against the AC: a quiet changes_asked=lane-pilot lane gets one fix round, its commit re-arms the review, past the cap one stuck report` → pass: the fix round, the per-cause cap and the once-only stuck report match the AC; the unask runs only after a commit and the re-arm (spawn) follows it [tree 1a93bd215ca8] (2026-11-29T02:33:41Z)
- (audit adversary) `read the fix-round prompt (_asked_prompt): findings are review text, put into the agent argv as data with a framing line; the launch is argv list, no shell; the run is the existing _headless with its scratch cwd and bounded turns and budget` → pass: no shell path; the finding text is framed as data and bounded to 10 lines of 300 characters. Non-blocking residual: framing is the only guard against an injected finding steering a fix run; noted, not a new surface [tree 1a93bd215ca8] (2026-11-29T02:33:41Z)
- (audit edge) `read the ChangesAskedRelay tests: a busy project lock at _unask is retried (LockTimeout), a pilot_tip off the tip or a relaunched builder gets no round, the conflict tries do not consume the fix rounds, the cap reports stuck once` → pass: each edge has a test with a named assertion; no uncovered branch in _asked_ready found on reading [tree 1a93bd215ca8] (2026-11-29T02:33:41Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · Ran 6 tests in 6.1s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 5.7 s) / FAILED (1 classes: test_lanepilot_trigger.ChangesAskedRelay) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:05Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:34:11Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:34:13Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 4.9s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 4.8 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:47:35Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 94 tests in 30.6s (79 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 43.8 s; waited 11 s of 31 s wall for a slot (35%), 118 s summed over jobs) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:48:18Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 7.5s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 7.2 s) / OK (start tree + this task's tests) [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:48:36Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 2.0 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:48:36Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.6 s) / FAILED (1 classes: test_lanepilot_trigger.ChangesAskedRelay) [ran] [tree 97e0381b4649] [world c30dcdb9a4] (2026-11-29T04:49:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.6 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:49:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.4 s) / OK [ran] [tree d63d9d454b0d] [world c30dcdb9a4] (2026-11-29T04:49:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → ✗ exit 1 · Ran 7 tests in 1.6s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.5 s) / FAILED (1 classes: test_lanepilot_trigger.ChangesAskedRelay) [ran] [tree b7b25fd9011b] [world c30dcdb9a4] (2026-11-29T04:52:09Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger` → exit 0 · Ran 95 tests in 22.6s (79 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 1s; cpu 41.9 s) / OK [ran] [tree fd35593c2c6d] [world c30dcdb9a4] (2026-11-29T04:52:38Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k busy_through_every_try` → ✗ exit 1 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 0s; cpu 4.8 s) / FAILED (1 classes: test_lanepilot_trigger.ChangesAskedRelay) (start tree + this task's tests) [ran] [tree fd35593c2c6d] [world c30dcdb9a4] (2026-11-29T04:53:12Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k busy_through_every_try` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 0s; cpu 1.1 s) / OK [ran] [tree fd35593c2c6d] [world c30dcdb9a4] (2026-11-29T04:53:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.6 s) / OK [ran] [tree fd35593c2c6d] [world c30dcdb9a4] (2026-11-29T04:53:31Z)
- (audit intent) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → pass; the fix round, per-cause cap and once-only stuck report match the AC; the hand-back trigger gap is captured as T-7861 [tree fd35593c2c6d] (2026-11-29T04:53:31Z)
- (audit edge) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → found a LockTimeout after the unask's tries that skipped the re-arm; fixed test-first (red on the start tree, green now) [tree fd35593c2c6d] (2026-11-29T04:53:31Z)
- (audit adversary) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → pass; no guard, credential or exec path changed; the unask only clears three brief keys [tree fd35593c2c6d] (2026-11-29T04:53:31Z)
- (audit intent) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → pass; the fix round, per-cause cap and once-only stuck report match the AC; the hand-back trigger gap is captured as T-7861 [tree fd35593c2c6d] (2026-11-29T04:53:45Z)
- (audit edge) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → found a LockTimeout after the unask's tries that skipped the re-arm; fixed test-first (red on the start tree, green now) [tree fd35593c2c6d] (2026-11-29T04:53:45Z)
- (audit adversary) `sampo:fm-reviewer pass (intent, adversary, edge) on the diff; the edge finding was verified and fixed test-first; the trigger gap is captured as T-7861` → pass; no guard, credential or exec path changed; the unask only clears three brief keys [tree fd35593c2c6d] (2026-11-29T04:53:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ChangesAskedRelay` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 16 at a time; slowest: ChangesAskedRelay 1s; cpu 1.7 s) / OK [ran] [tree a196051676924a5ae7b06f1087d61cf798015684] [world c30dcdb9a4] (2026-11-29T04:54:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a19605167692] (2026-11-29T04:55:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a19605167692] (2026-11-29T04:55:15Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a19605167692] (2026-11-29T05:53:43Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a19605167692] (2026-11-29T05:53:43Z)
- (audit edge) `fm audit run (findings deferred to T-7873)` → ok [tree a19605167692] (2026-11-29T05:53:43Z)
## Log
- 2026-11-26T22:37:13Z created
- 2026-11-26T22:40:06Z set priority=urgent
- 2026-11-26T22:40:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6967.builder.md
- 2026-11-26T22:43:51Z focused
- 2026-11-26T22:43:51Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T22:44:04Z focused
- 2026-11-26T23:36:53Z merged worktree-agent-ace5b7a72a5c68fe0 in merge train
- 2026-11-27T04:38:59Z follow-ups settled (land): f-53b50f74 captured T-7139
- 2026-11-27T04:39:07Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 2a4fe7fa0de1
- 2026-11-27T05:43:04Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 31b3c9fece16
- 2026-11-27T06:36:50Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 019eb241dec9
- 2026-11-27T08:04:06Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 0ff814682343
- 2026-11-27T09:31:04Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 6954aeac344c
- 2026-11-27T12:19:12Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 e4ef49da996b
- 2026-11-27T17:46:38Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 0f8355a7f083
- 2026-11-28T00:26:35Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 2d66108e6db0
- 2026-11-28T06:55:35Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83 3262ed9f5800
- 2026-11-28T13:16:12Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83f d47c19a5c16c
- 2026-11-28T14:16:59Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83f 33d5ad23c5d6
- 2026-11-28T16:49:11Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83f f154969c294f
- 2026-11-28T17:55:22Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83f 3cab5188a4ed
- 2026-11-28T22:01:08Z land: close refused: T-6967 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 134fabbf8bc6 1f8ff4e83f 5c08a89e8aef
- 2026-11-29T00:16:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ace5b7a72a5c68fe0
- 2026-11-29T02:33:44Z lesson: a hand-back state needs an automatic path for its next step, and a cap; a status line that asks a person to act stalls silently
- 2026-11-29T04:47:11Z lane: ~/.claude/foreman.lanes/T-6967 on foreman/T-6967
- 2026-11-29T04:47:11Z focused
- 2026-11-29T04:47:16Z rewind: the working files (tree d63d9d454b0d) are back to before the proof of step(s) 2: reopened, their proofs kept as rewound
- 2026-11-29T04:53:47Z affected tests waived: run worker: the 72 linked test files are too many for a close here (39% of the suite); the lane's own module test_lanepilot_trigger is green (95 of 95) and the train's full gate covers this tree at me
- 2026-11-29T04:53:50Z done
- 2026-11-29T04:53:55Z committed 62ee37cbf7 (3 files)
- 2026-11-29T04:54:10Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T06:35:17Z merged foreman/T-6967 in merge train
- 2026-11-29T06:35:26Z lane removed: ~/.claude/foreman.lanes/T-6967
- 2026-12-03T17:40:52Z includes T-9668: Review findings left on T-6966 after its fix rounds
## Follow-ups captured
- [captured T-7139] FIX: pilotsig._stuck dedupes on the reason alone ('cap'), so a conflict cap report hides a later changes_asked cap report for the same brief; key the dedupe on reason+cause (found by T-6967's builder) (f-53b50f74 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6966 [FIX M, active, 3 steps] Finished lanes stall at 'not reviewed at this tip': gate/land disagree on returned, an exception at a tip is final, a changes_asked tip g…
- T-6843 [FEATURE M, planned, 8 steps] Batch: Test gap in the lane pilot: no test dri…; Pilot findings are checked before a pai…; A pilot that ends 'not await…
- decision 2026-11-25: T-6303 resume runs on Haiku, not the routed Sonnet
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_pilotsig.py
## Close fields
CHANGELOG: A lane the pilot sent back for changes gets one automatic fix round from the tick, instead of waiting for the lead to relay it (T-6967).
TITLE: Changes-asked lanes get their fix round from the tick, not the lead (T-6967)
LESSON: A hand-back state needs an automatic path for its next step, with a cap on that path; a status line that asks a person to act is a silent stall, because nothing errors and no test fails.
NUMBERS: 17 lanes held at 'not reviewed at this tip' (the request's live count, 2026-11-26) → not re-measured in this hand close; ChangesAskedRelay: 1 class red on the start tree → 6 tests OK on the current tree (1.7 s).
DOCS: none: the change is inside pilotsig's plan and tick; no user-facing doc covers the changes_asked relay, and the module map entry (docs/map/files-lib-2.md, fmpilotsig) is not edited here.
WHY-NOT-CAUGHT: the lanepilot trigger tests covered only the uncommitted and merge_conflict causes, so no test asserted that a changes_asked hand-back gets a tick-driven fix round; the stall showed only live. ChangesAskedRelay now asserts it.
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Measurements
17 lanes held at 'not reviewed at this tip' (the request's live count, 2026-11-26) → not re-measured in this hand close; ChangesAskedRelay: 1 class red on the start tree → 6 tests OK on the current tree (1.7 s).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_a_lock_busy_through_every_try_at_the_unask_still_re_arms_the_review (added in this lane); the earlier relay tests covered only retry-then-succeed
## Lessons
- A busy lock after the builder's commit must not stop the review's re-arm: the commit is the builder's work, and the review's settle clears a leftover mark
## Files touched
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_lanepilot_trigger.py
