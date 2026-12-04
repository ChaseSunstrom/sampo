---
id: T-7034
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-27T00:28:40Z
updated: 2026-12-03T07:14:00Z
asked: derived
steer_method_rate: 0.218
---
# When a task arrives that the session could do itself, do not take it on directly. Always…
## Raw request
> I don't want you to take tasks like that, I want them to always be assigned to a builder, unless you genuinely need to fix something with subagents or yourself because something is broken or will take to long to fix itself, etc. and how is the runner and pilot doing now? how much has it costed to run the pipeline for each task compared to before, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): the standing rule 'an S/M task goes to a builder lane; the lead works it itself only when something is broken or too slow, and says why' becomes checkable: when the lead focuses an S or M task on the main checkout (not in a lane), Sampo records a lead_direct ledger event and a task-log line naming the reason given with `sampo focus ID --lead-why "<reason>"`, and without a reason it prints a one-line reminder that a builder takes it (`sampo lane brief ID`). Reading 2 (ruled out): hard-refuse any main-checkout focus without a reason, because intake, hand closes and pipeline fixes legitimately focus on main and a refusal would break many existing flows and tests; the runner and cost status answers in the request are one-off reports, not code. Builder routing itself already exists (T-7031/T-7190 brief every tier), so only the say-why record and its check are missing.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A first main-checkout focus of an S task with --lead-why records a lead_direct ledger event carrying the reason and a 'lead-direct:' task-log line — verify with `python3 plugin/tests/run.py test_lead_direct -k LeadDirect`
- [ ] A main-checkout focus without --lead-why still succeeds and prints a line saying a builder takes it (sampo lane brief ID); a focus inside a lane prints none — verify with `python3 plugin/tests/run.py test_lead_direct -k LeadDirect`
## Non-goals
## Approach (options → choice → why)
Option 1: add --lead-why to `sampo focus` in plugin/lib/sampo/cli.py (cmd_focus, parser near line 12785): on a first main-checkout focus of an S/M task, log_event lead_direct with the reason and append_log 'lead-direct: <reason>'; no reason prints the reminder line in the Focus output. likely outcome: every lead-direct case is auditable from the ledger, small diff, no existing flow refused. Option 2: use-what-exists: reuse `sampo decide --cites 'user steer' --check CMD` only. likely outcome: a decision with no per-case record, so cases cannot be checked. Option 3: do-less: add one sentence to plugin/rules/sampo.md only. fails if: nothing records or checks the exception, which is the point of the steer. Option 4: refuse the focus without --lead-why. fails if: intake, hand closes and trunk fixes all focus on main, so many tests and the drive loop break. Choice 1 (75%): smallest change that makes each exception visible and countable without blocking legitimate work.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_lead_direct.py (class LeadDirect, pattern of plugin/tests/test_focus_keeps_base.py): focus T-0001 with --lead-why on main asserts ledger event lead_direct and log line; focus without it asserts the reminder text; focus in a lane worktree asserts no reminder; run it red  <- CURRENT
2. [ ] In plugin/lib/sampo/cli.py add `--lead-why` to the focus parser and in cmd_focus, when not p.lane and first_focus and the task tier is S or M, log_event(p, 'lead_direct', task=..., data={'why': why}) and append the 'lead-direct:' log line; with no why add the one-line reminder to the Focus output
3. [ ] Add one line to plugin/rules/sampo.md under Subagents: the lead works an S/M task itself only when something is broken or too slow, and names the reason with sampo focus ID --lead-why; run the new test and python3 plugin/tests/run.py test_focus_keeps_base test_focus_lock green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lead_direct -k LeadDirect` → ✗ exit 1 · run.py: no test matches test_lead_direct with -k LeadDirect [ran] [world c30dcdb9a4] (2026-12-03T07:14:00Z)
- (ac 2) `python3 plugin/tests/run.py test_lead_direct -k LeadDirect` → ✗ exit 1 · run.py: no test matches test_lead_direct with -k LeadDirect [ran] [world c30dcdb9a4] (2026-12-03T07:14:00Z)
## Log
- 2026-11-27T00:28:40Z created
- 2026-12-02T22:31:27Z reported again on 2026-11-27T05:08:05Z (K-989C3A, said 7x: proactive debugging and root-cause prevention) while open; the work goes on
## Follow-ups captured
