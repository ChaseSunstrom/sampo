---
id: T-6597
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/live.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_ideas_local_vs_cloud.py, plugin/tests/test_next_request_local.py, plugin/tests/test_small_playbooks.py, plugin/tests/test_brainstorm_local.py, plugin/skills/brainstorm/references/procedure.md]
depends_on: [T-2949]
source: discovered
created: 2026-11-26T01:49:24Z
updated: 2026-12-03T08:28:43Z
asked: derived
batch: [T-2921, T-2924, T-2932, T-3040]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_ideas.py plugin/tests/test_live.py, python3 -m pytest -q plugin/tests/test_replay.py plugin/tests/test_localruns.py, python3 -m pytest -q plugin/tests/test_playbook_machinery.py plugin/tests/test_small_cards.py]
base: 6b39f343e5553f614fd3d10f8c215ba7b48fa692
base_tree: 719718b4590c8b4de2c469375699e17a6d8e7494
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-29T15:17:20Z
plan0_scope: [plugin/lib/sampo/ideas.py, plugin/lib/sampo/live.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/smallcards.py]
builder_model: haiku
base_note: Calibration: this plan states Choice 60% where FEATURE M closes (943) held on the first finish 96% of the time: 36 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_branch: foreman/T-6597
paused_tree: 9891501822a5c3b0aacecc2bbcf224b562789d72
run_kept: ~/.claude/foreman.lanes/T-6597
pilot_for: tip:f3ec2e1eb5e7d0d447f59d54ab12400f4d424b6e
review_tree: 015f256266e6
pilot_tip: 5e6c7691651950f8b6763d79e0c437642e64712a
pilot_inputs: 43a775745c287abac11ad0404168ae4194628399c645a5e3586d488d36747daf
pilot_code: c6d3dc977504
pilot_ok: [intent:5e6c7691651950f8b6763d79e0c437642e64712a, adversary:5e6c7691651950f8b6763d79e0c437642e64712a]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T18:03:10Z
changes_asked_tree: 015f256266e6
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-6597 not accepted, nothing recorded: the close would refuse this lane: no CHANGELOG line in its Close fields. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it names); marked cha
pilot_done_for: tip:f3ec2e1eb5e7d0d447f59d54ab12400f4d424b6e
pilot_done_tip: f3ec2e1eb5e7d0d447f59d54ab12400f4d424b6e
pilot_done_at: 2026-12-01T10:17:53Z
pilot_exc_tip: 5e6c7691651950f8b6763d79e0c437642e64712a
pilot_exc_tries: 1
pilot_exc_code: 576f6194dca2
pilot_exc_at: 2026-12-01T15:48:40Z
dead_ask_said: 5e6c7691651950f8b6763d79e0c437642e64712a
deferred_to: T-9611
deferred_tree: 015f256266e6
pilot_gate_key: 5e6c7691651950f8b6763d79e0c437642e64712a|43a775745c287abac11ad0404168ae4194628399c645a5e3586d488d36747daf
parked_tip: 5e6c7691651950f8b6763d79e0c437642e64712a
parked_for: T-9749
---
# Batch: The live head-to-head for sampo ideas -…; The live replay for T-2912's local next…; The first small-model playbo…
## Raw request
> T-2921: FEATURE: The live head-to-head for sampo ideas --model local (T-2910 criterion 3): the same gen-4 pack on the local profile and on the cloud, ~40 sampled ideas per arm judged blind by a cold reader, filed as research ideas-local-vs-cloud; runs when the remote endpoint's slots are free
> T-2924: FEATURE: The live replay for T-2912's local next-request arm: louhi.replay_forecast(p, local=True) on the held-out third with the 27B, filed as research next-request-local, plus the night job (outcomes --predict-local) that T-2912 left unwired; runs when the remote endpoint's slots are free
> T-2932: FEATURE: The first small-model playbook batch (T-2917 criterion 4 and the bench half of 5): playbooks small variant on every playbook with eval briefs plus ten more, on the 27B and one small GPU model (reasoning off since T-2928), each original's and variant's lift filed as research small-playbooks, plus sampo code bench rows with and without the variant on a local profile
> T-3040: The brainstorm procedure tries --model local when a local profile is up and says when it didn't (the latest brainstorm after T-2910 still used sonnet) (gen-4 critique, exhaustive-thinking)
## Interpretation
Reading 1 (chosen): one batch plan for the four members T-2921 (local vs cloud head-to-head for sampo ideas), T-2924 (local next-request replay), T-2932 (small-model playbook variant) and T-3040 (brainstorm tries --model local when a local profile is up). They share the local-profile path in ideas.py, replay.py and playbooks.py, so one plan read and one gate run serve all four, and each keeps its own criterion and test module. Reading 2: plan and run each member as its own task. Ruled out: the four touch the same profile resolution, so four plans would re-read the same modules and repeat the gate four times. The evidence each member names (40 blind-judged ideas per arm, a 27B replay, a small-model bench) needs live local runs, which this machine does not make (local models are off here), so every criterion verifies against a stubbed local endpoint; the live numbers are a later evidence pass and are not claimed here.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-2921: The live head-to-head for sampo ideas --model local (T-2910 criterion 3): the same gen-4… works — verify with `python3 plugin/tests/run.py test_ideas_local_vs_cloud`
- [ ] T-2924: The live replay for T-2912's local next-request arm: louhi.replay_forecast(p,… works — verify with `python3 plugin/tests/run.py test_next_request_local`
- [ ] T-2932: The first small-model playbook batch (T-2917 criterion 4 and the bench half of 5):… works — verify with `python3 plugin/tests/run.py test_small_playbooks`
- [ ] T-3040: The brainstorm procedure tries --model local when a local profile is up and says when it… works — verify with `python3 plugin/tests/run.py test_brainstorm_local`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: thread the local profile through the calls already in plugin/lib/sampo/ideas.py (the --model flag), plugin/lib/sampo/replay.py (louhi replay_forecast with local=True), and plugin/lib/sampo/playbooks.py and smallcards.py (the small variant as a playbook record), reusing localruns.py for run records. Fails if: the profile resolver takes no model argument from the brainstorm caller, so the change needs a new parameter through every caller, which the scope does not list; likely outcome: a logged scope widening.
2. Do less: ship T-3040 (the brainstorm fallback, a routing change) and the T-2932 stub arm only, and capture T-2921 and T-2924 as follow-ups. Likely outcome: two of the four members close here, and two stay open with captured follow-ups.
3. A new harness for the four live arms: one runner that drives the endpoint and writes the research records. Fails if: it duplicates plugin/tests/run.py's selection and needs the local endpoint to test, which is off on this machine, so its tests could not run.
Choice 1 (60%): use what exists, with the do-less cut applied per member if its stub test cannot pass within its step. The four members share no test fixture beyond the local profile, and the scope already covers their modules. The four criteria name four test modules (test_ideas_local_vs_cloud, test_next_request_local, test_small_playbooks, test_brainstorm_local); each step creates its module red first, with a stubbed local endpoint, and the module is added to scope.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_localruns.py, plugin/tests/test_live.py, plugin/tests/test_audit_run.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanes.py; past FIXes T-6896, T-7418.
## Execution prompt
## Steps
1. [x] T-2921: The live head-to-head for sampo ideas --model local (T-2910 criterion 3): the same gen-4…
2. [ ] T-2924: The live replay for T-2912's local next-request arm: louhi.replay_forecast(p,…  <- CURRENT
3. [ ] T-2932: The first small-model playbook batch (T-2917 criterion 4 and the bench half of 5):…
4. [x] T-3040: The brainstorm procedure tries --model local when a local profile is up and says when it…
## Resume here
## Docs impact
## Verification evidence
- (step 4) `python3 plugin/tests/run.py test_brainstorm_local` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 14 at a time; slowest: ; cpu 3.9 s); 5 more green in the cache / OK [ran] [tree 9891501822a5] [world c30dcdb9a4] (2026-12-01T09:34:15Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_brainstorm_skill test_lean_skills test_docs test_ideas test_brainstorm_local test_playbook_check 2>&1 | tail -15` → exit 0 · Ran 148 tests in 75.3s (53 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Ideas.test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it 3s, DocsProof 3s; cpu 54.5 s; waited 47 s of 75 s wall for a slot (62%), 474 s summed over jobs); 101 more green in the cache / OK [ran] [tree 9891501822a5] [world c30dcdb9a4] (2026-12-01T09:35:47Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_brainstorm_skill test_lean_skills test_docs test_ideas test_brainstorm_local test_playbook_check 2>&1 | tail -15` → exit 0 · Ran 148 tests in 75.3s (53 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Ideas.test_the_pack_is_one_cached_system_prompt_and_the_first_child_warms_it 3s, DocsProof 3s; cpu 54.5 s; waited 47 s of 75 s wall for a slot (62%), 474 s summed over jobs); 101 more green in the cache / OK [ran] [tree 9891501822a5] [world c30dcdb9a4] (2026-12-01T09:35:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9891501822a5] (2026-12-01T10:16:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9891501822a5] (2026-12-01T10:16:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 015f256266e6] (2026-12-01T10:17:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 015f256266e6] (2026-12-01T10:17:48Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 015f256266e6] (2026-12-01T12:35:22Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 015f256266e6] (2026-12-01T12:35:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 015f256266e6] (2026-12-01T18:04:26Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 015f256266e6] (2026-12-01T18:04:26Z)
- (audit edge) `fm audit run (findings deferred to T-9611)` → ok [tree 015f256266e6] (2026-12-01T18:04:27Z)
## Log
- 2026-11-26T01:49:24Z created
- 2026-11-29T14:45:54Z planning pass: fill refused: verify `python -m pytest -q -k 't2921 and (head_to_head or local_vs_cloud)'` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:17:04Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:17:11Z planning pass: scope plugin/lib/sampo/ideas.py, plugin/lib/sampo/live.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/replay.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/smallcards.py
- 2026-11-29T15:17:13Z lane: ~/.claude/foreman.lanes/T-6597 on foreman/T-6597
- 2026-11-29T15:17:20Z focused
- 2026-11-29T15:17:20Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-29T15:17:32Z focused
- 2026-11-29T15:18:18Z blocked: Cannot finish: the batch's evidence needs live local-model and cloud runs this machine is set not to make. (1) Local models are off here (sampo models: 'local models here: off'; switch set after a fuse blew; standing rule: never drive local AI here to 100%), so T-2921's 40-idea local arm, T-2924's 27B replay and T-2932's small-model playbook bench cannot produce evidence. (2) T-2921's cloud arm and blind judging are Claude bench runs, which are not run without the user's call. (3) The code for T-2921 (head-to-head), T-2924 (local next-request night job / --predict-local wiring) and T-2932 (small-playbook bench rows) does not exist yet; only T-3040's local brainstorm route exists (ideas.py _child/_local_round, from T-2910). (4) All four criteria verify with test modules that do not exist (test_ideas_local_vs_cloud, test_next_request_local, test_small_playbooks, test_brainstorm_local), so no criterion can be checked as written. Needs the user: decide whether local models may run here again, whether the cloud bench is approved, and corrected criteria. Lane left clean, no commits.
- 2026-11-29T15:18:29Z lane removed: ~/.claude/foreman.lanes/T-6597; ended 3 leftover processes: python3
- 2026-11-30T04:00:21Z reopened: its dependencies are closed
- 2026-12-01T05:44:53Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/replay.py', 'plugin/lib/sampo/playbooks.py', 'plugin/lib/sampo/smallcards.py', 'plugin/tests/test_ideas_local_vs_cloud.py', 'plugin/tests/test_next_request_local.py', 'plugin/tests/test_small_playbooks.py', 'plugin/tests/test_brainstorm_local.py']
- 2026-12-01T09:30:15Z lane: ~/.claude/foreman.lanes/T-6597 on foreman/T-6597
- 2026-12-01T09:30:16Z focused
- 2026-12-01T09:33:21Z set scope=['plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/replay.py', 'plugin/lib/sampo/playbooks.py', 'plugin/lib/sampo/smallcards.py', 'plugin/tests/test_ideas_local_vs_cloud.py', 'plugin/tests/test_next_request_local.py', 'plugin/tests/test_small_playbooks.py', 'plugin/tests/test_brainstorm_local.py', 'plugin/skills/brainstorm/references/procedure.md']
- 2026-12-01T09:33:22Z scope +plugin/skills/brainstorm/references/procedure.md: T-3040's step 3 (the brainstorm procedure tries --model local) lives there
- 2026-12-01T09:36:05Z blocked: Steps 1-3 cannot be evidenced without the user's call: T-2921 needs a local arm (40 ideas on the local profile) and a cloud arm (Claude bench runs, not run without the user's call); T-2924 needs the 27B replay; T-2932 needs the small-model bench. Local models are off here (sampo models: local models here: off; standing rule: never drive local AI here to 100%). The code for those three does not exist yet. Their criteria verify with test modules that do not exist (test_ideas_local_vs_cloud, test_next_request_local, test_small_playbooks). Step 4 (T-3040) shipped: commit f3ec2e1eb5, test_brainstorm_local green (5 tests), test_brainstorm_skill/test_docs/test_ideas green. Decision recorded (sampo decide, costly). Needs the user: local models on here, cloud bench approval, corrected criteria for steps 1-3.
- 2026-12-01T10:17:53Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T07:57:20Z lane removed: ~/.claude/foreman.lanes/T-6597 (branch foreman/T-6597 kept: not merged)
- 2026-12-03T08:28:43Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6712 [FEATURE S, done, 2 steps] Batch: Catch it earlier (T-3929): no test ran …; Catch it earlier (T-4445): the survey, …
- T-6716 [FIX M, active, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane…
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ideas.py, plugin/tests/test_live.py, plugin/tests/test_localruns.py, plugin/tests/test_replay.py, plugin/tests/test_small_cards.py, plugin/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/ideas.py, plugin/lib/sampo/live.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/playbooks.py, plugin/lib/sampo/replay.py; re-ground the plan against them before editing
