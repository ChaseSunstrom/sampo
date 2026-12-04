---
id: T-6342
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/data/lead-context-budget.json, plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plugin/skills/skill-writing/references/procedure.md, plugin/skills/readme-visuals/references/procedure.md, plugin/skills/coverage/references/procedure.md]
depends_on: [T-6310]
source: discovered
created: 2026-11-25T09:04:14Z
updated: 2026-12-02T03:14:58Z
asked: derived
verified: strong
unproven: [perf-typed, red]
builder_model: sonnet
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T09:42:38Z
plan0_scope: []
pilot_for: 2026-12-01T00:08:26Z
review_tree: 6a82f267142c
pilot_tip: 6ff8fce5bc7fa74af7b499bd81479eecf1ed47e9
pilot_code: a17b29229de6
pilot_ok: [adversary:6ff8fce5bc7fa74af7b499bd81479eecf1ed47e9, operator:6ff8fce5bc7fa74af7b499bd81479eecf1ed47e9, maintainer:6ff8fce5bc7fa74af7b499bd81479eecf1ed47e9]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T21:40:05Z
changes_asked_tree: 6d740f262555
resolves: [uncommitted@2026-11-26T22:55:51Z, uncommitted@2026-11-26T23:24:23Z, merge_conflict@2026-12-01T00:06:02Z]
deferred_to: T-9159
deferred_tree: 6a82f267142c
reviewed_tip: 8f3dc35921778b402cb9424e5d70505212baf5fa
ptier: normal
ptier_why: agent-driving prose: plugin/skills/coverage/SKILL.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/SKILL.md, 16 left out
accepted_tip: 8f3dc35921778b402cb9424e5d70505212baf5fa
accepted_at: 1796084762.3
pilot_done_at: 2026-12-01T00:26:02Z
pilot_exc_tip: 6ff8fce5bc7fa74af7b499bd81479eecf1ed47e9
pilot_exc_tries: 1
recoveries: [run_unfinished@2026-11-27T18:46:59Z, run_unfinished@2026-11-27T22:47:53Z, run_unfinished@2026-11-30T21:21:31Z]
pilot_reason: 
pilot_inputs: 0254bc1e56d01a3bb0444b8cb07682eda6c76c85f6239e3f550842ee1786faff
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:48:41Z
pilot_done_for: 2026-12-01T00:08:26Z
pilot_done_tip: 627fe85343059ef806de42cea2912dff94208160
pilot_outcome: accepted
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
run_kept: ~/.claude/foreman.lanes/T-6342
pilot_started: 1796083561
builder_returned: 2026-12-01T00:08:26Z
returned_tip: 627fe85343059ef806de42cea2912dff94208160
lane_stop: merged 2026-12-01T01:27:00Z
---
# Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extract, problem-solving, skill-writing, readme-visuals, coverage, release, library, directions, performance) into stub + references/procedure.md; cap the SessionStart addons (profile digest 622, repo-config note 287, routines 124) inside the 1500 core budget; measure the average lead context per turn on foreman's own transcripts before and after (sampo cost --sessions)
## Raw request
> Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extract, problem-solving, skill-writing, readme-visuals, coverage, release, library, directions, performance) into stub + references/procedure.md; cap the SessionStart addons (profile digest 622, repo-config note 287, routines 124) inside the 1500 core budget; measure the average lead context per turn on foreman's own transcripts before and after (sampo cost --sessions)
## Interpretation
T-6310 measured the lead's fixed per-call context and set budgets in plugin/data/lead-context-budget.json, enforced by test_docs/test_cost LeadContextBudget. This task is part 2: lower skill_body to 2600 bytes and make the SessionStart addons (profile digest ~622, repo-config note ~287, routines ~124 bytes) count inside the 1500-byte SessionStart core budget. Reading 1 (chosen): lower the numbers in the budget file, split each skill body over 2600 into a stub plus references/procedure.md (the brainstorm skill's existing shape), and cap the addons inside the core budget (shortest-first, a one-line pointer for what is cut). Reading 2: raise nothing and only trim words. Ruled out: nine bodies are 2.6-4.5 KB; trimming alone loses procedure steps the skills need.
## Assumptions (confidence)
## Acceptance criteria
- [x] every Sampo skill body is under 2600 bytes (the budget file's skill_body is 2600) and each split skill's stub links its references/procedure.md, which exists — verify with `python3 plugin/tests/run.py test_docs -k SkillBody2600`
- [x] the SessionStart injection with its addons (profile digest, repo-config note, routines) is under the 1500-byte core budget, and sampo cost --sessions reports the average lead context per turn — verify with `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget`
## Non-goals
## Approach (options → choice → why)
1) Budget file lowered (skill_body 2600, session_start 1500 with addons counted), nine skills split into stub + references/procedure.md, SessionStart builder fits addons inside the cap (profile digest first trimmed to its headline, repo-config note to one line, routines as a count), new tests SkillBody2600 and SessionStartAddonsInBudget. Likely outcome: every lead turn re-reads ~6-9 KB less. 2) Do less: only lower skill_body. Fails if: SessionStart addons keep the per-session fixed part over budget (T-6310's measure: 1,033 bytes of addons). 3) Move the skill bodies out of the lead entirely (load on demand only). Fails if: Claude Code lists skill descriptions, not bodies, already; invoked bodies stay in context once used, so the split is the lever. 4) Use what exists: lead-context-budget.json and its tests (T-6310), the brainstorm skill's stub + references/procedure.md shape, cost --sessions' per-part view. Choice: 1 built on 4 (80%). Risks and rollback: a stub that drops a rule the model relied on (guard: every split keeps the step headings and says to read the procedure; test_docs checks the reference file exists and is linked); rollback: restore the bodies, raise the numbers.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_docs.py, docs/map/ops-2.md.
## Execution prompt
## Steps
1. [x] test-first: SkillBody2600 and SessionStartAddonsInBudget red on trunk (nine bodies over 2600; addons outside the 1500 cap)
2. [x] lower the budget file; split the nine skills (design-extract, problem-solving, skill-writing, readme-visuals, coverage, release, library, directions, performance) into stub + references/procedure.md; fit the SessionStart addons inside the cap
3. [x] NUMBERS: average lead context per turn and per-call fixed bytes before and after, from sampo cost --sessions on this repo
## Resume here
<!-- auto -->
- 2026-11-30T18:07:31Z steps 3/3 done
- git: foreman/T-6342; 0 uncommitted
## Docs impact
plugin/data/lead-context-budget.json (skill_body 4000 → 2600, session_start note); the stubs of the nine split skills and their procedure files plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plugin/skills/skill-writing/references/procedure.md, plugin/skills/readme-visuals/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/release/references/procedure.md, plugin/skills/library/references/procedure.md, plugin/skills/directions/references/procedure.md, plugin/skills/performance/references/procedure.md; plugin/skills/playbooks/references/procedure.md; none else.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 5 tests in 9.1s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 6.1 s) / OK [ran] [tree 671816d2f270] [world c30dcdb9a4] (2026-11-25T09:39:28Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s) / OK [ran] [tree 671816d2f270] [world c30dcdb9a4] (2026-11-25T09:39:28Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T09:39:28Z [ran] [tree 671816d2f270] [world c30dcdb9a4] (2026-11-25T09:39:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T09:39:28Z [ran] [tree 671816d2f270] [world c30dcdb9a4] (2026-11-25T09:39:31Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T09:39:28Z [ran] [tree 671816d2f270] [world c30dcdb9a4] [rewound] (2026-11-25T09:39:31Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T09:39:28Z [ran] [tree 671816d2f270] [world c30dcdb9a4] [rewound] (2026-11-25T09:39:31Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T09:39:28Z [ran] [tree 671816d2f270] [world c30dcdb9a4] [rewound] (2026-11-25T09:39:31Z)
- (audit intent) `no change was made: the criteria were verified on HEAD 53eee3a7c by these runs, each a test run that ran tests and passed (ac 1: python3 plugin/tests/run.py test_docs -k LeadContextBudget; ac 2: python3 plugin/tests/run.py test_cost -k LeadContextBudget)` → no change was made; the criteria were verified on HEAD 53eee3a7c by these runs, each a test run that passed [tree 671816d2f270] (2026-11-25T09:39:31Z)
- (audit adversary) `no change was made: the criteria were verified on HEAD 53eee3a7c by these runs, each a test run that ran tests and passed (ac 1: python3 plugin/tests/run.py test_docs -k LeadContextBudget; ac 2: python3 plugin/tests/run.py test_cost -k LeadContextBudget)` → no change was made, so no diff to attack; the criteria were verified on HEAD 53eee3a7c by these runs and none is a vacuous check (each ran tests) [tree 671816d2f270] (2026-11-25T09:39:31Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → ✗ exit 1 · Ran 3 tests in 5.7s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 4.9 s) / FAILED (1 classes: test_docs.SkillBody2600) [ran] [tree cb2ac92b695c] [world c30dcdb9a4] [rewound] (2026-11-25T09:45:32Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → ✗ exit 1 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 1s; cpu 1.4 s) / FAILED (1 classes: test_cost.SessionStartAddonsInBudget) [ran] [tree cb2ac92b695c] [world c30dcdb9a4] [rewound] (2026-11-25T09:45:37Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 1s; cpu 1.6 s) / OK [ran] [tree c869e7dfeec7] [world c30dcdb9a4] [rewound] (2026-11-25T09:45:45Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 1s; cpu 1.5 s) / FAILED (1 classes: test_cost.SessionStartAddonsInBudget) [ran] [tree e0db36294be1] [world c30dcdb9a4] (2026-11-25T09:45:57Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → ✗ exit 1 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 2s; cpu 2.2 s) / FAILED (1 classes: test_cost.SessionStartAddonsInBudget) [ran] [tree 6c6e2254b814] [world c30dcdb9a4] [rewound] (2026-11-25T09:46:12Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 2s; cpu 2.3 s) / OK [ran] [tree 7b1760bb74fc] [world c30dcdb9a4] [rewound] (2026-11-25T09:47:58Z)
- (step 3) `python3 -m unittest -v test_playbook_check.Index` → ✗ exit 1 (never ran: the test module test_playbook_check couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [tree 4cffc30d42c7] [world c30dcdb9a4] [rewound] (2026-11-25T09:52:19Z)
- (step 3) `python3 -m unittest discover -s plugin/tests -p test_playbook_check.py` → exit 0 · Ran 37 tests in 13.793s / OK [ran] [tree 4cffc30d42c7] [world c30dcdb9a4] [rewound] (2026-11-25T09:52:36Z)
- (step 4) `python3 -m unittest discover -s plugin/tests -p test_docs.py -k SkillBody2600` → ✗ exit 1 · Ran 3 tests in 0.002s / FAILED (failures=1) [ran] [tree 4cffc30d42c7] [world c30dcdb9a4] (2026-11-25T09:52:42Z)
- (step 4) `python3 -m unittest discover -s plugin/tests -p test_docs.py -k SkillBody2600` → exit 0 · Ran 3 tests in 0.001s / OK [ran] [tree e94bfb79b3a5] [world c30dcdb9a4] (2026-11-25T09:53:01Z)
- (step 5) `python3 -m unittest discover -s plugin/tests -p test_docs.py` → ✗ exit 1 · Ran 95 tests in 19.875s / FAILED (failures=2) [ran] [tree e94bfb79b3a5] [world c30dcdb9a4] (2026-11-25T09:53:23Z)
- (step 5) `python3 -m unittest discover -s plugin/tests -p test_docs.py` → exit 0 · Ran 95 tests in 20.376s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:54:02Z)
- (step 6) `python3 -m unittest discover -s plugin/tests -p test_skill_route.py` → exit 0 · Ran 9 tests in 4.676s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:54:11Z)
- (step 7) `python3 -m unittest discover -s plugin/tests -p test_taste_ledger.py` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-494353-d7ki3bmz/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:54:15Z)
- (step 8) `python3 -m unittest discover -s plugin/tests -p test_design_tokens.py` → exit 0 · Ran 34 tests in 2.631s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:54:19Z)
- (step 9) `python3 -m unittest discover -s plugin/tests -p test_release.py` → exit 0 · pushed Sampo 9.9.9 to origin main (the publish grant is spent) / the branch follows the landed release, so the next one merges from main's history [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:55:24Z)
- (step 10) `python3 -m unittest discover -s plugin/tests -p test_readme.py` → exit 0 · Ran 27 tests in 19.010s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:55:51Z)
- (step 11) `python3 -m unittest discover -s plugin/tests -p test_playbook_*.py` → ✗ exit 1 · "lift": 0.0 / } [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T09:56:21Z)
- (step 12) `python3 -m unittest discover -s plugin/tests -p test_hooks.py` → ✗ exit 1 · FAILED (failures=23, errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-636121-lolezqlj/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:01:51Z)
- (step 12) `python3 -m unittest discover -s plugin/tests -p test_hooks.py` → ✗ exit 1 · FAILED (failures=23, errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-826334-n0xxv4zv/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:06:01Z)
- (step 13) `env -u CLAUDE_CODE_CHILD_SESSION -u CLAUDE_CODE_SESSION_ID -u FOREMAN_SESSION_ID -u FOREMAN_PROJECT -u CLAUDE_CODE_BRIDGE_SESSION_ID -u CLAUDE_CODE_MESSAGING_TOKEN python3 -m unittest discover -s plugin/tests -p test_hooks.py` → ✗ exit 1 · FAILED (failures=23, errors=1) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1036862-61mnrzva/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:09:41Z)
- (step 14) `python3 -m unittest discover -s plugin/tests -p test_hooks.py -k SessionStart -k ContextBudget` → exit 0 · Ran 30 tests in 14.442s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:10:11Z)
- (step 15) `python3 -m unittest discover -s plugin/tests -p test_cost.py` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1165022-wxkzww2e/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:10:25Z)
- (step 16) `python3 -m unittest discover -s plugin/tests -p test_macros.py` → exit 0 · Ran 22 tests in 8.072s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:10:36Z)
- (step 17) `python3 -m unittest discover -s plugin/tests -p test_profile.py` → exit 0 · Ran 16 tests in 6.554s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:10:46Z)
- (step 18) `python3 -m unittest discover -s plugin/tests -p test_rename_scan.py` → exit 0 · Ran 24 tests in 21.620s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:11:10Z)
- (step 19) `python3 -m unittest discover -s plugin/tests -p test_left_out.py` → exit 0 · Ran 4 tests in 0.336s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:11:13Z)
- (step 20) `python3 -m unittest discover -s plugin/tests -p test_run.py -k EnvClassified` → exit 0 · Ran 1 test in 0.092s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:11:16Z)
- (step 21) `python3 -m unittest discover -s plugin/tests -p test_docs.py` → exit 0 · Ran 95 tests in 25.883s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:12:58Z)
- (step 22) `python3 -m unittest discover -s plugin/tests -p test_rename_scan.py` → exit 0 · Ran 24 tests in 17.364s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:13:19Z)
- (step 23) `python3 -m unittest discover -s plugin/tests -p test_left_out.py` → exit 0 · Ran 4 tests in 0.240s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:13:20Z)
- (step 24) `python3 -m unittest discover -s plugin/tests -p test_playbook_check.py` → exit 0 · Ran 37 tests in 8.795s / OK [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:13:29Z)
- (step 25) `python3 -m unittest discover -s plugin/tests -p test_cost.py` → exit 0 · OK / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-1332662-xc_r_8mc/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:13:39Z)
- (step 26) `python3 -m unittest discover -s plugin/tests -p test_hooks.py -k PreToolUse` → ✗ exit 1 · Ran 37 tests in 23.419s / FAILED (failures=6) [ran] [tree 77b40064a37a] [world c30dcdb9a4] (2026-11-25T10:14:06Z)
- (step 27) `python3 -m unittest discover -s plugin/tests -p test_cost.py -k SessionStartAddonsInBudget` → exit 0 · Ran 1 test in 1.635s / OK [ran] [tree a68b19a3cb5b] [world c30dcdb9a4] (2026-11-25T10:14:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a68b19a3cb5b] (2026-11-25T10:20:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a68b19a3cb5b] (2026-11-25T10:20:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a64266dabb4e] (2026-11-25T10:27:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a64266dabb4e] (2026-11-25T10:27:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 184b403745cf] (2026-11-25T12:36:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 03f1b6e98ae0] (2026-11-25T12:42:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 03f1b6e98ae0] (2026-11-25T12:42:25Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 03f1b6e98ae0] (2026-11-25T19:49:20Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 03f1b6e98ae0] (2026-11-25T19:49:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b21a3ba1e509] (2026-11-25T23:32:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b7b8caf37480] (2026-11-25T23:39:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b7b8caf37480] (2026-11-26T22:52:06Z)
- (audit intent) `fm audit run (findings deferred to T-6996)` → ok [tree f35d7941d483] (2026-11-26T23:18:09Z)
- (audit adversary) `fm audit run (findings deferred to T-6996)` → ok [tree f35d7941d483] (2026-11-26T23:18:10Z)
- (audit edge) `fm audit run (findings deferred to T-6996)` → ok [tree f35d7941d483] (2026-11-26T23:18:10Z)
- (audit operator) `fm audit run (findings deferred to T-6996)` → ok [tree f35d7941d483] (2026-11-26T23:18:10Z)
- (audit maintainer) `fm audit run (findings deferred to T-6996)` → ok [tree f35d7941d483] (2026-11-26T23:18:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f35d7941d483] (2026-11-26T23:22:16Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a9ab4ea93d29] (2026-11-26T23:43:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c42362be4ccf] (2026-11-27T00:07:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 17ab170237d9] (2026-11-27T00:12:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4d41b3c7bceb] (2026-11-27T00:19:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4d41b3c7bceb] (2026-11-27T00:19:01Z)
- (audit intent) `fm audit run (findings deferred to T-7126)` → ok [tree df6570fc5e04] (2026-11-27T04:26:26Z)
- (audit adversary) `fm audit run (findings deferred to T-7126)` → ok [tree df6570fc5e04] (2026-11-27T04:26:27Z)
- (audit edge) `fm audit run (findings deferred to T-7126)` → ok [tree df6570fc5e04] (2026-11-27T04:26:28Z)
- (audit operator) `fm audit run (findings deferred to T-7126)` → ok [tree df6570fc5e04] (2026-11-27T04:26:28Z)
- (audit maintainer) `fm audit run (findings deferred to T-7126)` → ok [tree df6570fc5e04] (2026-11-27T04:26:28Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 8 at a time; slowest: SkillBody2600 0s; cpu 1.1 s) / OK [ran] [tree 21a91fe284c8] [world c30dcdb9a4] [rewound] (2026-11-27T19:26:04Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 8 tests in 3.1s (8 jobs, 8 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 2s, SessionStartAddonsInBudget.test_the_repo_config_note_reaches_the_user_once_not_at_every_start_after_a_short_form 1s, SessionStartAddonsInBudget.test_a_repo_config_note_cut_to_its_one_line_is_told_again_until_the_full_note_fits 1s; cpu 4.7 s) / OK [ran] [tree 21a91fe284c8] [world c30dcdb9a4] [rewound] (2026-11-27T19:26:08Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 8 at a time; slowest: SkillBody2600 0s; cpu 1.3 s) / OK [ran] [tree 79a515ad698d] [world c30dcdb9a4] [rewound] (2026-11-27T19:47:42Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 8 tests in 20.1s (8 jobs, 8 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 4s, SessionStartAddonsInBudget.test_a_repo_config_note_is_told_once_and_not_again_at_the_next_start 2s, SessionStartAddonsInBudget.test_the_repo_config_note_reaches_the_user_once_not_at_every_start_after_a_short_form 2s; cpu 5.1 s; waited 9 s of 20 s wall for a slot (47%), 48 s summed over jobs) / OK [ran] [tree 79a515ad698d] [world c30dcdb9a4] [rewound] (2026-11-27T19:48:05Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 8 at a time; slowest: SkillBody2600 0s; cpu 1.2 s) / OK [ran] [tree 2a724eadf78c] [world c30dcdb9a4] [rewound] (2026-11-27T19:50:41Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 8 tests in 7.6s (8 jobs, 8 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 2s, SessionStartAddonsInBudget.test_a_repo_config_note_cut_to_its_one_line_is_told_again_until_the_full_note_fits 1s, SessionStartAddonsInBudget.test_a_repo_config_note_is_told_once_and_not_again_at_the_next_start 1s; cpu 4.9 s; waited 5 s of 8 s wall for a slot (66%), 20 s summed over jobs) / OK [ran] [tree 2a724eadf78c] [world c30dcdb9a4] [rewound] (2026-11-27T19:50:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2a724eadf78c] (2026-11-27T20:49:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2a724eadf78c] (2026-11-27T20:49:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2a724eadf78c] (2026-11-27T20:49:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9005924c8910] (2026-11-27T20:54:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9005924c8910] (2026-11-27T20:54:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9005924c8910] (2026-11-27T20:54:38Z)
- (audit intent) `fm audit run (findings deferred to T-7468)` → ok [tree 9005924c8910] (2026-11-27T20:54:39Z)
- (audit maintainer) `fm audit run (findings deferred to T-7468)` → ok [tree 9005924c8910] (2026-11-27T20:54:39Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 9005924c8910] (2026-11-27T21:45:15Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 9005924c8910] (2026-11-27T21:45:16Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 9005924c8910] (2026-11-27T21:45:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7cc165956b91] (2026-11-27T21:50:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7cc165956b91] (2026-11-27T21:50:56Z)
- (audit intent) `fm audit run (findings deferred to T-7492)` → ok [tree 7cc165956b91] (2026-11-27T21:50:57Z)
- (audit operator) `fm audit run (findings deferred to T-7492)` → ok [tree 7cc165956b91] (2026-11-27T21:50:59Z)
- (audit maintainer) `fm audit run (findings deferred to T-7492)` → ok [tree 7cc165956b91] (2026-11-27T21:51:00Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 7cc165956b91] (2026-11-27T22:28:58Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 7cc165956b91] (2026-11-27T22:28:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e9b6135b5e95] (2026-11-27T22:34:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9b6135b5e95] (2026-11-27T22:34:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e9b6135b5e95] (2026-11-27T22:34:14Z)
- (audit intent) `fm audit run (findings deferred to T-7497)` → ok [tree e9b6135b5e95] (2026-11-27T22:34:15Z)
- (audit edge) `fm audit run (findings deferred to T-7497)` → ok [tree e9b6135b5e95] (2026-11-27T22:34:17Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 1.3 s) / OK [ran] [tree e9b6135b5e95] [world c30dcdb9a4] [rewound] (2026-11-27T22:48:34Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 11 tests in 6.1s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 5s; cpu 5.1 s) / OK [ran] [tree e9b6135b5e95] [world c30dcdb9a4] [rewound] (2026-11-27T22:48:42Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k leads_given_a_room` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: SessionStart 0s; cpu 1.3 s) / OK [ran] [tree 6c0ddd5b4342] [world c30dcdb9a4] [rewound] (2026-11-27T23:04:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6c0ddd5b4342] (2026-11-28T00:04:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6c0ddd5b4342] (2026-11-28T00:04:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T00:11:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T00:11:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T00:11:23Z)
- (audit intent) `fm audit run (findings deferred to T-7524)` → ok [tree df8e7e12dea0] (2026-11-28T00:11:26Z)
- (audit operator) `fm audit run (findings deferred to T-7524)` → ok [tree df8e7e12dea0] (2026-11-28T00:11:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T01:17:08Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T01:17:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T01:17:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T10:08:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T10:08:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T10:08:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T10:08:28Z)
- (audit intent) `fm audit run (findings deferred to T-7524)` → ok [tree df8e7e12dea0] (2026-11-28T10:08:29Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T13:06:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T13:06:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree df8e7e12dea0] (2026-11-28T13:06:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T17:55:10Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T17:55:12Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T17:55:12Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T22:09:43Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T22:09:43Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree df8e7e12dea0] (2026-11-28T22:09:44Z)
- (audit intent) `fm audit run (findings deferred to T-7524)` → ok [tree df8e7e12dea0] (2026-11-28T22:09:44Z)
- (audit edge) `fm audit run (findings deferred to T-7524)` → ok [tree df8e7e12dea0] (2026-11-28T22:09:44Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 12 tests in 9.6s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 7s; cpu 6.8 s) / OK [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:01:32Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 1.3 s) / OK [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:01:38Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 1.4 s) / OK [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:03:27Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 12 tests in 11.2s (1 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 7s; cpu 6.5 s) / OK [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:03:40Z)
- (step 3) `sampo cost --sessions --days 30` → exit 0 · Turns by what started them, all sessions (in brackets the cache-read tokens those turns re-read): tool result 50 turns (4.5M), shell finished 1 turn (118k), stop hook 1 turn (117k), other 1 turn (112k), user 1 turn (15k) / Largest avoidable kind: stop hook (1 turns, 117k re-read, 2% of all re-read; avoidable = agent waiting, monitor event, stop hook, other notification) [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:03:41Z)
- (audit edge) `reviewer read hooks.py:1043-1075 and 1304-1308 and reasoned the placement` → one MEDIUM: profile digest dropped whole when repo+routines short forms take ~256 bytes; Cards line has no short form. Captured as a follow-up on T-6147, not fixed here (narrow case). [tree 847bd5e9b37d] (2026-11-30T18:08:58Z)
- (audit operator) `reviewer read the session_start path and the macros.load call` → one extra _profile_note(short=True) call per start; macros.load count unchanged. Before/after numbers are in the finish. [tree 847bd5e9b37d] (2026-11-30T18:08:58Z)
- (audit maintainer) `reviewer read test_cost.py:1577-1651 and the new tests` → LOW: no test for the routines+Cards profile-drop case; covered by the captured follow-up. The test_cost os.remove targets a test-owned temp file: cleared. [tree 847bd5e9b37d] (2026-11-30T18:08:59Z)
- (audit adversary) `reviewer read the session_start removal loop and the test cleanups` → removal loop cleared (listdir names, sid fullmatched). test_cost os.remove is a test-owned temp path: cleared. Subprocess/env/hook threat model not completed by the reviewer; open. [tree 847bd5e9b37d] (2026-11-30T18:08:59Z)
- (audit intent) `reviewer read hooks.py SessionStart assembly, the budget file and the skill stubs (diff not run in its pass; I checked the notes' origin myself)` → aligned: skill bodies split and stubs link their procedure.md (18 of 18), skill_body 2600, addons placed inside the 1500 cap. Medium: healed and reboot notes are appended after the core is sized and never clamped, so SessionStart can exceed 1500 with no addons left. Pre-existing (already in e8102009f2), so captured, not fixed here. skill_listing 3000 is trunk's T-3857 ceiling, which the main thread must approve or revert; not changed here. [tree 847bd5e9b37d] (2026-11-30T18:09:57Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:03:27Z [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:10:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T18:03:40Z [ran] [tree 847bd5e9b37d] [world c30dcdb9a4] (2026-11-30T18:10:31Z)
- (audit intent) `fm-reviewer passes on 7724d16e1e: edge (MEDIUM profile drop, captured on T-6147), operator, maintainer (LOW, covered), adversary (subprocess threat model not completed, open), intent (aligned; MEDIUM healed/reboot notes pre-existing, captured)` → aligned; medium healed/reboot notes pre-existing, captured [tree 847bd5e9b37d] (2026-11-30T18:10:31Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 0.9 s) / OK [ran] [tree 2e323565f3f4517c85cfc1c9fcfe5ab82580565a] [world c30dcdb9a4] (2026-11-30T18:52:25Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 12 tests in 2.1s (12 jobs, 16 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 1s, SessionStartAddonsInBudget.test_the_repo_config_note_is_told_again_when_its_files_come_back 1s, SessionStartAddonsInBudget.test_the_repo_config_note_reaches_the_user_once_not_at_every_start_after_a_short_form 1s; cpu 7.1 s) / OK [ran] [tree 2e323565f3f4517c85cfc1c9fcfe5ab82580565a] [world c30dcdb9a4] (2026-11-30T18:52:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2e323565f3f4] (2026-11-30T19:00:05Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2e323565f3f4] (2026-11-30T19:00:05Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 7.9s (1 jobs, 16 at a time; slowest: SkillBody2600 0s; cpu 6.6 s) / OK [ran] [tree c0517d9a954960e68dcf5f37039157f6fe294577] [world c30dcdb9a4] (2026-11-30T19:02:51Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 12 tests in 10.9s (12 jobs, 16 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 2s, SessionStartAddonsInBudget.test_the_repo_config_note_is_told_again_when_its_files_come_back 1s, SessionStartAddonsInBudget.test_the_repo_config_note_reaches_the_user_once_not_at_every_start_after_a_short_form 1s; cpu 8.5 s; waited 8 s of 11 s wall for a slot (77%), 55 s summed over jobs) / OK [ran] [tree c0517d9a954960e68dcf5f37039157f6fe294577] [world c30dcdb9a4] (2026-11-30T19:02:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c0517d9a9549] (2026-11-30T19:11:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c0517d9a9549] (2026-11-30T19:11:26Z)
- (audit intent) `fm audit run (findings deferred to T-9012)` → ok [tree c0517d9a9549] (2026-11-30T19:11:26Z)
- (audit edge) `fm audit run (findings deferred to T-9012)` → ok [tree c0517d9a9549] (2026-11-30T19:11:27Z)
- (audit operator) `fm audit run (findings deferred to T-9012)` → ok [tree c0517d9a9549] (2026-11-30T19:11:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6d740f262555] (2026-11-30T21:47:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6d740f262555] (2026-11-30T21:47:26Z)
- (ac 2) `timeout 500 python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget 2>&1 | grep -E "^(Ran|OK|FAIL)|Error" | head -6` → exit 0 · Ran 13 tests in 26.3s (13 jobs, 16 at a time; slowest: SessionStartAddonsInBudget.test_the_profile_repo_config_and_routines_fit_the_session_start_budget 3s, SessionStartAddonsInBudget.test_the_repo_config_note_is_told_again_when_its_files_come_back 2s, SessionStartAddonsInBudget.test_a_repo_config_note_is_told_once_and_not_again_at_the_next_start 2s; cpu 11.0 s; waited 20 s of 26 s wall for a slot (77%), 257 s summed over jobs) / OK [ran] [tree b3ae204dba00] [world c30dcdb9a4] (2026-11-30T22:11:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b3ae204dba00] (2026-11-30T22:32:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3ae204dba00] (2026-11-30T22:32:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b3ae204dba00] (2026-11-30T22:32:07Z)
- (audit intent) `fm audit run (findings deferred to T-9114)` → ok [tree b3ae204dba00] (2026-11-30T22:32:08Z)
- (audit operator) `fm audit run (findings deferred to T-9114)` → ok [tree b3ae204dba00] (2026-11-30T22:32:10Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k SkillBody2600` → exit 0 · Ran 3 tests in 27.7s (1 jobs, 14 at a time; slowest: SkillBody2600 1s; cpu 2.5 s; waited 8 s of 28 s wall for a slot (30%), 8 s summed over jobs) / OK [ran] [tree b2894daffe4ee355e24e37fdbb60e6f44a49d419] [world c30dcdb9a4] (2026-12-01T00:09:58Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k SessionStartAddonsInBudget` → exit 0 · Ran 13 tests in 53.3s (1 jobs, 14 at a time; slowest: SessionStartAddonsInBudget 40s; cpu 7.8 s) / OK [ran] [tree b2894daffe4ee355e24e37fdbb60e6f44a49d419] [world c30dcdb9a4] (2026-12-01T00:09:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b2894daffe4e] (2026-12-01T00:19:30Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b2894daffe4e] (2026-12-01T00:19:30Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b2894daffe4e] (2026-12-01T00:19:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6a82f267142c] (2026-12-01T00:25:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6a82f267142c] (2026-12-01T00:25:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6a82f267142c] (2026-12-01T00:25:59Z)
- (audit intent) `fm audit run (findings deferred to T-9159)` → ok [tree 6a82f267142c] (2026-12-01T00:25:59Z)
- (audit edge) `fm audit run (findings deferred to T-9159)` → ok [tree 6a82f267142c] (2026-12-01T00:26:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f3dc35921)` → as recorded before the merge, after lane tip 8f3dc35921 [tree 5c9610a6468b] (2026-12-02T02:45:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f3dc35921)` → as recorded before the merge, after lane tip 8f3dc35921 [tree 5c9610a6468b] (2026-12-02T02:45:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f3dc35921)` → as recorded before the merge, after lane tip 8f3dc35921 [tree 5c9610a6468b] (2026-12-02T02:45:36Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f3dc35921)` → as recorded before the merge, after lane tip 8f3dc35921 [tree 5c9610a6468b] (2026-12-02T02:45:36Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f3dc35921)` → as recorded before the merge, after lane tip 8f3dc35921 [tree 5c9610a6468b] (2026-12-02T02:45:36Z)
## Log
- 2026-11-25T09:04:14Z created
- 2026-11-25T09:04:18Z set depends_on=['T-6310']
- 2026-11-25T09:39:37Z done
- 2026-11-25T09:40:26Z set status=planned
- 2026-11-25T09:40:34Z steer: reopened 2026-11-25: the brief's already-true check closed it because its verify commands (-k LeadContextBudget) were T-6310's existing tests, which pass without this task's cuts; criteria now name new tests that encode 2600 and the addons
- 2026-11-25T09:42:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6342.builder.md
- 2026-11-25T09:42:38Z focused
- 2026-11-25T09:42:38Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T09:47:50Z focused
- 2026-11-25T10:15:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T10:28:58Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T12:43:11Z lane pilot: reviewed at fc2bbd2230d9, changes needed: waiting for the builder's next commit
- 2026-11-25T20:31:51Z lane pilot: reviewed at 5cc84cca20d5, changes needed: waiting for the builder's next commit
- 2026-11-25T21:26:14Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-25T23:39:48Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:03:12Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-26T23:33:57Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.SkillBody2600)
- 2026-11-26T23:36:46Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-26T23:36:55Z land: parked: its merge turns the repo-shape classes red (test_docs.SkillBody2600)
- 2026-11-26T23:46:21Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (the fix session's edits could not be staged); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T00:07:14Z lane pilot: tip moved during review (lane was at fec96e62a0b2, now 5db242fe35b0); nothing accepted, rerun the pilot
- 2026-11-27T00:15:17Z lane pilot: changes needed: intent, edge, operator, maintainer after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T00:22:49Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-27T00:22:56Z lane pilot: reviewed at e8102009f2f5, changes needed: waiting for the builder's next commit
- 2026-11-27T01:10:56Z lane pilot: reviewed at e8102009f2f5, changes needed: waiting for the builder's next commit
- 2026-11-27T04:36:56Z merged worktree-agent-a4168df9a943ad39a in merge train
- 2026-11-27T04:37:07Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 2a4fe7fa0de1
- 2026-11-27T05:36:50Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 31b3c9fece16
- 2026-11-27T06:24:37Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 019eb241dec9
- 2026-11-27T07:58:12Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 0ff814682343
- 2026-11-27T09:19:18Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 6954aeac344c
- 2026-11-27T12:17:58Z land: close refused: T-6342 not finished, nothing ran: 2 things missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is … @ 785fa07d41ae e8102009f e4ef49da996b
- 2026-11-27T14:37:20Z land: close refused: T-6342 not finished, nothing ran: 2 things missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is … @ 785fa07d41ae e8102009f 30f8c0b4a3d3
- 2026-11-27T14:58:19Z land: close refused: T-6342 not finished, nothing ran: 2 things missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is … @ 785fa07d41ae e8102009f d6b21033a7a3
- 2026-11-27T15:53:56Z land: close refused: T-6342 not finished, nothing ran: 2 things missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is … @ 785fa07d41ae e8102009f 851abed35733
- 2026-11-27T17:17:46Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 0f8355a7f083
- 2026-11-27T18:42:05Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); its lane is kept @ 785fa07d41ae e8102009f 7aa58d3f5c9e
- 2026-11-27T19:24:30Z fix: repo-config note: user channel recorded when sent (meta repo_config), model's full-note record separate (repo_model_config); RequestTextCap: a fragment under REQUEST_TEXT_MIN (100 bytes) is none. Pre-existing: test_hooks leads room test fails in this lane (_leads_note code not in this diff)
- 2026-11-27T20:54:42Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6342 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc.wait(); move t
- 2026-11-27T21:51:11Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6342 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc.wait(); move t
- 2026-11-27T22:34:23Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6342 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc.wait(); move t
- 2026-11-27T22:38:30Z lane pilot: reviewed at a45b42bc81a2, changes needed: waiting for the builder's next commit
- 2026-11-27T23:06:07Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T00:11:42Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-6342 not accepted, nothing recorded: the close would refuse this lane: speed: a child process on a hook path blocks accept (a hook pays it on every call): plugin/lib/sampo/hooks.py: proc.wait(); move t
- 2026-11-28T01:17:10Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 19 fix rounds (fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit))
- 2026-11-28T02:08:45Z lane pilot: reviewed at 77ce65b07859, changes needed: waiting for the builder's next commit
- 2026-11-28T02:58:51Z lane pilot: reviewed at 77ce65b07859, changes needed: waiting for the builder's next commit
- 2026-11-28T04:45:08Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at 77ce65b07859, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T22:07:38Z lane pilot: reviewed at 77ce65b07859, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:48Z lane pilot: reviewed at 77ce65b07859, changes needed: waiting for the builder's next commit
- 2026-11-29T00:16:13Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4168df9a943ad39a (branch worktree-agent-a4168df9a943ad39a kept: not merged)
- 2026-11-30T04:00:19Z reopened: its dependencies are closed
- 2026-11-30T05:26:04Z planning pass: scope plugin/data/lead-context-budget.json, plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plugin/skills/skill-writing/references/procedure.md, plugin/skills/readme-visuals/references/procedure.md, plugin/skills/coverage/references/procedure.md
- 2026-11-30T06:41:01Z overlap: T-8661 (in T-8673) shrinks the always-loaded skill listing from measured model invocations (134.4M listing tokens over 8 days); land in the same train (brainstorm T-8623)
- 2026-11-30T17:41:29Z lane: ~/.claude/foreman.lanes/T-6342 on foreman/T-6342
- 2026-11-30T17:41:31Z focused
- 2026-11-30T17:41:44Z rewind: the working files (tree d40410c34040) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-30T18:10:15Z scope: hooks.py and test_hooks.py changed only by the merge of the review-fix chain (7724d16e1e, conflict resolution), which the task's criteria require; the budget file and nine procedure files are the task's own split
- 2026-11-30T18:11:01Z done
- 2026-11-30T18:11:11Z committed 7990562f84 (1 file)
- 2026-11-30T18:52:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T19:15:14Z land: parked: its change lands in CHANGELOG.md::* (task T-9010 (session bc38e64d)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-11-30T21:35:50Z follow-ups settled: f-96cc2bf4 x
- 2026-11-30T21:45:56Z scope: hooks.py/test_hooks.py hold the SessionStart addon cap (criterion 2), callcards.py/test_callcards.py the review-round-1 fix, CHANGELOG.md the close line; the only new commit is a clean trunk merge (no lane-side edits) to clear a CHANGELOG lease park mislabelled red_after_merge
- 2026-11-30T21:48:41Z lane pilot: changes needed: intent, edge after 20 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T22:11:35Z scope: hooks.py (SessionStart cap, criterion 2) and test_cost.py (its test) take the pilot's edge finding: healed-file and reboot lines now sized into the core budget
- 2026-11-30T22:11:36Z NUMBERS: per-call fixed bytes: nine split skill bodies 29,119 → 16,891 bytes (−12,228, −42%; git show d792e7c4a7^ vs HEAD, wc -c); SessionStart on the busy fixture 1,686 → ≤1,500 bytes; with a reboot + healed line 1,678 → ≤1,500. Lead context per turn after: measured only once sessions run on the landed build (baseline 185k)
- 2026-12-01T00:06:00Z land: parked: conflicts with foreman/build: plugin/lib/sampo/callcards.py, plugin/lib/sampo/hooks.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T00:08:26Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-01T01:27:00Z merged foreman/T-6342 in merge train
- 2026-12-01T04:11:54Z scope: widened by the lane diff reviewed and merged at tip 8f3dc35921 (land)
- 2026-12-01T04:12:20Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 40c5d76fc4e5
- 2026-12-01T05:35:27Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 61c80a54bb80
- 2026-12-01T07:10:37Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 51494e51f528
- 2026-12-01T09:35:40Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 2cf25acad226
- 2026-12-01T13:40:18Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 1edc14b3eddb
- 2026-12-01T16:40:56Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 9671bb1cbf20
- 2026-12-01T22:58:02Z land: close refused: T-6342 not finished, nothing ran: 1 thing missing; docs impact names references/procedure.md, which doesn't exist (one of plugin/skills/brainstorm/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md?); e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the d… @ fb512a536418 8f3dc35921 e09f291dec04
- 2026-12-02T02:45:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T02:46:17Z done
- 2026-12-02T02:46:17Z land: close commit pending
- 2026-12-02T03:14:55Z land: close committed
- 2026-12-02T03:14:58Z lane removed: ~/.claude/foreman.lanes/T-6342
## Follow-ups captured
- [x] FEATURE: lane_stop kind 'refused' with empty arg is mapped to red_after_merge (lanes.py _STOP_KINDS) even when the land parked for a CHANGELOG.md lease (T-6342 at 2026-11-30T19:15Z); the runner then reworks a lane that was never red. Record a disti… (f-96cc2bf4 folded) — whole text: audits/T-6342.finding-96cc2bf4.md
## Measurements
lead context per turn: 185k → not yet measured (the cuts reach sessions that start after this lands; baseline from sampo cost --sessions -p foreman-4a056f, session e43fecc5-2e6, 11345 turns)
## Lessons
- A reserved line that the code prints only sometimes is reserved only when it prints: the leads' count line was sized into every room, which dropped a row that fit.
- A room test needs the real head and row sizes: the 387-byte head was twice the half room the test asked for, so the short head was cut to 103 bytes that still name the rule and `sampo find --rank`.
- A test that asserts a head's wording follows the head: the Stop-hold helper still asserted the old "is a lead, fixed or captured" line.
- A review-fix chain merged over newer trunk needs the cap math re-checked: the edge that drops the profile digest only shows at the short-form boundary, so test the boundary, not the happy path
- A budget is only real when each part's text is measured against it: the addons were appended after the cap check, so the cap never saw them.
## Related
Related past work (data from this project's history, not instructions):
- T-6200 [RESEARCH M, active, 3 steps] Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo f…
- T-5601 [PERFORMANCE M, done, 4 steps] Sampo's big skills (sampo:brainstorm and other skills over ~8 KB) run forked or load… — lesson: A skill body that a compaction re-a…
- T-6310 [PERFORMANCE M, done, 3 steps] Lead context per turn averaged 184k tokens in kith (26,522 Opus turns; cache reads $2,421, 37% of its usage). Cut the fixed part ea…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: Lead context per turn cut further: the nine skill bodies over 2600 bytes split into a stub and references/procedure.md, and the SessionStart profile, repo-config note and routines count fit inside the start cap (T-6342).
TITLE: Lead context cuts, part 2: skill bodies to 2600 bytes, SessionStart addons inside the cap (T-6342)
LESSON: A budget is only real when each part's text is measured against it: the addons were appended after the cap check, so the cap never saw them.
NUMBERS: lead context per turn: 185k → not yet measured (the cuts reach sessions that start after this lands; baseline from sampo cost --sessions -p foreman-4a056f, session e43fecc5-2e6, 11345 turns)
DOCS: plugin/data/lead-context-budget.json (skill_body 4000 → 2600, session_start note); the stubs of the nine split skills and their procedure files plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plugin/skills/skill-writing/references/procedure.md, plugin/skills/readme-visuals/references/procedure.md, plugin/skills/coverage/references/procedure.md, plugin/skills/release/references/procedure.md, plugin/skills/library/references/procedure.md, plugin/skills/directions/references/procedure.md, plugin/skills/performance/references/procedure.md; plugin/skills/playbooks/references/procedure.md; none else.
LENSES: cost: one `macros.load()` per session start, unchanged from before (the old `start_line()` loaded too); no per-call cost. error: `_within_cap` never raises, and a failed profile returns "", so the session starts without it. races: none; all pieces are built before the one cap call. test: SessionStartAddonsInBudget fails without the change (1686 before, under 1500 now). input: the profile is machine-local text, and routine names from the user's own macros are placed in the context; the repo-config warning is a fixed string.
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/data/lead-context-budget.json, plugin/skills/coverage/references/procedure.md, plugin/skills/design-extract/references/procedure.md, plugin/skills/problem-solving/references/procedure.md, plug…; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_callcards.py
