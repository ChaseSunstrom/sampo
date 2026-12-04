---
id: T-8910
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:22Z
updated: 2026-12-03T06:43:45Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
builder: 2026-12-03T06:43:45Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# The lead edits a plan before approving it
## Raw request
> FEATURE: The lead edits a plan before approving it
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Kiro and Cursor plan mode. hooks.py:3623 plan mode writes plans only; an L plan is approved or refused whole. A plan edit (a step, a criterion) is recorded with its reason, and approval applies to the edited plan.
> DONE-WHEN: an edited plan keeps its edits through approval and the story names what changed :: python3 plugin/tests/run.py test_hooks -k plan_edit_approve
## Interpretation
Reading 1 (chosen): before a planned L task is approved, the lead can reword or remove a step or a criterion with a stated reason (--why on sampo task step/ac edit and rm); each edit is a plan_edit ledger event, the approval (task set approved=true) keeps the edited plan, records how many edits it covers, and sampo task show ID --story names each change in its Plan chapter. Reading 2 (ruled out): a new plan-edit verb or a plan-diff/versioning store, because step edit and ac edit already change the plan and log old to new in the Log; only the reason, the story line and the approval link are missing.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an L plan edited with a reason (step edit and ac edit with --why) then approved keeps both edits, and its story names each change and the approval — verify with `python3 plugin/tests/run.py test_hooks -k plan_edit_approve`
- [ ] step edit without --why still works and the existing step edit and story tests stay green — verify with `python3 plugin/tests/run.py test_hooks -k step`
## Non-goals
## Approach (options → choice → why)
Option 1: add --why to task step and task ac (edit/rm), emit a plan_edit ledger event {kind, n, action, old, new, why} in cli.task_step and task_ac, add plan_edit and plan_approved to recall.CHAPTERS Plan, and have task set approved=true emit plan_approved {edits: N} counting plan_edit events for the task; likely outcome: small, about 40 lines in cli.py plus recall.py, edits survive approval because approved is a meta key nothing clears. Option 2: use-what-exists: the Log line 'step n text: old to new' written by edit_step/edit_ac already records edits; story could just read the Log; likely outcome: no reason recorded and story still silent on approval, so DONE-WHEN is not met. Option 3: do-less: only add --why text into the existing step_reword/ac_edit event data; fails if: step_reword sits in the Steps chapter, so the story would not name it as a plan change before approval and the approval would not say it covers the edits. Option 4: new verb sampo task plan-edit with a full plan snapshot and diff; fails if: it duplicates step/ac edit, touches the plan JSON schema and is L-sized for one rival-feature line. Choice 1 (80%): smallest change that gives reason, approval link and story line.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_hooks.py: class PlanEditApprove(HookCase), test_plan_edit_approve_keeps_edits_and_story_names_them: an L task with focus=False, sampo task step ID edit 1 'new' --why 'because', sampo task ac ID edit 1 'new text' --why 'because', task set ID approved=true; assert the step text and criterion kept, and sampo task show ID --story prints plan_edit lines with the why and a plan_approved line; run it red  <- CURRENT
2. [ ] In plugin/lib/sampo/cli.py add --why to the step and ac parsers (near line 11940) and, in task_step (edit and rm, near line 5983) and task_ac (edit and rm), log a plan_edit event via c.log_event with kind, n, action, why and the new text; keep the existing step_reword, step_remove and ac_edit events
3. [ ] In task_set (cli.py near line 5836) when approved=true is set, count the task's plan_edit events and log plan_approved with edits=N; in plugin/lib/sampo/recall.py add plan_edit and plan_approved to the Plan entry of CHAPTERS (line 1485) so story lists them with the why (why is already in _KEYS)
4. [ ] Run the new test green, then python3 plugin/tests/run.py test_hooks -k step and test_recall to check nothing else moved; document --why in the step and ac help text
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks -k plan_edit_approve` → ✗ exit 1 · run.py: no test matches test_hooks with -k plan_edit_approve [ran] [world c30dcdb9a4] (2026-12-03T06:42:57Z)
## Log
- 2026-11-30T16:44:22Z created
- 2026-12-03T06:43:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8910.builder.md
## Follow-ups captured
