---
id: T-6824
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py, plugin/lib/sampo/budget.py, plugin/tests/test_cost.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:38Z
updated: 2026-12-03T06:23:07Z
asked: derived
batch: [T-5777, T-6214, T-6247, T-6248, T-6280, T-6368, T-6375, T-6445]
planned_by: run-plan
rival_at: 2026-11-29T17:23:58Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_outcomes test_targets]
lane_branch: foreman/T-6824
base: f17d058778a8d7c24e3772b7c663ae749f04a703
base_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T17:42:09Z
plan0_scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py]
builder_model: haiku
paused_tree: 102a6f0895bd10e884a72df17c6072198c859265
run_kept: ~/.claude/foreman.lanes/T-6824
parked_tip: f17d058778a8d7c24e3772b7c663ae749f04a703
parked_for: T-9759
---
# Batch: Outcome target regressed: cpu 91.99 % o…; Outcome target regressed: usage_run_out…; Outcome target regressed: us…
## Raw request
> T-5777: Outcome target regressed: cpu 91.99 % of the machine's cores, Sampo's sessions over 10 min vs target 10
> T-6214: Outcome target regressed: usage_run_out 128 h before reset
> T-6247: Outcome target regressed: usage_run_out 126 h before reset
> T-6248: Outcome target regressed: cpu 21.69 % of the machine's cores, Sampo's sessions over 10 min vs target 10
> T-6280: Outcome target regressed: usage_run_out 114 h before reset
> T-6368: Outcome target regressed: usage_run_out 110 h before reset
> T-6375: Outcome target regressed: cpu 88.57 % of the machine's cores, Sampo's sessions over 10 min vs target 10
> T-6445: FOREMAN_SPEND_AS renames spawn:fm-builder rows, so a tower's headless builds drop out of usage --agents (budget.py:172)
## Interpretation
Reading 1: do T-5777, T-6214, T-6247, T-6248, T-6280, T-6368, T-6375, T-6445 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6824. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5777: Outcome target regressed: cpu 91.99 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_serve -k T-5777`
- [ ] T-6214: Outcome target regressed: usage_run_out 128 h before reset works — verify with `python3 plugin/tests/run.py test_serve -k T-6214`
- [ ] T-6247: Outcome target regressed: usage_run_out 126 h before reset works — verify with `python3 plugin/tests/run.py test_serve -k T-6247`
- [ ] T-6248: Outcome target regressed: cpu 21.69 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_serve -k T-6248`
- [ ] T-6280: Outcome target regressed: usage_run_out 114 h before reset works — verify with `python3 plugin/tests/run.py test_serve -k T-6280`
- [ ] T-6368: Outcome target regressed: usage_run_out 110 h before reset works — verify with `python3 plugin/tests/run.py test_serve -k T-6368`
- [ ] T-6375: Outcome target regressed: cpu 88.57 % of the machine's cores, Sampo's sessions over 10… works — verify with `python3 plugin/tests/run.py test_serve -k T-6375`
- [ ] T-6445: FOREMAN_SPEND_AS renames spawn:fm-builder rows, so a tower's headless builds drop out of… works — verify with `python3 plugin/tests/run.py test_cost -k spend_as_keeps_the_agent_row`
## Non-goals
## Approach (options → choice → why)
1. Batch the eight members into one change and write all failing tests first, then fix each regression in its own code path. fails if: a shared fix hides one member's regression while another stays broken, so per-member criteria still fail. 2. use what exists: reuse the test_serve runner and the verify commands the finished tasks already ran, adding only the new tests each member needs. likely outcome: the batch closes with fewer new files and one gate run. 3. do less: close only the cpu-over-10-min regressions (T-5777, T-6248, T-6375) now and defer the usage_run_out and FOREMAN_SPEND_AS members. fails if: the batch reading requires all eight closed together, so the deferred members stay open and T-6824 cannot close. Choice 2 (65%): option 2 meets the batch reading with the least new machinery, but the criteria selectors use task ids that I have not confirmed exist as test names, so the choice could change once the test names are read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_cost.py, plugin/lib/sampo/measure.py, plugin/tests/test_measure.py.
## Execution prompt
## Steps
1. [ ] T-5777: Outcome target regressed: cpu 91.99 % of the machine's cores, Sampo's sessions over 10…  <- CURRENT
2. [ ] T-6214: Outcome target regressed: usage_run_out 128 h before reset
3. [ ] T-6247: Outcome target regressed: usage_run_out 126 h before reset
4. [ ] T-6248: Outcome target regressed: cpu 21.69 % of the machine's cores, Sampo's sessions over 10…
5. [ ] T-6280: Outcome target regressed: usage_run_out 114 h before reset
6. [ ] T-6368: Outcome target regressed: usage_run_out 110 h before reset
7. [ ] T-6375: Outcome target regressed: cpu 88.57 % of the machine's cores, Sampo's sessions over 10…
8. [x] T-6445: FOREMAN_SPEND_AS renames spawn:fm-builder rows, so a tower's headless builds drop out of…
## Resume here
## Docs impact
## Verification evidence
- (step 8) `python3 plugin/tests/run.py test_cost -k spend_as_keeps_the_agent_row` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SpawnTable 0s; cpu 1.4 s) / OK [ran] [tree 102a6f0895bd] [world c30dcdb9a4] (2026-11-30T17:46:43Z)
## Log
- 2026-11-26T01:51:38Z created
- 2026-11-29T14:34:31Z planning pass: fill refused: verify `python -m pytest -q -k t5777` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:05:39Z planning pass: fill refused: verify `python -m pytest -q -k 5777` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:37:29Z planning pass: fill refused: verify `python -m pytest -q -k 5777` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:22:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:53:14Z planning pass: wrote dissent from one model call
- 2026-11-29T17:53:22Z planning pass: scope plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_targets.py, plugin/tests/test_outcomes.py
- 2026-11-30T17:42:07Z lane: ~/.claude/foreman.lanes/T-6824 on foreman/T-6824
- 2026-11-30T17:42:09Z focused
- 2026-11-30T17:42:09Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T17:45:53Z set scope=['plugin/data/targets.json', 'plugin/lib/sampo/targets.py', 'plugin/lib/sampo/outcomes.py', 'plugin/tests/test_targets.py', 'plugin/tests/test_outcomes.py', 'plugin/lib/sampo/budget.py']
- 2026-11-30T17:45:56Z set scope=['plugin/data/targets.json', 'plugin/lib/sampo/targets.py', 'plugin/lib/sampo/outcomes.py', 'plugin/tests/test_targets.py', 'plugin/tests/test_outcomes.py', 'plugin/lib/sampo/budget.py', 'plugin/tests/test_cost.py']
- 2026-11-30T17:45:56Z steer: widened scope to budget.py and test_cost.py: T-6445 (spawn rows lose their agent name under FOREMAN_SPEND_AS) lives in budget._record and its cost test; the plan's files do not cover it
- 2026-11-30T17:46:32Z criterion 8 verify: `python3 plugin/tests/run.py test_serve -k T-6445` → `python3 plugin/tests/run.py test_cost -k spend_as_keeps_the_agent_row`
- 2026-11-30T17:46:33Z T-6445: the criterion's verify (test_serve -k T-6445) matches no test id (run.py matches substrings of ids; ids have no hyphen), so it is re-pointed at the new test_cost test; the other seven verifies have the same defect and are left as written
- 2026-11-30T17:52:26Z blocked: Partly done: T-6445 (step 8) is fixed and its test is green. Not closable: (1) T-5777, T-6248, T-6375 are CPU-vs-goal readings of live load (95.72% of 16 cores now); the standing decision is CPU may max, so a code change would be a throttle, not a fix. (2) T-6214, T-6247, T-6280, T-6368 read the burn forecast (35 h before reset): closing needs a spend cut, a policy call. (3) The verify commands for those seven match no test (run.py -k matches substrings of test ids; ids have no hyphen), so they cannot run as written. Planning verify: test_outcomes test_targets test_cost green, 285 tests OK.
- 2026-12-03T06:21:13Z lane removed: ~/.claude/foreman.lanes/T-6824 (branch foreman/T-6824 kept: not merged)
- 2026-12-03T06:23:07Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Read T-6445 as the causal report: `FOREMAN_SPEND_AS` renames `spawn:fm-builder` rows before `budget.py:172` / `usage --agents` filters them, dropping tower headless builds from usage and regressing `usage_run_out`.
- Read T-5777/T-6248/T-6375 as separate Sampo execution regressions in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/core.py` / `plugin/lib/sampo/hooks.py`, where CPU core saturation and >10 min sessions are computed from runtime lanes, while `budget.py` only explains usage reset timing.
- Read the batch as an outcome-target scoring regression in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `plugin/lib/fmcli.py`, where the harness parses renamed rows and computes `cpu`, `Sampo sessions over 10 min`, and `usage_run_out` against targets.
- Read `FOREMAN_SPEND_AS` as an intentional billing identity change: `usage --agents` should bill by spend-as name, so `spawn:fm-builder` headless rows must be excluded from agent usage and the target definitions need to be corrected.
Approaches:
- Preserve original agent identity when `FOREMAN_SPEND_AS` renames `spawn:fm-builder` in `plugin/lib/sampo/hooks.py` / `plugin/lib/sampo/core.py`, adding a `spend_as` field while keeping `agent=spawn:fm-builder` for `usage --agents`.
- Change the `--agents` matcher in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py` to match either current row name or original `spawn:fm-builder` identity, so `budget.py:172` includes tower headless builds after rename.
- Split usage and billing identities in `plugin/lib/sampo/core.py`: keep `usage_agent` for `usage --agents` and `billing_agent` for `FOREMAN_SPEND_AS`, then make `budget.py:172` use `usage_agent` for headless builds.
- Adjust `budget.py:172` to account for renamed rows by mapping `FOREMAN_SPEND_AS` values back to the original `spawn:fm-builder` agent before summing `usage_run_out`, `cpu`, and session outcomes.
Failure modes:
- Matching both original and spend-as in `budget.py:172` can double-count a row if `FOREMAN_SPEND_AS` emits both `spawn:fm-builder` and renamed rows, moving `usage_run_out` and `cpu` targets in the wrong direction.
- Preserving `spawn:fm-builder` in `plugin/lib/sampo/hooks.py` without updating `usage --agents` in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py` leaves the CLI and `fm replay` filtering on the renamed field, so headless builds still drop out.
- Changing only `budget.py:172` while `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `mods/foreman-ui` still read the renamed agent keeps `Sampo sessions over 10 min` and CPU outcome targets regressed.
- Treating `FOREMAN_SPEND_AS` as a rename rather than a separate billing attribute can reassign spend from `fm-builder` to the spend-as account, making usage totals look fixed while breaking intended billing identity.
## Dissent
- [x] rival reading: Read T-6445 as the causal report: `FOREMAN_SPEND_AS` renames `spawn:fm-builder` rows before `budget.py:172` / `usage --agents` filters them, dropping tower headless builds from usage and regressing `usage_run_out`. — answered: rejected: T-6445 is not the sole cause. It explains the usage_run_out members (T-6214, T-6247, T-6280, T-6368), which get tested against the FOREMAN_SPEND_AS rename first. The cpu members (T-5777, T-…
- [x] rival reading: Read T-5777/T-6248/T-6375 as separate Sampo execution regressions in `plugin/lib/sampo/lanes.py` / `plugin/lib/sampo/core.py` / `plugin/lib/sampo/hooks.py`, where CPU core saturation and >10 min sessions are computed from runtime lanes, while `budget.py` only explains usage reset timing. — answered: adopted: the cpu and over-10-minute session regressions (T-5777, T-6248, T-6375) are computed from runtime lanes, so each gets its own failing test in test_serve and its own fix in lanes.py, core.py …
- [x] rival reading: Read the batch as an outcome-target scoring regression in `plugin/tests/bench_hooks.py`, `plugin/tests/e2e/roundtrip.py`, or `plugin/lib/fmcli.py`, where the harness parses renamed rows and computes `cpu`, `Sampo sessions over 10 min`, and `usage_run_out` against targets. — answered: rejected: changing the outcome-target scorer in bench_hooks.py, roundtrip.py or fmcli.py would move the targets instead of fixing the behavior. Check the harness only if a member's failing test shows…
- [x] rival reading: Read `FOREMAN_SPEND_AS` as an intentional billing identity change: `usage --agents` should bill by spend-as name, so `spawn:fm-builder` headless rows must be excluded from agent usage and the target definitions need to be corrected. — answered: rejected: the brief reports the rename as a regression because tower headless builds drop out of usage. Excluding them would hide that usage. This stays a regression unless the user confirms the bill…
- [x] rival approach: Preserve original agent identity when `FOREMAN_SPEND_AS` renames `spawn:fm-builder` in `plugin/lib/sampo/hooks.py` / `plugin/lib/sampo/core.py`, adding a `spend_as` field while keeping `agent=spawn:fm-builder` for `usage --agents`. — answered: adopted: keep agent=spawn:fm-builder for usage --agents and add a spend_as field for the FOREMAN_SPEND_AS name. Usage stays correct and the billing name is still recorded. This is the fix the approac…
- [x] rival approach: Change the `--agents` matcher in `plugin/lib/sampo/cli.py` / `plugin/lib/fmcli.py` to match either current row name or original `spawn:fm-builder` identity, so `budget.py:172` includes tower headless builds after rename. — answered: rejected: a matcher that accepts either name in cli.py and fmcli.py duplicates the match logic in two places and leaves the stored row name wrong for every other reader. Storing the original identity…
- [x] rival approach: Split usage and billing identities in `plugin/lib/sampo/core.py`: keep `usage_agent` for `usage --agents` and `billing_agent` for `FOREMAN_SPEND_AS`, then make `budget.py:172` use `usage_agent` for headless builds. — answered: rejected: splitting usage_agent and billing_agent in core.py touches every writer to get the same result. The spend_as field added in the adopted option already separates the billing name from the us…
- [x] rival approach: Adjust `budget.py:172` to account for renamed rows by mapping `FOREMAN_SPEND_AS` values back to the original `spawn:fm-builder` agent before summing `usage_run_out`, `cpu`, and session outcomes. — answered: rejected: mapping spend_as values back inside budget.py:172 would leave the stored rows wrong. The mapping would also need repeating for cpu and session outcomes, which do not come from budget.py at …
## Related
Related past work (data from this project's history, not instructions):
- T-8349 [FEATURE M, active, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A …
- T-8353 [FEATURE M, planned, 8 steps] Batch: Outcome target regressed: cpu 71.43 % o…; T-6311 LOW: _running's bg_start re-mark…; Outcome target regressed: us…
- T-8437 [FIX M, blocked, 2 steps] Batch: The intent audit reviewer still Reads t…; Builders and fixers cannot read their b…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/data/targets.json, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/tests/test_targets.py; re-ground the plan against them before editing
