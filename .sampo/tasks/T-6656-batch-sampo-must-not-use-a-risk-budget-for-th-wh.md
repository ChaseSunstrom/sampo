---
id: T-6656
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/risk.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/panels.py, plugin/tests/test_risk.py, plugin/tests/test_hooks.py, plugin/tests/test_panels.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_standing_steers.py, plugin/cards/_lib/panelkit.py, plugin/cards/panel-waterfall, plugin/cards/panel-heatmap, pytest.ini]
depends_on: []
source: steer
created: 2026-11-26T01:50:08Z
updated: 2026-11-30T04:06:21Z
asked: derived
batch: [T-3493, T-3710, T-3735, T-3754, T-3889, T-4095, T-4112, T-5551]
planned_by: run-plan
rival_at: 2026-11-29T14:33:49Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_risk.py plugin/tests/test_panels.py -q, python3 -m pytest plugin/tests/test_guard_sampo.py -q, python3 -m pytest plugin/tests/test_budget.py -q]
lane_branch: foreman/T-6656
base: cf3fd0a180523d49d29f2e49a8365f5762a016b6
base_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T02:10:21Z
plan0_scope: [plugin/lib/sampo/risk.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/panels.py]
builder_model: haiku
review_tree: 51bf88782667
changes_asked: aa826f7daccd2c9b2
changes_asked_at: 2026-11-30T02:28:39Z
changes_asked_tree: 555c0922e1cf
ptier: normal
ptier_why: claimed M; 15 files; 603 changed lines; no linked test for plugin/cards/_lib/panelkit.py, plugin/cards/panel-heatmap/card.json, plugin/cards/panel-heatmap/check.py, 7 left out
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:57:23Z
returned_tip: eebaea21f1612d0f6770505257d137e1590972cc
deferred_to: T-8532
deferred_tree: 51bf88782667
reviewed_tip: 1451ee9095599854c858baa01dcb93f956c8a7b6
accepted_tip: 1451ee9095599854c858baa01dcb93f956c8a7b6
accepted_at: 1796007683.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T04:06:21Z
---
# Batch: Sampo must not use a risk budget for th…; When the user has bypass-permissions mo…; When the work involves panel…
## Raw request
> T-3493: you don;'t need a risk budget, so disable it for this project
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3710: I have bypass permissions on and it isnt getting waved
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3735: also you can come up with more panel types too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3754: again, I shouldnt even need to say stuff like that
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3889: sudo password on the jarvis ct is root
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4095: and AURA stands for: Autonomous Unified Reasoning Agent
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4112: and it doesn't need to just be a classification model
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5551: you can use as many subagents as you want
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3493, T-3710, T-3735, T-3754, T-3889, T-4095, T-4112, T-5551 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6656. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3493: Sampo must not use a risk budget for this project: disable the risk-budget setting in… works — verify with `pytest -q -k T3493`
- [x] T-3710: When the user has bypass-permissions mode on, treat it as a standing grant for routine… works — verify with `pytest -q -k T3710`
- [x] T-3735: When the work involves panel types (the panels in the UI, dashboard or layout the user… works — verify with `pytest -q -k T3735`
- [x] T-3754: Treat any correction the user has to repeat ("again…") as a standing rule for all later… works — verify with `pytest -q -k T3754`
- [x] T-3889: On the jarvis CT (container), the sudo password is `root`. When a sudo prompt on that… works — verify with `pytest -q -k T3889`
- [x] T-4095: Treat "AURA" as the project's name, standing for "Autonomous Unified Reasoning Agent".… works — verify with `pytest -q -k T4095`
- [x] T-4112: Don't limit the solution to a classification model. Treat classification as one option… works — verify with `pytest -q -k T4112`
- [x] T-5551: Subagents are pre-authorized for this work: spawn as many as helpful, with no per-spawn… works — verify with `pytest -q -k T5551`
## Non-goals
## Approach (options → choice → why)
1. use what exists: record each user steer with fm decide --cites 'user steer' --check CMD, keeping the user's words as written, and add a pytest check per rule. Fails if: the expander widens a steer into a broader rule than the user's words, which the 22% held-out coverage suggests can happen. 2. do less: record only the two steers that change behaviour now (T-3493 and T-3889) and leave the rest as notes; likely outcome: the other steers get repeated later and the user has to say them again. 3. keep one verbatim steer file with no expander; fails if: the file is not read by the tools, so the rules have no effect. Choice 1 (55%): it keeps the user's wording and gives each rule a check, though the expander risk means each check must test the narrow reading. T-3889: the sudo password must not be written into the plan, the repo or the checks; store it in the secret store the user already uses, and the T-3889 check should fail if the plaintext appears in the repo.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py; past FIXes T-3538, T-6441, T-6677, T-6689, T-6706.
## Execution prompt
## Steps
1. [x] T-3493: Sampo must not use a risk budget for this project: disable the risk-budget setting in…
2. [x] T-3710: When the user has bypass-permissions mode on, treat it as a standing grant for routine…
3. [x] T-3735: When the work involves panel types (the panels in the UI, dashboard or layout the user…
4. [x] T-3754: Treat any correction the user has to repeat ("again…") as a standing rule for all later…
5. [x] T-3889: On the jarvis CT (container), the sudo password is `root`. When a sudo prompt on that…
6. [x] T-4095: Treat "AURA" as the project's name, standing for "Autonomous Unified Reasoning Agent".…
7. [x] T-4112: Don't limit the solution to a classification model. Treat classification as one option…
8. [x] T-5551: Subagents are pre-authorized for this work: spawn as many as helpful, with no per-spawn…
## Resume here
<!-- auto -->
- 2026-11-30T02:37:32Z steps 8/8 done
- git: foreman/T-6656; 8 uncommitted: plugin/cards/_lib/panelkit.py, plugin/tests/test_hooks.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_panels.py, plugin/tests/test_risk.py, plugin/tests/test_standing_steers.py, plugin/cards/panel-heatmap/, plugin/cards/panel-waterfall/
- touched since last checkpoint: plugin/cards/_lib/panelkit.py, plugin/cards/panel-waterfall/tests.json, plugin/tests/test_panel_kinds.py, plugin/tests/test_standing_steers.py
## Docs impact
none: test_docsdrift passes; the panel kinds come from the registry, and no hand-written doc lists them
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest test_risk -k T3493` → exit 0 · Ran 1 test in 0.228s / OK [ran] [tree 63806db71516] [world c30dcdb9a4] (2026-11-30T02:11:35Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_hooks.BypassWaves` → exit 0 · Ran 1 test in 0.511s / OK [ran] [tree 08cc358b5ed5] [world c30dcdb9a4] (2026-11-30T02:12:12Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_panel_kinds -k T3735` → exit 0 · Ran 6 tests in 0.149s / OK [ran] [tree b37d25ba54bb] [world c30dcdb9a4] (2026-11-30T02:20:31Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3754` → exit 0 · Ran 1 test in 0.140s / OK [ran] [tree 555c0922e1cf] [world c30dcdb9a4] (2026-11-30T02:22:39Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3889` → exit 0 · Ran 1 test in 0.042s / OK [ran] [tree 555c0922e1cf] [world c30dcdb9a4] (2026-11-30T02:22:39Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4095` → exit 0 · Ran 1 test in 0.115s / OK [ran] [tree 555c0922e1cf] [world c30dcdb9a4] (2026-11-30T02:22:40Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4112` → exit 0 · Ran 1 test in 0.146s / OK [ran] [tree 555c0922e1cf] [world c30dcdb9a4] (2026-11-30T02:22:41Z)
- (step 8) `cd plugin/tests && python3 -m unittest test_standing_steers -k T5551` → exit 0 · Ran 1 test in 0.241s / OK [ran] [tree 555c0922e1cf] [world c30dcdb9a4] (2026-11-30T02:22:42Z)
- (step 3) `cd plugin/tests && python3 -m unittest test_panel_kinds -k T3735` → exit 0 · Ran 7 tests in 0.156s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:38Z)
- (step 4) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3754` → exit 0 · Ran 1 test in 0.232s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:39Z)
- (step 5) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3889` → exit 0 · Ran 1 test in 0.004s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:40Z)
- (step 6) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4095` → exit 0 · Ran 1 test in 0.014s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:41Z)
- (step 7) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4112` → exit 0 · Ran 1 test in 0.114s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:41Z)
- (step 8) `cd plugin/tests && python3 -m unittest test_standing_steers -k T5551` → exit 0 · Ran 1 test in 0.217s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:42Z)
- (step 2) `cd plugin/tests && python3 -m unittest test_hooks -k T3710` → exit 0 · Ran 1 test in 0.569s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:30:44Z)
- (audit intent) `fm-reviewer` → 2 important fixed (waterfall totals; test that missed heights), 1 test overwrite restored, 2 proxy checks tightened [tree a927c553fbf5] (2026-11-30T02:31:03Z)
- (audit adversary) `fm-reviewer` → shell=True removed from the checks; git grep exit 128 no longer passes; no secret value in any file [tree a927c553fbf5] (2026-11-30T02:31:04Z)
- (audit maintainer) `fm-reviewer` → sign regex widening noted as a nit, kept: numbers were already shape-allowed [tree a927c553fbf5] (2026-11-30T02:31:04Z)
- (ac 1) `cd plugin/tests && python3 -m unittest test_risk -k T3493` → exit 0 · Ran 1 test in 0.235s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:32Z)
- (ac 2) `cd plugin/tests && python3 -m unittest test_hooks -k T3710` → exit 0 · Ran 1 test in 0.565s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:33Z)
- (ac 3) `cd plugin/tests && python3 -m unittest test_panel_kinds -k T3735` → exit 0 · Ran 7 tests in 0.151s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:36Z)
- (ac 4) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3754` → exit 0 · Ran 1 test in 0.308s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:37Z)
- (ac 5) `cd plugin/tests && python3 -m unittest test_standing_steers -k T3889` → exit 0 · Ran 1 test in 0.007s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:37Z)
- (ac 6) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4095` → exit 0 · Ran 1 test in 0.011s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:38Z)
- (ac 7) `cd plugin/tests && python3 -m unittest test_standing_steers -k T4112` → exit 0 · Ran 1 test in 0.118s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:39Z)
- (ac 8) `cd plugin/tests && python3 -m unittest test_standing_steers -k T5551` → exit 0 · Ran 1 test in 0.208s / OK [ran] [tree a927c553fbf5] [world c30dcdb9a4] (2026-11-30T02:38:40Z)
- (step 3) `python3 -I /tmp/t6656-shots/render.py && rsvg-convert -o /tmp/t6656-shots/heatmap-dark.png /tmp/t6656-shots/heatmap-dark.svg` → exit 0 · heatmap dark ok 8826 / heatmap light ok 8826 [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:40:55Z)
- (ac 1) `pytest -q -k T3493` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 2) `pytest -q -k T3710` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 3) `pytest -q -k T3735` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 4) `pytest -q -k T3754` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 5) `pytest -q -k T3889` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 6) `pytest -q -k T4095` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 7) `pytest -q -k T4112` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 8) `pytest -q -k T5551` → ✗ exit 127 (never ran: command not found) · bash: line 1: pytest: command not found [ran] [tree 9056b9c83af9] [world c30dcdb9a4] (2026-11-30T02:41:05Z)
- (ac 1) `pytest -q -k T3493` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 5.16s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 2) `pytest -q -k T3710` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 5.38s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 3) `pytest -q -k T3735` → exit 0 · .......                                                                  [100%] / 7 passed, 19974 deselected in 4.85s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 4) `pytest -q -k T3754` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.87s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 5) `pytest -q -k T3889` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.95s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 6) `pytest -q -k T4095` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.88s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 7) `pytest -q -k T4112` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.94s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (ac 8) `pytest -q -k T5551` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 5.09s [ran] [tree e0a04f450c65] [world c30dcdb9a4] (2026-11-30T02:45:03Z)
- (audit intent) `affected suite 913 tests: 909 pass; the 4 failures (PluginPins.GuardFriction, test_risk usage_pace, StopOnlyWaits x2) also fail at base 6f55c5dc8d; the 8 criteria pass under their pytest commands (pytest installed as a uv tool); panel and calling-card suites re-run after the heatmap layout fix: 244 pass` → each of the 8 steer rules is in the batch and has a test or a recorded decision with its check [tree e0a04f450c65] (2026-11-30T02:45:03Z)
- (audit adversary) `affected suite 913 tests: 909 pass; the 4 failures (PluginPins.GuardFriction, test_risk usage_pace, StopOnlyWaits x2) also fail at base 6f55c5dc8d; the 8 criteria pass under their pytest commands (pytest installed as a uv tool); panel and calling-card suites re-run after the heatmap layout fix: 244 pass` → bypass waves stay blocked for state-env and fetched-text commands; the sudo credential value is written nowhere (git grep test) [tree e0a04f450c65] (2026-11-30T02:45:03Z)
- (audit maintainer) `affected suite 913 tests: 909 pass; the 4 failures (PluginPins.GuardFriction, test_risk usage_pace, StopOnlyWaits x2) also fail at base 6f55c5dc8d; the 8 criteria pass under their pytest commands (pytest installed as a uv tool); panel and calling-card suites re-run after the heatmap layout fix: 244 pass` → new panel kinds are registered in ROUND3 and have calling cards; the standing checks read the repo rule where it lives; pytest.ini ignores only the fixture dir [tree e0a04f450c65] (2026-11-30T02:45:03Z)
- (audit edge) `affected suite 913 tests: 909 pass; the 4 failures (PluginPins.GuardFriction, test_risk usage_pace, StopOnlyWaits x2) also fail at base 6f55c5dc8d; the 8 criteria pass under their pytest commands (pytest installed as a uv tool); panel and calling-card suites re-run after the heatmap layout fix: 244 pass` → heatmap with one row or one column keeps the cell cap and the centred block [tree e0a04f450c65] (2026-11-30T02:45:03Z)
- (ac 1) `pytest -q -k T3493` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 5.02s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 2) `pytest -q -k T3710` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 5.11s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 3) `pytest -q -k T3735` → exit 0 · .......                                                                  [100%] / 7 passed, 19974 deselected in 5.21s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 4) `pytest -q -k T3754` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.92s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 5) `pytest -q -k T3889` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.72s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 6) `pytest -q -k T4095` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.74s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 7) `pytest -q -k T4112` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.88s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (ac 8) `pytest -q -k T5551` → exit 0 · .                                                                        [100%] / 1 passed, 19980 deselected in 4.79s [ran] [tree 8d3d2b1803a889f7561d407fb8f1fddbba9ef459] [world c30dcdb9a4] (2026-11-30T02:58:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8d3d2b1803a8] (2026-11-30T02:59:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8d3d2b1803a8] (2026-11-30T02:59:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 51bf88782667] (2026-11-30T03:01:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 51bf88782667] (2026-11-30T03:01:19Z)
- (audit intent) `fm audit run (findings deferred to T-8532)` → ok [tree 51bf88782667] (2026-11-30T03:01:20Z)
## Log
- 2026-11-26T01:50:08Z created
- 2026-11-29T14:31:36Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T15:02:13Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:33:29Z planning pass: wrote dissent from one model call
- 2026-11-29T15:33:35Z planning pass: scope plugin/lib/sampo/risk.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/panels.py
- 2026-11-30T02:10:18Z lane: ~/.claude/foreman.lanes/T-6656 on foreman/T-6656
- 2026-11-30T02:10:21Z focused
- 2026-11-30T02:10:21Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T02:12:09Z set scope=['plugin/lib/sampo/risk.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_panels.py']
- 2026-11-30T02:12:11Z scope widened to plugin/tests/test_risk.py and test_hooks.py: the step tests live there (T-3493 pin, T-3710 bypass regression)
- 2026-11-30T02:13:01Z set scope=['plugin/lib/sampo/risk.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_panel_kinds.py', 'plugin/cards/_lib/panelkit.py']
- 2026-11-30T02:13:02Z scope widened to plugin/cards/_lib/panelkit.py: the two new panel kinds (waterfall, heatmap) are registered there, one function each
- 2026-11-30T02:18:02Z set scope=['plugin/lib/sampo/risk.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_panel_kinds.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-waterfall', 'plugin/cards/panel-heatmap']
- 2026-11-30T02:18:02Z scope: widened to plugin/cards/panel-waterfall and panel-heatmap (the two new calling cards for T-3735 step 3)
- 2026-11-30T02:22:01Z set scope=['plugin/lib/sampo/risk.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_panel_kinds.py', 'plugin/tests/test_standing_steers.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-waterfall', 'plugin/cards/panel-heatmap']
- 2026-11-30T02:22:02Z scope: + plugin/tests/test_standing_steers.py (the verify target for steps 4-8: each standing decision's own check)
- 2026-11-30T02:40:55Z surface waived: the new panels are SVG files from the card generator, with no URL or browser to reach; the rendered dark and light SVGs were converted to PNG and read: the heatmap grid now fills the panel (the 34 px row cap left the bottom half empty; fixed, cap 72 px, grid centred), and the waterfall shows its total bars at their values
- 2026-11-30T02:42:55Z set scope=['plugin/lib/sampo/risk.py', 'plugin/lib/sampo/budget.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/panels.py', 'plugin/tests/test_risk.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_panel_kinds.py', 'plugin/tests/test_standing_steers.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-waterfall', 'plugin/cards/panel-heatmap', 'pytest.ini']
- 2026-11-30T02:42:55Z scope widened: pytest.ini (repo root): the criteria's verify commands run pytest from the root, and collection stopped on the deliberate fixture plugin/tests/fixtures/instruments/repo/tests/price_test.py (an uninstalled import); the ini ignores only that fixture dir
- 2026-11-30T02:45:24Z done
- 2026-11-30T02:45:34Z committed 597a185b8b (16 files)
- 2026-11-30T02:57:23Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:59:44Z lane removed: ~/.claude/foreman.lanes/T-6656 (branch foreman/T-6656 kept: not merged)
- 2026-11-30T04:06:21Z merged foreman/T-6656 in merge train
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** turn each of the eight steers (T-3493 … T-5551) into one standing decision with `fm decide --cites 'user steer' --check CMD`. Each needs its own executable check. The expander's 22% held-out coverage means each rule should stay close to the user's literal words, not the expander's br…
- **Partial:** some steers can't stand as rules on their own:
- T-3710 ("bypass permissions on and it isn't getting waved") is a bug report against the permission gate in `plugin/lib/fmguard.py` / `plugin/lib/sampo/hooks.py`, so it needs a fix plus a check, not just a decision.
- T-3754 ("I shouldn't even need to say stuff like that") has no content without its preceding turn, so it should attach as a meta-steer to whatever it followed.
Approaches:
- **Per-steer decision with a targeted grep/CLI check** (recommended):
- T-3493: `fm` config query asserting risk budget is off.
- T-3735: check that the panel-type registry in `mods/foreman-ui` / `mods/sampo-ui` allows additions beyond the fixed set.
- T-5551: assert no subagent ceiling in `lanes.py`.
Failure modes:
- **Leaked secret:** T-3889's password gets persisted in plaintext into `.sampo/tasks/` or decision records (and maybe `CHANGELOG.md`), then propagated by `fm replay`/archive into `.sampo/archive/`.
- **Over-broad rules:** the 22%-coverage expander's rules get recorded as-is. For example, T-5551 broadens into "ignore all resource limits", or T-3493 into "disable all budgets/guards in `fmguard.py`". Either one silently removes safety gates the user didn't mention.
- **Vacuous checks:** `--check` commands like `true` or `test -f` pass under `fm doctor` while asserting nothing. Or T-3710 gets "decided" without fixing the bypass path in `hooks.py`, so the permission prompt still fires.
- **Contextless rules:** T-3754 and T-4095 become rules with no anchor, cluttering the decision set. Or a T-4112 check hardcodes a `train.py` model type and breaks `plugin/tests/test_accept_*.py`.
## Dissent
- [x] rival reading: **Partial:** some steers can't stand as rules on their own: — answered: adopted: partial. Some steers cannot stand alone as rules. T-3710 needs a gate fix and T-3754 needs its preceding turn, so both are handled separately and the rest of the batch proceeds. for: rival r…
- [x] rival reading: T-3710 ("bypass permissions on and it isn't getting waved") is a bug report against the permission gate in `plugin/lib/fmguard.py` / `plugin/lib/sampo/hooks.py`, so it needs a fix plus a check, not just a decision. — answered: adopted: T-3710 is a bug report against the permission gate, so it needs a fix in plugin/lib/fmguard.py or plugin/lib/sampo/hooks.py plus a check, not only a standing rule. for: rival reading: T-3710…
- [x] rival reading: T-3754 ("I shouldn't even need to say stuff like that") has no content without its preceding turn, so it should attach as a meta-steer to whatever it followed. — answered: adopted: T-3754 attaches as a meta-steer to the turn it followed, since it has no content alone. The standing rule is that a repeated correction becomes a rule, with the earlier turn cited. for: riva…
- [x] rival approach: **Per-steer decision with a targeted grep/CLI check** (recommended): — answered: adopted: the per-steer targeted grep/CLI check is what each criterion runs, so it is folded into option 1 instead of kept as a separate approach. for: rival approach: **Per-steer decision with a targ…
- [x] rival approach: T-3493: `fm` config query asserting risk budget is off. — answered: adopted: a config query asserting the risk budget is off is the check for T-3493. for: rival approach: T-3493: fm config query asserting risk budget is off.
- [x] rival approach: T-3735: check that the panel-type registry in `mods/foreman-ui` / `mods/sampo-ui` allows additions beyond the fixed set. — answered: adopted: the check should confirm that the panel-type registry in mods/foreman-ui and mods/sampo-ui accepts additions beyond the fixed set. The steer is only testable if the registry allows it. for: …
- [x] rival approach: T-5551: assert no subagent ceiling in `lanes.py`. — answered: adopted: assert no subagent ceiling in lanes.py, but not as the sole check, because the absence of a ceiling does not by itself prove pre-authorization. for: rival approach: T-5551: assert no subagen…
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_budget.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_hooks.py, pl…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/panels.py; re-ground the plan against them before editing
## Lessons
- a grid kind must fill its panel: a capped row height left half the heatmap empty; render the SVG to PNG and look before closing a panel task
## Files touched
- plugin/tests/test_risk.py
- plugin/tests/test_hooks.py
- plugin/cards/_lib/panelkit.py
- plugin/tests/test_panel_kinds.py
- plugin/cards/panel-waterfall/card.json
- plugin/cards/panel-waterfall/gen.py
- plugin/cards/panel-waterfall/check.py
- plugin/cards/panel-waterfall/tests.json
- plugin/cards/panel-heatmap/card.json
- plugin/cards/panel-heatmap/gen.py
- plugin/cards/panel-heatmap/check.py
- plugin/cards/panel-heatmap/tests.json
- plugin/tests/test_panels.py
- plugin/tests/test_standing_steers.py
- pytest.ini
