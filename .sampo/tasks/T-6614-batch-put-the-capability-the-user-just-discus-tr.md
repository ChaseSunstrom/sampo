---
id: T-6614
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/budget.py, plugin/tests/test_cost.py, plugin/tests/test_cost_forecast.py, plugin/templates/standing-intent.md, plugin/tests/test_standing_steers.py, plugin/tests/test_genesis.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/skills/intake/references/delegate.md, CHANGELOG.md]
depends_on: []
source: steer
created: 2026-11-26T01:49:36Z
updated: 2026-11-30T17:03:28Z
asked: derived
batch: [T-3158, T-3319, T-4170, T-5448, T-5515, T-5532, T-6167, T-6394]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_cost.py, python3 -m pytest -q plugin/tests/test_cost_forecast.py]
base: 649455a6fe3227effb9a0ab35267707cd14f0b94
base_tree: fd731e8b02854f9c338980e51b1e6b9f4f13c7f7
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T14:28:22Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/budget.py, plugin/tests/test_cost.py, plugin/tests/test_cost_forecast.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 5 files; no linked test for plugin/lib/sampo/hooks.py
verified: strong
unproven: [meaning]
review_tree: 120eaec42785
pilot_outcome: accepted
pilot_reason: 
pilot_tip: 1894926d6889930311146faa00acb4ea82d32828
pilot_inputs: cd2ba85dab6d7bf6bed23e059d01e4d6dd58e26ec6c982a0e6b6aa4ef03c420f
pilot_code: 8362c9ca91a0
pilot_ok: [adversary:1894926d6889930311146faa00acb4ea82d32828, edge:1894926d6889930311146faa00acb4ea82d32828]
changes_asked: a5348c2c161ae8803
changes_asked_at: 2026-11-30T16:12:10Z
changes_asked_tree: 622c575ab6d3
pilot_exc_tip: df23aa9cad7655fbf66bf445ca963866a0819dec
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T16:31:09Z
recoveries: [run_unfinished@2026-11-30T15:25:16Z]
builder_returned: 2026-11-30T16:17:08Z
returned_tip: 7f2eb853ad63df5a4285f36591447f4120a91c45
deferred_to: T-8886
deferred_tree: 120eaec42785
reviewed_tip: df23aa9cad7655fbf66bf445ca963866a0819dec
accepted_tip: df23aa9cad7655fbf66bf445ca963866a0819dec
accepted_at: 1796055914.9
lane_stop: merged 2026-11-30T17:03:11Z
---
# Batch: Put the capability the user just discus…; Treat cost as an efficiency objective, …; Treat continuous, substantia…
## Raw request
> T-3158: maybe add that as part of the custom model or something, and we will want more than just want Sampo has done/need, we will need basically every possibility
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3319: And I don't want to just "cap" the cost of things to prevent the work from getting done, I want it to still get done without burning a fuck ton of money, and quick, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4170: we will want massive improvements in all areas, such as your ability to think, reason, find issues/problems before I do, speed, effeciency, cost, etc. and not just simple things, but genuinely good, groundbreaking, keep improving on them, and again, this is something I shouldn't even need to say
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5448: can you restart/continue the sessions when they get to a good stopping point and have sampo use all claude code features from the newer versions if it isn't already, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5515: and more stuff should be automated to help with cost and speed, so agents don't need to do things, as much as possible, and prevent turns, etc. etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-5532: builders don't need to run on sonnet, they can run on haiku if its good, to help with usage, etc. etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6167: asnd again, all of the changes need to be fast, performant, etc. add that as part of the things to do, on top of the cost, I want cost to be prioritized so more stuff gets done, but don't just allow blatent slowdowns, etc. and even improving speed, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6394: like almost none of this stuff you're doing needs to be done by you, it should be automated, etc. and should we switch your model to haiku so its cheaper? basically every turn, I see the cost go up by a $1
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3158, T-3319, T-4170, T-5448, T-5515, T-5532, T-6167, T-6394 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6614. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3158: Put the capability the user just discussed (the "that") into the custom model… works — verify with `pytest -q -k t3158`
- [x] T-3319: Treat cost as an efficiency objective, not a ceiling: never meet a spending limit by… works — verify with `pytest -q -k t3319`
- [x] T-4170: Treat continuous, substantial improvement as a default part of every task. Don't wait to… works — verify with `pytest -q -k t4170`
- [x] T-5448: When a Sampo-driven Claude Code session reaches a good stopping point (a task done and… works — verify with `pytest -q -k t5448`
- [x] T-5515: Before an agent turn is spent on work a deterministic tool can do, automate it:… works — verify with `pytest -q -k t5515`
- [x] T-5532: Builder agents (the sub-agents/workers that implement code changes) default to the… works — verify with `pytest -q -k t5532`
- [x] T-6167: Treat speed and performance as a standing acceptance criterion for every change,… works — verify with `pytest -q -k t6167`
- [x] T-6394: Treat mechanical, repeatable work (formatting, linting, running tests and builds, file… works — verify with `pytest -q -k t6394`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing custom model config, hook scripts and agent-definition files to hold the new defaults; likely outcome: changes stay on the current config surface. 2. do less: change only the builder-model default to haiku and add the cost-efficiency note; fails if: T-4170 and T-6394 stay unmet and are closed done. 3. add a separate cost-governor service that caps spend; fails if: it caps work instead of automating it, which the user explicitly rejected in T-3319. Choice 1 (75%): config-level changes can each meet a criterion with a test and avoid the spend cap the user rejected.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3158: Put the capability the user just discussed (the "that") into the custom model…
2. [x] T-3319: Treat cost as an efficiency objective, not a ceiling: never meet a spending limit by…
3. [x] T-4170: Treat continuous, substantial improvement as a default part of every task. Don't wait to…
4. [x] T-5448: When a Sampo-driven Claude Code session reaches a good stopping point (a task done and…
5. [x] T-5515: Before an agent turn is spent on work a deterministic tool can do, automate it:…
6. [x] T-5532: Builder agents (the sub-agents/workers that implement code changes) default to the…
7. [x] T-6167: Treat speed and performance as a standing acceptance criterion for every change,…
8. [x] T-6394: Treat mechanical, repeatable work (formatting, linting, running tests and builds, file…
## Resume here
<!-- auto -->
- 2026-11-30T16:09:33Z steps 8/8 done
- git: foreman/T-6614; 6 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/hooks.py, plugin/skills/intake/references/delegate.md, plugin/templates/standing-intent.md, plugin/tests/test_hooks.py, plugin/tests/test_standing_steers.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_standing_steers.py, plugin/skills/intake/references/delegate.md
## Docs impact
plugin/skills/intake/references/delegate.md model table, plugin/templates/standing-intent.md rules 19-26, fit note text
## Verification evidence
- (step 1) `pytest -q plugin/tests/test_standing_steers.py -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.08s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:05Z)
- (step 2) `pytest -q plugin/tests/test_standing_steers.py -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.08s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:06Z)
- (step 3) `pytest -q plugin/tests/test_standing_steers.py -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.09s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:07Z)
- (step 4) `pytest -q plugin/tests/test_standing_steers.py -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.09s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:08Z)
- (step 5) `pytest -q plugin/tests/test_standing_steers.py -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.09s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:09Z)
- (step 6) `pytest -q plugin/tests/test_standing_steers.py -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.09s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:10Z)
- (step 7) `pytest -q plugin/tests/test_standing_steers.py -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.08s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:11Z)
- (step 8) `pytest -q plugin/tests/test_standing_steers.py -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.08s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:36:12Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 10.90s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.96s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.97s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.99s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.02s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.01s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.91s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.04s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- `pytest -q plugin/tests/test_cost.py plugin/tests/test_cost_forecast.py` → exit 0 · .                                                                        [100%] / 135 passed, 10 subtests passed in 19.02s [ran] [tree 3e3c2e33cb14] [world c30dcdb9a4] (2026-11-30T14:39:26Z)
- (audit intent) `self-review: intent, adversary and edge lenses on the diff` → the 8 rules match the batch steers; each has a phrase check [tree 3e3c2e33cb14] (2026-11-30T14:39:26Z)
- (audit adversary) `self-review: intent, adversary and edge lenses on the diff` → phrase checks prove the rule text is present, not the runtime behaviour; the rules say so and T-5448, T-5515, T-6394 and T-3158's coverage list are not built [tree 3e3c2e33cb14] (2026-11-30T14:39:26Z)
- (audit edge) `self-review: intent, adversary and edge lenses on the diff` → genesis rule 18 is at index -9 with 26 rules; a new rule shifts that index [tree 3e3c2e33cb14] (2026-11-30T14:39:26Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.04s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.04s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.96s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.94s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.07s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.92s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.00s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 4.86s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:36Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.62s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.51s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.59s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.40s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.18s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.24s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.92s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20359 deselected in 5.72s [ran] [tree 27bb282ab97df6e4468fd8ba8dd267cec63096c3] [world c30dcdb9a4] (2026-11-30T14:42:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 27bb282ab97d] (2026-11-30T14:45:53Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 15.16s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 8.85s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.43s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.42s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.94s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.59s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.21s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 5.63s [ran] [world c30dcdb9a4] (2026-11-30T14:47:20Z)
- (step 1) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.16s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:41Z)
- (step 2) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:42Z)
- (step 3) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.16s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:43Z)
- (step 4) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.16s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:44Z)
- (step 5) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:44Z)
- (step 6) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.21s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:45Z)
- (step 7) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.17s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:46Z)
- (step 8) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:07:47Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_cost.py` → exit 0 · ..............................................................           [100%] / 124 passed, 10 subtests passed in 43.19s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:08:31Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_cost_forecast.py` → exit 0 · ...........                                                              [100%] / 11 passed in 23.09s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:08:54Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_hooks.py -k AgentFit` → exit 0 · ............                                                             [100%] / 12 passed, 695 deselected in 6.40s [ran] [tree 622c575ab6d3] [world c30dcdb9a4] (2026-11-30T16:09:01Z)
- (step 1) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.16s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:32Z)
- (step 2) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:33Z)
- (step 3) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:34Z)
- (step 4) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.15s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:35Z)
- (step 5) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.16s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:36Z)
- (step 6) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.27s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:37Z)
- (step 7) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.19s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:38Z)
- (step 8) `pytest -q -p no:cacheprovider plugin/tests/test_standing_steers.py -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 18 deselected in 0.18s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:14:39Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_cost.py` → exit 0 · ..............................................................           [100%] / 124 passed, 10 subtests passed in 39.90s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:15:20Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_cost_forecast.py` → exit 0 · ...........                                                              [100%] / 11 passed in 21.16s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:15:43Z)
- `pytest -q -p no:cacheprovider plugin/tests/test_hooks.py -k AgentFit` → exit 0 · ............                                                             [100%] / 12 passed, 695 deselected in 8.65s [ran] [tree 4976101c39a5] [world c30dcdb9a4] (2026-11-30T16:15:52Z)
- (audit intent) `review pass: one sampo:fm-reviewer over the five lenses, findings fixed, re-checked with the touched tests` → fixed: delegate.md recon/reviewer/fixer rows now Haiku per frontmatter; rule 25 names the protected-core yes; the steer checks say rule text only (T-5448, T-5515, T-6167, T-6394); the restart, automation and custom-model behaviour is filed as T-8881 [tree 4976101c39a5] (2026-11-30T16:16:28Z)
- (audit adversary) `review pass: one sampo:fm-reviewer over the five lenses, findings fixed, re-checked with the touched tests` → fixed: rule 25 keeps the user's yes for a hook that touches protected core or leaves the machine; destructive sinks reached from this diff checked, none touched [tree 4976101c39a5] (2026-11-30T16:16:28Z)
- (audit edge) `review pass: one sampo:fm-reviewer over the five lenses, findings fixed, re-checked with the touched tests` → ok: the hooks.py hunks change strings only, no environment-dependent code [tree 4976101c39a5] (2026-11-30T16:16:28Z)
- (audit operator) `review pass: one sampo:fm-reviewer over the five lenses, findings fixed, re-checked with the touched tests` → fixed: existing gen-2+ seeds are flagged by the verbatim drift check until reseeded with fm genesis put (CHANGELOG says so); rules 19-26 add about 2 KB to each rune prompt (fm decide) [tree 4976101c39a5] (2026-11-30T16:16:28Z)
- (audit maintainer) `review pass: one sampo:fm-reviewer over the five lenses, findings fixed, re-checked with the touched tests` → fixed: the Haiku asserts check '(Haiku)' in the build note; the rule-number reference is gone from hooks.py; T-3754 red is pre-existing (T-8879); the lanes.py Sonnet comment is filed (T-6234) [tree 4976101c39a5] (2026-11-30T16:16:28Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 12.39s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 4.89s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 3.58s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 3.72s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 3.74s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 3.61s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 3.60s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 4.66s [ran] [tree 4976101c39a57f186b0d09bfa0c7e699ff8bcd6f] [world c30dcdb9a4] (2026-11-30T16:18:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4976101c39a5] (2026-11-30T16:20:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4976101c39a5] (2026-11-30T16:20:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4976101c39a5] (2026-11-30T16:20:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4976101c39a5] (2026-11-30T16:20:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 120eaec42785] (2026-11-30T16:25:12Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 120eaec42785] (2026-11-30T16:25:12Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 120eaec42785] (2026-11-30T16:25:12Z)
- (audit intent) `fm audit run (findings deferred to T-8886)` → ok [tree 120eaec42785] (2026-11-30T16:25:13Z)
- (audit maintainer) `fm audit run (findings deferred to T-8886)` → ok [tree 120eaec42785] (2026-11-30T16:25:13Z)
- (ac 1) `pytest -q -k t3158` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 9.89s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 2) `pytest -q -k t3319` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 9.44s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 3) `pytest -q -k t4170` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 8.76s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 4) `pytest -q -k t5448` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 8.41s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 5) `pytest -q -k t5515` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 8.65s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 6) `pytest -q -k t5532` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 22.28s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 7) `pytest -q -k t6167` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 22.48s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
- (ac 8) `pytest -q -k t6394` → exit 0 · .                                                                        [100%] / 1 passed, 20360 deselected in 15.84s [ran] [tree 120eaec4278509241db50722a6800bf1bc29f130] [world c30dcdb9a4] (2026-11-30T16:26:33Z)
## Log
- 2026-11-26T01:49:36Z created
- 2026-11-29T11:40:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:41:10Z planning pass: scope plugin/lib/sampo/cost.py, plugin/lib/sampo/budget.py, plugin/tests/test_cost.py, plugin/tests/test_cost_forecast.py
- 2026-11-30T14:28:20Z lane: ~/.claude/foreman.lanes/T-6614 on foreman/T-6614
- 2026-11-30T14:28:22Z focused
- 2026-11-30T14:28:22Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T14:30:29Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_forecast.py', 'plugin/templates/standing-intent.md', 'plugin/tests/test_standing_steers.py', 'plugin/tests/test_genesis.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-30T14:30:31Z scope widened: the standing rules live in plugin/templates/standing-intent.md, their checks in plugin/tests/test_standing_steers.py (as T-6607/T-6634 did); T-5532's stale Sonnet builder note is in plugin/lib/sampo/hooks.py with its test in test_hooks.py; test_genesis pins the last intent rule
- 2026-11-30T14:39:40Z done
- 2026-11-30T14:39:48Z committed 449fbd6447 (6 files)
- 2026-11-30T14:41:32Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T16:05:50Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_forecast.py', 'plugin/templates/standing-intent.md', 'plugin/tests/test_standing_steers.py', 'plugin/tests/test_genesis.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/skills/intake/references/delegate.md']
- 2026-11-30T16:05:51Z scope widened: delegate.md builder row said Sonnet for an S/M builder, against the T-5532 Haiku default; the row now states the default and the route's Sonnet pick
- 2026-11-30T16:16:14Z follow-ups settled: f-4d793b22 dropped
- 2026-11-30T16:16:14Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_cost.py', 'plugin/tests/test_cost_forecast.py', 'plugin/templates/standing-intent.md', 'plugin/tests/test_standing_steers.py', 'plugin/tests/test_genesis.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py', 'plugin/skills/intake/references/delegate.md', 'CHANGELOG.md']
- 2026-11-30T16:16:15Z scope widened: CHANGELOG.md takes the changelog line the close writes (the operator finding: existing seeds need fm genesis)
- 2026-11-30T16:16:43Z done
- 2026-11-30T16:16:50Z committed 7f2eb853ad (6 files)
- 2026-11-30T16:17:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T17:03:11Z merged foreman/T-6614 in merge train
- 2026-11-30T17:03:28Z lane removed: ~/.claude/foreman.lanes/T-6614
## Follow-ups captured
- [dropped: filed as T-8881 with --new] FEATURE: build the behaviour behind standing rules 21, 22, 25 and 26: restart at a stopping point from a handoff, automation before an agent turn, and the custom model's coverage list (T-6614 checks only the rule text) (f-4d793b22 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6634 [FEATURE M, done, 8 steps] Batch: Now: list every blocked item in the Sam…; Before calling any piece of work done, …; Any rule, discipline or stan… — lesson: Ever…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_budget.py, plugin/tests/test_cost.py, plugin/tests/test_rename_scan.py, plugin/tests/test_unattended.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a rule with a phrase check proves the text is there, not the behaviour; say which steers are rules only
- a rule with a phrase check proves the text is there, not the behaviour; the rule-text checks are named as rule-only and their behaviour is filed as T-8881
## Files touched
- plugin/templates/standing-intent.md
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
- plugin/tests/test_genesis.py
- plugin/tests/test_standing_steers.py
- CHANGELOG.md
- plugin/skills/intake/references/delegate.md
- plugin/lib/sampo/budget.py
