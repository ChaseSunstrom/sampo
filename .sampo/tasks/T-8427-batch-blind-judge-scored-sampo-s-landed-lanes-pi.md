---
id: T-8427
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/agents/fm-fixer.md, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:02Z
updated: 2026-11-30T08:42:33Z
asked: derived
batch: [T-7536, T-7544]
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_fix, python3 -m unittest plugin.tests.test_lanepilot_trigger]
---
# Batch: Blind judge scored Sampo's landed lanes…; Pilot fixer runs with Bash denied (lane…
## Raw request
> T-7536: Blind judge scored Sampo's landed lanes 5.8 of 10 against plain Claude Code's 8.0 on 5 tasks (research native-bench-2026-11-27): the pilot accepted a lane that skipped a brief step (T-6495, placebench untouched), one whose next runner pass crashed (T-7148, fixed later by T-7284) and one naming the wrong path (T-6239). Make the pilot's review check each brief step has its change and test, and run the changed loop once, so these classes fail review
> T-7544: Pilot fixer runs with Bash denied (lanepilot.fix_rules), so it edits blind and can answer an intent finding by rewording: on T-6495 the review found the child verb unused, the fixer changed only the docstring to call it advice, and the low-effort re-review accepted. Give the fixer a confined test runner (the lane's own test command only), and make a re-review fail an intent finding answered by comments or docs alone
## Interpretation
Reading 1: do T-7536, T-7544 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8427. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7536: Blind judge scored Sampo's landed lanes 5.8 of 10 against plain Claude Code's 8.0 on 5… works — verify with `python3 plugin/tests/run.py test_pilot_review_steps`
- [ ] T-7544: Pilot fixer runs with Bash denied (lanepilot.fix_rules), so it edits blind and can… works — verify with `python3 plugin/tests/run.py test_fixer_runner`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add a brief-step coverage check and a changed-loop run to the existing pilot review, reusing the lane's own test command for the fixer. fails if: the review has no access to the brief's step list. 2. new separate review agent for coverage. fails if: it doubles review cost and still rereads only the diff. 3. do less: require only that the fixer runs the lane's test command, with no step check. likely outcome: the skipped-step class still passes review. Choice 1 (60%): the brief and the diff are already in review, so the check is cheap and covers the three landed-lane failure classes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-7536: Blind judge scored Sampo's landed lanes 5.8 of 10 against plain Claude Code's 8.0 on 5…  <- CURRENT
2. [ ] T-7544: Pilot fixer runs with Bash denied (lanepilot.fix_rules), so it edits blind and can…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:02Z created
- 2026-11-30T06:05:17Z data: 913 of 941 fix rounds ran no test; 723 of 955 were followed by another changes_asked (mine 2026-11-30)
- 2026-11-30T06:55:25Z overlap: 723 of 955 fix rounds were followed by another changes_asked; T-8683 and T-8687 (in T-8690) give the next round the claim table and the dead ends (brainstorm T-8623)
- 2026-11-30T08:42:14Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:42:33Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/agents/fm-fixer.md, plugin/tests/test_lanepilot_fix.py
## Follow-ups captured
