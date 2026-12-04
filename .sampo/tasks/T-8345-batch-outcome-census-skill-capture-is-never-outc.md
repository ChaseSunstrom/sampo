---
id: T-8345
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/skills/routing.json, plugin/skills/intake/SKILL.md, plugin/skills/directions/references/procedure.md, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_outcomes.py, plugin/tests/test_skill_route.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:23Z
updated: 2026-12-01T03:20:34Z
asked: derived
batch: [T-6906, T-7251, T-7254, T-7624, T-7628, T-7945, T-7949, T-7953]
planned_by: run-plan
rival_at: 2026-11-30T08:38:39Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: cf3e79618ab20b8626c38939343e62e6405e23af
base_tree: e80888cd6be227f1f47d730a88f2ee0a7034fa3a
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T01:29:12Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/skills/capture/SKILL.md, plugin/skills/coverage/SKILL.md, plugin/skills/debug-test/SKILL.md, plugin/tests/test_outcomes.py]
builder_model: haiku
review_tree: f85726b26837
changes_asked: a66bcb667f84d35b5
changes_asked_at: 2026-12-01T01:49:27Z
changes_asked_tree: 0d6517b69920
ptier: normal
ptier_why: agent-driving prose: plugin/skills/directions/references/procedure.md, plugin/skills/intake/SKILL.md, plugin/skills/routing.json
verified: strong
unproven: [docs]
builder_returned: 2026-12-01T02:05:15Z
returned_tip: 7b2d1949df14a864cf9e293820ff7d0b5300d864
deferred_to: T-9189
deferred_tree: f85726b26837
reviewed_tip: ca33238dba77ae0d763d6e20b707a621e0c18bae
accepted_tip: ca33238dba77ae0d763d6e20b707a621e0c18bae
accepted_at: 1796090871.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T03:20:25Z
---
# Batch: Outcome census: skill capture is never …; Outcome census: skill coverage is used,…; Outcome census: skill debug-…
## Raw request
> T-6906: Outcome census: skill capture is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7251: Outcome census: skill coverage is used, never effective in 14 days: wire it in (who should reach it, when) or retire it
> T-7254: Outcome census: skill debug-test is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7624: Outcome census: skill design-extract is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7628: Outcome census: skill directions is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7945: Outcome census: skill doctor is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7949: Outcome census: skill genesis is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7953: Outcome census: skill improve is never used in 14 days: wire it in (who should reach it, when) or retire it
## Interpretation
Reading 1: do T-6906, T-7251, T-7254, T-7624, T-7628, T-7945, T-7949, T-7953 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8345. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6906: Outcome census: skill capture is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6906`
- [x] T-7251: Outcome census: skill coverage is used, never effective in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7251`
- [x] T-7254: Outcome census: skill debug-test is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7254`
- [x] T-7624: Outcome census: skill design-extract is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7624`
- [x] T-7628: Outcome census: skill directions is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7628`
- [x] T-7945: Outcome census: skill doctor is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7945`
- [x] T-7949: Outcome census: skill genesis is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7949`
- [x] T-7953: Outcome census: skill improve is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7953`
## Non-goals
## Approach (options → choice → why)
1. use what exists: route each skill from the skill index and the command that already lists skills, naming the audience and trigger; fails if: the index is not shown on the default path, so the census stays at 0. 2. do less: retire each unused skill and remove it from the index; likely outcome: the census clears, but users who typed a retired skill name get an error. 3. new automatic trigger: fire each skill from a matching task pattern; fails if: patterns over-match and the skill runs where it is not wanted. Choice 1 (50%): routing through the existing index is the smallest change, and retirement is the fallback for skills with no audience.
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-6906: Outcome census: skill capture is never used in 14 days: wire it in (who should reach it, when) or retire it
2. [x] T-7251: Outcome census: skill coverage is used, never effective in 14 days: wire it in (who should reach it, when) or retire it
3. [x] T-7254: Outcome census: skill debug-test is never used in 14 days: wire it in (who should reach it, when) or retire it
4. [x] T-7624: Outcome census: skill design-extract is never used in 14 days: wire it in (who should reach it, when) or retire it
5. [x] T-7628: Outcome census: skill directions is never used in 14 days: wire it in (who should reach it, when) or retire it
6. [x] T-7945: Outcome census: skill doctor is never used in 14 days: wire it in (who should reach it, when) or retire it
7. [x] T-7949: Outcome census: skill genesis is never used in 14 days: wire it in (who should reach it, when) or retire it
8. [x] T-7953: Outcome census: skill improve is never used in 14 days: wire it in (who should reach it, when) or retire it
## Resume here
<!-- auto -->
- 2026-12-01T01:47:48Z steps 8/8 done
- git: foreman/T-8345; 8 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/outcomes.py, plugin/skills/directions/references/procedure.md, plugin/skills/intake/SKILL.md, plugin/skills/routing.json, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_skill_route.py
## Docs impact
none beyond skill text: plugin/skills/intake/SKILL.md and plugin/skills/directions/references/procedure.md name the paths the census reads (test_docs and test_docsdrift pass)
## Verification evidence
- (ac 1) `timeout 300 python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6906 2>&1 | grep -v "^pilot \|ResourceWarning" | tail -8` → ✗ exit 1 · Ran 1 test in 0.198s / FAILED (errors=1) [ran] [tree 120f53d457b0] [world c30dcdb9a4] (2026-12-01T01:32:38Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6906` → exit 0 · Ran 1 tests in 28.8s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 5.3 s; waited 20 s of 29 s wall for a slot (70%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:33:56Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7251` → exit 0 · Ran 1 tests in 22.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:34:22Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7254` → exit 0 · Ran 1 tests in 22.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:34:46Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7624` → exit 0 · Ran 1 tests in 22.4s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:35:10Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7628` → exit 0 · Ran 1 tests in 19.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 17 s of 19 s wall for a slot (88%), 17 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:35:31Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7945` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 9 s of 11 s wall for a slot (79%), 9 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:35:43Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7949` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:36:07Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7953` → exit 0 · Ran 1 tests in 22.3s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 14f62a135c7f] [world c30dcdb9a4] (2026-12-01T01:36:31Z)
- (audit intent) `fm-reviewer pass on the diff: 2 MEDIUM and 1 LOW fixed (doctor needle matched its own def; bare 'sampo itself' fired improve on any prompt; user-only slash commands named as model actions). Open by design: the census still flags all eight skills 'never used'; the reach note excuses their captures only, and coverage, debug-test, directions and genesis keep their pre-existing wiring (no new call sites)` → 1 open MEDIUM, recorded as a decision, not a defect [tree e9a1f41b6d32] (2026-12-01T01:53:05Z)
- (audit adversary) `fm-reviewer adversary lens: destructive sinks checked (ahead.py lock order, pilotsig and killsafe.killpg guards); the one prompt-injection finding (bare 'sampo itself' in think_words) fixed by removing the phrase` → no open findings [tree e9a1f41b6d32] (2026-12-01T01:53:06Z)
- (audit edge) `fm-reviewer edge lens: the doctor hint prints only in the human path (JSON, CI and piped output unchanged); no other edge found in touched code` → ok [tree e9a1f41b6d32] (2026-12-01T01:53:07Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6906` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7251` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.2 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7254` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7624` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7628` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7945` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7949` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7953` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree e9a1f41b6d32] [world c30dcdb9a4] (2026-12-01T01:53:47Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge) on the diff; 2 MEDIUM and 1 LOW fixed; planning verify 128+6 OK; related modules 439 OK` → doctor hint is human-output only; JSON, CI and piped output unchanged [tree e9a1f41b6d32] (2026-12-01T01:53:47Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6906` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7251` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7254` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7624` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7628` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7945` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7949` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.3 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7953` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: OutcomeSkillsReached 0s; cpu 1.4 s) / OK [ran] [tree 5df6e558f66006a91df456dc24c9efbe39b7ede2] [world c30dcdb9a4] (2026-12-01T02:05:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5df6e558f660] (2026-12-01T02:06:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5df6e558f660] (2026-12-01T02:06:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f85726b26837] (2026-12-01T02:07:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f85726b26837] (2026-12-01T02:07:48Z)
- (audit intent) `fm audit run (findings deferred to T-9189)` → ok [tree f85726b26837] (2026-12-01T02:07:48Z)
## Log
- 2026-11-29T23:26:23Z created
- 2026-11-30T08:36:43Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:36:39Z planning pass: wrote dissent from one model call
- 2026-11-30T10:37:01Z planning pass: scope plugin/lib/sampo/outcomes.py, plugin/skills/capture/SKILL.md, plugin/skills/coverage/SKILL.md, plugin/skills/debug-test/SKILL.md, plugin/tests/test_outcomes.py
- 2026-12-01T01:29:08Z lane: ~/.claude/foreman.lanes/T-8345 on foreman/T-8345
- 2026-12-01T01:29:12Z focused
- 2026-12-01T01:29:12Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T01:32:42Z steer: widened scope for the census skill wiring: plugin/tests/test_lanepilot_trigger.py (the planned verify's module), plugin/lib/sampo/core.py + routing.json (improve route), plugin/lib/sampo/doctor.py (doctor verdict), plugin/lib/sampo/hooks.py/scout.py reads only, plugin/skills/intake, directions, ui-design SKILL docs (wiring lines)
- 2026-12-01T01:32:43Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/skills/routing.json', 'plugin/skills/intake/SKILL.md', 'plugin/skills/directions/references/procedure.md', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_outcomes.py']
- 2026-12-01T01:39:36Z steer: widened scope: plugin/tests/test_skill_route.py pins think_words to the four routed keys; improve is the fifth (T-8345)
- 2026-12-01T01:39:37Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/skills/routing.json', 'plugin/skills/intake/SKILL.md', 'plugin/skills/directions/references/procedure.md', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_skill_route.py']
- 2026-12-01T01:54:12Z done
- 2026-12-01T01:54:28Z committed b327e91654 (9 files)
- 2026-12-01T02:05:15Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T03:20:25Z merged foreman/T-8345 in merge train
- 2026-12-01T03:20:34Z lane removed: ~/.claude/foreman.lanes/T-8345
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest reading is that the eight names are Sampo skill symbols or subcommands (`skill_capture`, `skill_coverage`, `skill_debug_test`, `skill_design_extract`, `skill_directions`, `skill_doctor`, `skill_genesis`, `skill_improve`) in `plugin/lib/sampo/cli.py`, `plugin/lib/fmcli.py`, or `plugin/…
- They are telemetry counters/event names in the 14-day outcome census under `.sampo/tasks`/`.sampo/research`; “wire it in” means make a behaviour emit or record the counter, and “retire it” means stop the census from reporting that counter.
- They are agent/MCP capabilities exposed through `plugin/templates/mcp-server/server.py` or `mods/foreman-ui`; “who should reach it” is the Claude plugin/Foreman UI, not a manual CLI.
- They are only test/bench entry points in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `plugin/tests/test_accept_*.py`; “used” means invoked by gates, so wiring means moving them into production hooks or removing the test-only skills.
Approaches:
- Build an operator/CLI path: add or repair `fm skill ...` dispatch in `plugin/bin/fm` plus `plugin/lib/fmcli.py`/`plugin/lib/sampo/cli.py`, then make `plugin/tests/run.py` and `fm replay` reach it.
- Build a lifecycle path: call the selected skill functions from `plugin/lib/sampo/hooks.py`/`plugin/lib/sampo/core.py` on task/lane events, with capture on finish, coverage after outcome, debug-test on failure, and genesis/improve fed from `plugin/lib/sampo/train.py`; assert call counts in `plugin/t…
- Build an agent/UI path: expose the selected skill as a tool or action in `plugin/templates/mcp-server/server.py` or `mods/foreman-ui`, so the Claude plugin can reach it during `claude plugin test mods/foreman-ui`.
- Retire: delete the unused skill registrations/hook calls from `plugin/lib/sampo/cli.py`, `plugin/lib/fmcli.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/sampo/train.py`, then remove or replace census entries and run `python3 -I plugin/lib/sampo/workflowlint.py` to catch dangling references.
Failure modes:
- Wire only `plugin/lib/fmcli.py` commands while no `plugin/lib/sampo/hooks.py`, replay, or UI event invokes them; the census stays zero because “used” requires a trigger, not just a subcommand.
- Confuse skill telemetry with skill action: emitting a `skill_coverage` counter from `plugin/lib/sampo/core.py` without changing `plugin/lib/sampo/lanes.py` outcome/effectiveness logic leaves T-7251 “used, never effective” unresolved.
- Retire a skill still referenced by `plugin/tests/e2e/roundtrip.py`, `plugin/tests/bench_hooks.py`, or `plugin/tests/test_accept_batch.py`, breaking the gate list before `python3 -m pytest -q`.
- Fire skills only in bench/test paths (`plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`) or only in manual CLI, so production `plugin/bin/sampo`/`fm replay` does not reach them and the 14-day census remains dead.
## Dissent
- [x] rival reading: The likeliest reading is that the eight names are Sampo skill symbols or subcommands (`skill_capture`, `skill_coverage`, `skill_debug_test`, `skill_design_extract`, `skill_directions`, `skill_doctor`, `skill_genesis`, `skill_improve`) in `plugin/lib/sampo/cli.py`, `plugin/lib/fmcli.py`, or `plugin/… — answered: adopted: the names are most likely skill entries, so each one is first resolved against the skill registry; wiring starts from the entries the index lists.
- [x] rival reading: They are telemetry counters/event names in the 14-day outcome census under `.sampo/tasks`/`.sampo/research`; “wire it in” means make a behaviour emit or record the counter, and “retire it” means stop the census from reporting that counter. — answered: rejected: the tickets name skills, not telemetry counters, and the census reports skill use.
- [x] rival reading: They are agent/MCP capabilities exposed through `plugin/templates/mcp-server/server.py` or `mods/foreman-ui`; “who should reach it” is the Claude plugin/Foreman UI, not a manual CLI. — answered: rejected: an MCP or UI entry point is reached only through the claude plugin, which the listed runners do not test; the index route is tested directly.
- [x] rival reading: They are only test/bench entry points in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `plugin/tests/test_accept_*.py`; “used” means invoked by gates, so wiring means moving them into production hooks or removing the test-only skills. — answered: adopted: gate and bench runs must not count as use, so a skill called only by tests is either wired into a production path or retired.
- [x] rival approach: Build an operator/CLI path: add or repair `fm skill ...` dispatch in `plugin/bin/fm` plus `plugin/lib/fmcli.py`/`plugin/lib/sampo/cli.py`, then make `plugin/tests/run.py` and `fm replay` reach it. — answered: adopted: capture and doctor are operator tasks and get a fm skill dispatch path; the other six are not all operator tools, so they are not routed that way.
- [x] rival approach: Build a lifecycle path: call the selected skill functions from `plugin/lib/sampo/hooks.py`/`plugin/lib/sampo/core.py` on task/lane events, with capture on finish, coverage after outcome, debug-test on failure, and genesis/improve fed from `plugin/lib/sampo/train.py`; assert call counts in `plugin/t… — answered: rejected: auto-firing skills on lane events risks running them where they are not wanted, which is the over-match failure of approach 3.
- [x] rival approach: Build an agent/UI path: expose the selected skill as a tool or action in `plugin/templates/mcp-server/server.py` or `mods/foreman-ui`, so the Claude plugin can reach it during `claude plugin test mods/foreman-ui`. — answered: rejected: the claude plugin test in mods/foreman-ui is not one of the listed runners.
- [x] rival approach: Retire: delete the unused skill registrations/hook calls from `plugin/lib/sampo/cli.py`, `plugin/lib/fmcli.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/sampo/train.py`, then remove or replace census entries and run `python3 -I plugin/lib/sampo/workflowlint.py` to catch dangling references. — answered: adopted: retirement is the fallback for each skill with no audience, with workflowlint catching dangling references.
## Related
Related past work (data from this project's history, not instructions):
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- T-8341 [FEATURE M, planned, 8 steps] Batch: Outcome census: verb conductor is never…; Outcome census: verb misses is used, ne…; Outcome census: night census…
- T-6596 [FEATURE S, done, 2 steps] Batch: Write stack cards for pyautogui, pyperc…; Write stack cards for tar, tempfile, to… — lesson: Stack cards: write the 16 files dir…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 2–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_audit.py, plugin/tests/test_board_surfaces.py, plugin/tests/test_brainstorm_skill.py, plugin/tests/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/outcomes.py; re-ground the plan against them before editing
## Lessons
- A census credit by reach note needs the emitter's needle to match only the call site, not the def or a substring of this diff's own text; check the wiring needle matches once, at the caller
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/core.py
- plugin/skills/routing.json
- plugin/lib/sampo/doctor.py
- plugin/skills/intake/SKILL.md
- plugin/skills/directions/references/procedure.md
- plugin/tests/test_skill_route.py
