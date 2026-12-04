---
id: T-1390
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/lib.py, plugin/tests/test_code_skills.py, docs/map/ops-4.md, plugin/lib/sampo/plugins.py]
depends_on: [T-2742]
source: user
created: 2026-10-21T17:28:43Z
updated: 2026-11-16T08:37:50Z
builder_model: haiku
base: c8befc40ecb46f5017698fea96376bfa3a8883fe
base_tree: 2a19cd72bb8a104b00b36aea25194270d570b8d9
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-16T01:29:22Z
plan0_scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/lib.py, plugin/tests/test_code_skills.py]
builder_returned: 2026-11-16T02:56:08Z
lane_stop: merged 2026-11-16T04:36:15Z
verified: strong
unproven: [docs]
lane_verified: f0b0f339658a6edaddd66740ac751f44f43157af
---
# Agent Skills for any fm code runner: listed in the plan, loaded on demand, scripts through the guard
## Raw request
> FEATURE: Agent Skills in fm code for any runner: skill names and descriptions in the planner prompt, a skill action loads one SKILL.md body (references on demand), scripts/ run only through the guard, a per-model token budget (S3, A16 A1 B3)
> CONTEXT: round 2 of the fm/fm code brainstorm (T-1382): research/brainstorm-fm-anthropic-catalogue.md, grounding with file:line in research/brainstorm-fm-anthropic-half-a.md (A*) and half-b.md (B*)
> DONE-WHEN: a fake non-Claude model that calls the skill action receives the body and the journal records it; an unknown name returns an error; a skill script with a planted curl is refused by the guard
## Interpretation
Reading 1: fm code (plugin/lib/sampo/smith.py; plugin/lib/fmcode.py is only an import shim since T-2742) gives every runner Agent Skills' progressive disclosure: the system prompt lists skill name plus description within a per-model token budget, a new slot action skill loads one SKILL.md body fenced as data and journaled, a ref loads one file under the skill's folder, and a skill's scripts only ever run through the existing run action so the guard judges them. Reading 2 (ruled out): extending skill_offer (T-1397), which names one indexed skill in one line and loads nothing, because the request is on-demand loading for the model itself.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fake non-Claude model that calls the skill action gets the body inside the data envelope and the journal records the load; an unknown name returns an error naming near matches — verify with `python3 plugin/tests/run.py test_code_skills`
- [x] a skill script with a planted curl run through the run action is refused by the guard; a ref outside the skill folder is refused — verify with `python3 plugin/tests/run.py test_code_skills`
- [x] the listing stays within the model's skill budget and leaves out ideas-only and source-available bodies — verify with `python3 plugin/tests/run.py test_code_skills`
## Non-goals
No installing or enabling skills, no direct script execution, no change to skill_offer's one-line offer or to the Claude-native skill path.
## Approach (options → choice → why)
1) do less: widen skill_offer to name three skills in the prompt. fails if: the model still cannot read a body, so a non-Claude runner never gets the skill's instructions. likely outcome: a hint, not a skill. 2) use what exists: lib.plugin_skills() and lib.source_skills() (name, description, path, class) as the listing source, Run.fence (T-1394 envelope) for the body, the card action (Run.card ~1136, its name in the action dispatch ~925, its prompt note cards_note ~1111 and TEXT_ACTIONS ~289 for models without native tools) as the pattern for a skill action, the journal emit/log the card action uses for the load record, run_cmd for scripts. fails if: a listing at 5% of a small model's context is under one skill line, then the listing is empty with a note and skill still loads by exact name. 3) full: also install skills into the run's repo and run scripts directly. fails if: scripts bypass the guard, which the request forbids. Choice 2 (85%): every piece exists and the card action is the same shape; Reading 2 ruled out because skill_offer loads nothing.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-3.md, plugin/tests/test_smith_small.py, plugin/tests/test_code.py, plugin/tests/test_smith_survey.py, plugin/lib/sampo/cli.py; past FIXes T-3016, T-3974, T-4284, T-4358, T-4363.
## Execution prompt
Files: plugin/lib/sampo/smith.py (action dispatch ~925, card ~1136, cards_note ~1111, phase system prompt ~1326, TEXT_ACTIONS ~289, native tool schema ~247, fence ~695), plugin/lib/sampo/lib.py (plugin_skills ~537, source_skills ~889, class values: ideas-only and source-available are never loaded), new plugin/tests/test_code_skills.py (copy the CodeCase, call, journal_text helpers from test_smith_cards.py / test_code.py). Write the three failing tests first. Skill bodies and refs are third-party text: fence them, confine refs by realpath inside the skill folder, regular file, size cap. A script is never run by the skill action: tell the model to use run, so the guard sees the command.
## Steps
1. [x] failing tests in plugin/tests/test_code_skills.py (load and unknown name, scripts and refs confined, budget and classes), copying the helpers of test_smith_cards.py
2. [x] smith.py: skills_note(profile) lists name and description from lib.plugin_skills and open-class lib.source_skills within about 5% of profile context; added to the phase system prompt next to cards_note
3. [x] smith.py: skill action in the dispatch (and TEXT_ACTIONS and the tool schema): body via self.fence, ref confined under the skill folder, near-name error, journal record of the load
4. [x] scripts: the action text tells the model to use run for a skill script; test it with a planted curl; run test_code_skills, test_smith_cards and test_code
## Resume here
<!-- auto -->
- 2026-11-16T02:28:56Z step 1/4: failing tests in plugin/tests/test_code_skills.py (load and unknown name, scripts and refs confined, budget and classes), copying the helpers of test_smith_cards.py
- git: worktree-agent-abb69a4343d7204b0; 0 uncommitted
- touched since last checkpoint: .fm-scratch/probe.json, .fm-scratch/probe2.json, .fm-scratch/fetch.sh, plugin/tests/test_code_skills.py, docs/map/ops-4.md
## Docs impact
docs/map/ops-4.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_code_skills -k Listing` → ✗ exit 1 · Ran 7 tests in 5.1s (1 jobs, 8 at a time; slowest: Listing 0s; cpu 3.6 s) / FAILED (1 classes: test_code_skills.Listing) [ran] [tree dbd0700e6b3a] [world c30dcdb9a4] (2026-11-16T01:34:20Z)
- (step 2) `python3 plugin/tests/run.py test_code_skills -k Listing` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 8 at a time; slowest: Listing 1s; cpu 1.1 s) / OK [ran] [tree e242c426fb0c] [world c30dcdb9a4] (2026-11-16T01:43:17Z)
- (step 3) `python3 plugin/tests/run.py test_code_skills -k Load -k Confined` → exit 0 · Ran 13 tests in 11.0s (8 jobs, 8 at a time; slowest: Load.test_with_none_installed_nothing_is_offered 3s, Load.test_the_json_action_path_teaches_and_loads_a_skill 2s, Load.test_a_fake_model_that_calls_skill_gets_the_body_in_the_envelope_and_the_journal_records_it 2s; cpu 9.0 s; waited 9 s of 11 s wall for a slot (77%), 43 s summed over jobs) / OK [ran] [tree e242c426fb0c] [world c30dcdb9a4] (2026-11-16T01:43:32Z)
- (step 4) `python3 plugin/tests/run.py test_code_skills` → exit 0 · Ran 23 tests in 19.2s (10 jobs, 8 at a time; slowest: Load.test_a_fake_model_that_calls_skill_gets_the_body_in_the_envelope_and_the_journal_records_it 3s, Load.test_an_unknown_name_in_a_run_is_journaled_as_an_error_not_a_load 3s, Load.test_with_none_installed_nothing_is_offered 3s; cpu 16.3 s; waited 16 s of 19 s wall for a slot (85%), 58 s summed over jobs) / OK [ran] [tree e242c426fb0c] [world c30dcdb9a4] (2026-11-16T01:43:54Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_code_skills` → exit 0 · Ran 4 tests in 3.8s (1 jobs, 8 at a time; slowest: Scripts 2s; cpu 3.5 s); 29 more green in the cache / OK [ran] [tree ddf2cfbfc6b6] [world c30dcdb9a4] (2026-11-16T02:34:31Z)
- `python3 plugin/tests/run.py test_code_skills` → ✗ exit 1 · Ran 33 tests in 25.2s (11 jobs, 8 at a time; slowest: Scripts 2s, Load.test_an_unknown_name_in_a_run_is_journaled_as_an_error_not_a_load 2s, Load.test … t 2s; cpu 17.8 s; waited 15 s of 25 s wall for a slot (61%), 86 s summed over jobs) / FAILED (9 classes: test_code_skills.Scripts, test_code_skills.Load.test_a_fake_model_that_calls_skill_gets_the_body_in_the_envelope_and_the_journal_records_it, test_code_skills.Load.test_an_unknown_name_in_a_run_is_journaled_as_an_error_not_a_load, test_code_skills.Load.test_the_json_action_path_teaches_and_loads_a_skill, test_code_skills.ThirdParty, +4 more) (start tree + this task's tests) [ran] [tree c29db23aa8b5] [world c30dcdb9a4] (2026-11-16T04:42:04Z)
- `python3 plugin/tests/run.py test_code_skills` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 2.4 s); 33 more green in the cache / OK [ran] [tree c29db23aa8b5] [world c30dcdb9a4] (2026-11-16T04:42:04Z)
- (ac 1) `python3 plugin/tests/run.py test_code_skills` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T04:42:04Z [ran] [tree c29db23aa8b5] [world c30dcdb9a4] (2026-11-16T04:42:12Z)
- (ac 2) `python3 plugin/tests/run.py test_code_skills` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T04:42:04Z [ran] [tree c29db23aa8b5] [world c30dcdb9a4] (2026-11-16T04:42:12Z)
- (ac 3) `python3 plugin/tests/run.py test_code_skills` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T04:42:04Z [ran] [tree c29db23aa8b5] [world c30dcdb9a4] (2026-11-16T04:42:12Z)
- (audit intent) `self: one reviewer over two passes (research T-1390-review) and the builder's rounds: the curl test said more than it proved, plugin skill folders were not confined, a project's settings could enable a plugin's skills into the prompt, plugin descriptions were unscreened; all fixed and re-read by the reviewer (ok), last LOW fixed after; train 1115n's gate passed with it merged` → sampo code lists the user's Agent Skills to a local model within a token budget and loads one skill's text and references on request, as fenced data [tree c29db23aa8b5] (2026-11-16T04:42:12Z)
- (audit adversary) `self: one reviewer over two passes (research T-1390-review) and the builder's rounds: the curl test said more than it proved, plugin skill folders were not confined, a project's settings could enable a plugin's skills into the prompt, plugin descriptions were unscreened; all fixed and re-read by the reviewer (ok), last LOW fixed after; train 1115n's gate passed with it merged` → a skill's folder is confined by realpath (plugins to their plugin path), refs outside it and credential files are refused by the guard's own check, plugin skills come only from plugins the user enabled in their own settings, descriptions pass the same screening as sources, and no third-party script path is offered to run until the script-file gap (T-4774) is closed [tree c29db23aa8b5] (2026-11-16T04:42:12Z)
- (audit edge) `self: one reviewer over two passes (research T-1390-review) and the builder's rounds: the curl test said more than it proved, plugin skill folders were not confined, a project's settings could enable a plugin's skills into the prompt, plugin descriptions were unscreened; all fixed and re-read by the reviewer (ok), last LOW fixed after; train 1115n's gate passed with it merged` → long names are capped and skipped, not hiding the rest; a body with one huge line is cut, not emptied; file names are made plain and counted in the cap [tree c29db23aa8b5] (2026-11-16T04:42:12Z)
- (audit operator) `self: one reviewer over two passes (research T-1390-review) and the builder's rounds: the curl test said more than it proved, plugin skill folders were not confined, a project's settings could enable a plugin's skills into the prompt, plugin descriptions were unscreened; all fixed and re-read by the reviewer (ok), last LOW fixed after; train 1115n's gate passed with it merged` → the listing is on by default and capped at min(ctx/20, 2000) tokens; the journal records only the skill name and ref [tree c29db23aa8b5] (2026-11-16T04:42:12Z)
- (audit maintainer) `self: one reviewer over two passes (research T-1390-review) and the builder's rounds: the curl test said more than it proved, plugin skill folders were not confined, a project's settings could enable a plugin's skills into the prompt, plugin descriptions were unscreened; all fixed and re-read by the reviewer (ok), last LOW fixed after; train 1115n's gate passed with it merged` → skill starts no process; installed() keeps its merged view for every other caller [tree c29db23aa8b5] (2026-11-16T04:42:12Z)
## Log
- 2026-10-21T17:28:43Z created
- 2026-10-22T16:40:12Z planned from capture
- 2026-10-22T16:40:15Z blocked: waits for T-1401's lane (fmcode.py)
- 2026-11-03T00:36:17Z unblocked: their named blockers (T-1214, T-1316, T-1401) closed weeks ago; the blocked-pile line found them (T-2683)
- 2026-11-03T00:46:39Z set depends_on=['T-1476']
- 2026-11-03T01:00:24Z set depends_on=['T-2742']
- 2026-11-08T18:38:47Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/lib.py', 'plugin/tests/test_code_skills.py']
- 2026-11-08T18:38:50Z criterion 1 verify: `cd plugin/tests && python3 -m unittest test_code_skills.Skills.test_load_and_unknown` → `python3 plugin/tests/run.py test_code_skills`
- 2026-11-08T18:38:50Z criterion 1 text: a fake non-Claude model that calls the skill action gets the body inside the envelope and the journal records the load; an unknown name returns an error naming near matches → a fake non-Claude model that calls the skill action gets the body inside the data envelope and the journal records the load; an unknown name returns an error naming near matches
- 2026-11-08T18:38:51Z criterion 2 verify: `cd plugin/tests && python3 -m unittest test_code_skills.Skills.test_scripts_and_refs_confined` → `python3 plugin/tests/run.py test_code_skills`
- 2026-11-08T18:38:51Z criterion 2 text: a skill script with a planted curl is refused by the guard when a step runs it; a ref outside the skill folder is refused → a skill script with a planted curl run through the run action is refused by the guard; a ref outside the skill folder is refused
- 2026-11-08T18:38:52Z criterion 3 verify: `cd plugin/tests && python3 -m unittest test_code_skills.Skills.test_budget_and_classes` → `python3 plugin/tests/run.py test_code_skills`
- 2026-11-08T18:38:53Z step 1 text: failing tests → failing tests in plugin/tests/test_code_skills.py (load and unknown name, scripts and refs confined, budget and classes), copying the helpers of test_smith_cards.py
- 2026-11-08T18:38:53Z step 2 text: listing with budget → smith.py: skills_note(profile) lists name and description from lib.plugin_skills and open-class lib.source_skills within about 5% of profile context; added to the phase system prompt next to cards_note
- 2026-11-08T18:38:53Z step 3 text: skill action: body and refs, fenced, journaled → smith.py: skill action in the dispatch (and TEXT_ACTIONS and the tool schema): body via self.fence, ref confined under the skill folder, near-name error, journal record of the load
- 2026-11-08T18:38:53Z step 4 text: scripts only via the guarded command path → scripts: the action text tells the model to use run for a skill script; test it with a planted curl; run test_code_skills, test_smith_cards and test_code
- 2026-11-16T01:29:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-1390.builder.md
- 2026-11-16T01:29:22Z focused
- 2026-11-16T01:29:22Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-16T01:43:05Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/lib.py', 'plugin/tests/test_code_skills.py', 'docs/map/ops-4.md']
- 2026-11-16T02:00:37Z close fields from the sampo:fm-builder's report: changelog, title, numbers, docs
- 2026-11-16T02:29:31Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/lib.py', 'plugin/tests/test_code_skills.py', 'docs/map/ops-4.md', 'plugin/lib/sampo/plugins.py']
- 2026-11-16T02:35:19Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-16T04:36:15Z merged worktree-agent-abb69a4343d7204b0 in merge train
- 2026-11-16T04:42:29Z done
- 2026-11-16T04:47:14Z verified: the full suite is green on aafb5caa1, which contains f0b0f3396
- 2026-11-16T08:37:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abb69a4343d7204b0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-1397 [FEATURE M, done, 1 steps] Intake offer: fm code prints one line when an indexed skill matches the request (name, lic — lesson: Stack cards name tools (cargo) mor…
- research brainstorm-fm-anthropic-half-b: Reading used.** I took all 250 bullets of rounds 1 to 4 in lenses 01, 02, 03, 08 and 09. Four titles occur twice (themes, ETA, g…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-10-21): plugin/lib/sampo/lib.py, plugin/lib/sampo/smith.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: `fm code` gives any model Agent Skills: the prompt lists enabled-plugin and open-licence skills within a per-model budget, the `skill` action loads one fenced body or one confined ref and journals it, and scripts run only through the guard (T-1390).
TITLE: fm code Agent Skills for any runner (T-1390)
NUMBERS: none: a feature, not a measured change
DOCS: docs/map/ops-4.md
## Measurements
none: a behaviour and safety change; 33 tests in test_code_skills, 820 in the callers' modules
## Lessons
- text a model reads from a third party is confined, enabled only by the user's own settings, screened and bounded before the model sees it; a test must say what it proves (the curl test passed because of an rm)
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_code_skills.py (load and unknown name, scripts and refs confined…
## Files touched
- plugin/tests/test_code_skills.py
- plugin/lib/sampo/smith.py
- .fm-scratch/fetch.sh
- .fm-scratch/probe.json
- .fm-scratch/probe2.json
- docs/map/ops-4.md
- plugin/lib/sampo/plugins.py
- plugin/lib/sampo/lib.py
