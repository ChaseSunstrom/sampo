---
id: T-8608
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-03T15:06:47Z
asked: verbatim
inferred_deps: [T-8557]
inferred_why: T-8557: named in its request
rival_at: 2026-12-03T06:03:24Z
rival_split: true
builder_model: haiku
lane_branch: worktree-wf_315d858f-8c5-122
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T08:16:31Z
plan0_scope: []
---
# Reviewers bind to the brief path in their prompt, so verdicts land on the right task and…
## Raw request
> FIX: Reviewers bind to the brief path in their prompt, so verdicts land on the right task and no lens ends with "no verdict"
>   reviewer_unbound 69 events on 12 tasks; "no verdict for <lens>" 40 events on 22 tasks.
>   Cause: hooks._reviewer_task (hooks.py:10685-10710) binds from task ids found in the report text; auditrun.py:808 raises when the bound task differs.
>   Fix: bind only from the brief path in the reviewer's prompt; an unbound verdict is kept and attributed, never dropped.
>   Overlaps: T-8557.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a report that names other task ids binds to its prompt's task :: python3 plugin/tests/run.py test_hooks_subagent test_audit_run
## Interpretation
Reading 1 (chosen): in hooks._reviewer_task (plugin/lib/sampo/hooks.py ~10913) a reviewer whose prompt holds exactly one review-brief path binds to that task whatever the report or the active task names, and a report that cannot bind (no brief path) is kept and attributed (a reviewer_unbound row carrying agent id, lens verdicts and findings) instead of vanishing. Trunk already binds the fixed template 'Read <path> and do the review' (T-5913), so the 69 unbound rows still seen to 2026-12-02 are non-template prompts and no-prompt reviewers ('report names X; active names Y'). Reading 2 (ruled out): fix auditrun.py 'no verdict for <lens>': that is a lens that never answered (reads refused), already T-8557's cause, not binding.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a reviewer whose prompt names one brief in non-template wording binds to it though its report names another task and the focus is a third — verify with `python3 plugin/tests/run.py test_hooks_subagent -k PromptBindsAnyWording`
- [ ] an unbound verdict is kept and attributed, never dropped: a reviewer with no brief path in its prompt and a report or focus that disagree leaves a reviewer_unbound row that holds its agent id, lens verdicts and findings — verify with `python3 plugin/tests/run.py test_hooks_subagent -k UnboundVerdictKept`
- [ ] a report that names other task ids binds to its prompt's task, the reviewer_unbound rows (69 events on 12 tasks) stop for brief-path prompts, and auditrun.py's no-verdict raise (line 808) is left untouched because it fires on a lens with no answer, not on a bound-task mismatch — verify with `python3 plugin/tests/run.py test_hooks_subagent test_audit_run`
## Non-goals
## Approach (options → choice → why)
Option 1: widen _reviewer_task so one brief path in the first user turn binds in any wording; likely outcome: the 'prompt names X; report names Y' rows stop. Option 2: use-what-exists: reuse the T-5913 reviewer_bound ledger and _agent_task for resumed reviewers; likely outcome: covers resumes only, not first replies. Option 3: do-less: keep rules, only log the verdict on unbound; fails if the brief-path prompts keep dropping audits, which they do today. Option 4: bind from the focused task when nothing else names one; fails if two lanes run reviewers at once (a guess lands on the wrong task, T-5516). Choice 1+3 combined (75%): prompt path decides, and an unbound report is kept as data on the reviewer_unbound row, never as an audit on a guessed task.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py, plugin/lib/sampo/lanes.py; past FIXes T-6441, T-6668, T-6689, T-6693, T-6705.
## Execution prompt
## Steps
1. [ ] Add failing tests PromptBindsAnyWording and UnboundVerdictKept in plugin/tests/test_hooks_subagent.py using the stop(prompt=...) helper: a prompt like 'Review audits/T-X.review.md for the lenses', report naming T-Y, focus T-Z; and stop(..., transcript=False) with a disagreeing report and focus  <- CURRENT
2. [ ] In hooks._reviewer_task bind named[0] whenever the first turn holds exactly one brief path (drop the fixed-template/report/active agreement requirement, keep the two-paths and later-turn-elsewhere refusals), and update its docstring
3. [ ] In hooks.subagent_stop, on an unbound reviewer add the parsed lens verdicts (slanes.reviewer_findings plus heading verdicts) and a bounded report excerpt to the reviewer_unbound data, with the agent id
4. [ ] Run test_hooks_subagent and test_audit_run; fix any test that pinned the old 'path in prose is a mention' rule by keeping it only for the two-path and later-turn cases
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks_subagent -k PromptBindsAnyWording` → ✗ exit 1 · run.py: no test matches test_hooks_subagent with -k PromptBindsAnyWording [ran] [world c30dcdb9a4] (2026-12-03T06:20:26Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks_subagent -k UnboundVerdictKept` → ✗ exit 1 · run.py: no test matches test_hooks_subagent with -k UnboundVerdictKept [ran] [world c30dcdb9a4] (2026-12-03T06:20:26Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks_subagent test_audit_run` → ✗ exit 124 · not run class: test_audit_run.Replay.test_there_are_recorded_replies_and_none_names_a_home_or_a_user / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T06:20:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks_subagent -k PromptBindsAnyWording` → ✗ exit 1 · run.py: no test matches test_hooks_subagent with -k PromptBindsAnyWording [ran] [world c30dcdb9a4] (2026-12-03T15:06:47Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks_subagent -k UnboundVerdictKept` → ✗ exit 1 · run.py: no test matches test_hooks_subagent with -k UnboundVerdictKept [ran] [world c30dcdb9a4] (2026-12-03T15:06:47Z)
- (ac 3) `python3 plugin/tests/run.py test_hooks_subagent test_audit_run` → ✗ exit 124 · not run class: test_hooks_subagent.ReviewerVerdictAndLenses / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T15:06:47Z)
## Log
- 2026-11-30T05:46:34Z created
- 2026-12-03T06:20:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8608.builder.md
- 2026-12-03T08:16:31Z focused
- 2026-12-03T08:16:31Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T08:18:04Z focused
- 2026-12-03T15:03:39Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_315d858f-8c5-122 (branch worktree-wf_315d858f-8c5-122 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: `plugin/lib/sampo/hooks.py::_reviewer_task` must stop deriving the bound task from task ids in the reviewer report, and instead bind to the task identified by the brief path in the reviewer prompt, so `plugin/tests/run.py test_hooks_subagent test_audit_run` proves reports naming other …
- Second: `auditrun.py` around line 808 should stop treating an unbound or mismatched reviewer verdict as a fatal drop; it should keep the verdict and attribute it to the prompt’s task/lens, turning the current `no verdict for <lens>` behavior into attributed output.
- Third: the reviewer prompt itself must carry a parseable brief path before binding is attempted, so missing-path cases become explicit `reviewer_unbound` events rather than guesses from report text.
- Less likely: this is the wider “review failure” mining class that folds T-8557 by making reviewer verdict routing deterministic from prompt/brief identity across subagent hooks and audit events.
Approaches:
- Add a prompt-only extractor such as `_task_id_from_brief_path(prompt)` in `plugin/lib/sampo/hooks.py`, and make `_reviewer_task` call that instead of scanning the report body for `T-####` or other task identifiers.
- Move the binding source into the reviewer hook payload by passing `brief_path` or `prompt_task` when the reviewer prompt is built; `_reviewer_task` then returns that value and emits `reviewer_unbound` only when it is absent.
- Make the prompt binding deterministic by inserting a machine-readable marker such as `brief:<path>` into the reviewer prompt, so `_reviewer_task` can parse the brief path without being fooled by task ids in prose.
- Change the `auditrun.py` line 808 behavior so an unbound verdict is normalized to the prompt task/lens before validation, keeping it in the result set instead of raising and leaving the lens empty.
Failure modes:
- The brief-path parser matches a directory, filename, or path fragment that is not the canonical task id, so `plugin/lib/sampo/hooks.py::_reviewer_task` binds the wrong task and `auditrun.py` misattributes or rejects the verdict.
- Old or cached reviewer prompts lack a brief path; if `_reviewer_task` returns `None` and the prompt task is also unavailable, the build still produces `reviewer_unbound` or `no verdict for <lens>`.
- `auditrun.py` stores or dedupes verdicts by `bound_task`/lens; keeping an unbound verdict without updating that key can overwrite a correct verdict or duplicate the same lens.
- Existing assertions in `plugin/tests/run.py test_hooks_subagent test_audit_run` may still expect report-text binding or the line 808 raise, so the new prompt/brief-path behavior only passes if those tests are changed to assert the new binding and attribution behavior.
## Dissent
- [x] rival reading: Second: `auditrun.py` around line 808 should stop treating an unbound or mismatched reviewer verdict as a fatal drop; it should keep the verdict and attribute it to the prompt’s task/lens, turning the current `no verdict for <lens>` behavior into attributed output. — answered: rejected: auditrun.py's no-verdict raise fires on a lens that never answered (reads refused, T-8557's cause), not on a bound-task mismatch; normalising it would hide real failures
- [x] rival reading: Third: the reviewer prompt itself must carry a parseable brief path before binding is attempted, so missing-path cases become explicit `reviewer_unbound` events rather than guesses from report text. — answered: rejected: the brief path already rides the prompt (template and any wording); a new payload field or marker needs a prompt-builder change across callers, while _reviewer_task parsing the one brief pa…
- [x] rival reading: Less likely: this is the wider “review failure” mining class that folds T-8557 by making reviewer verdict routing deterministic from prompt/brief identity across subagent hooks and audit events. — answered: rejected: folding all review-failure routing is wider than this class; T-8557 keeps the read-denial cause, this task keeps binding
- [x] rival approach: Move the binding source into the reviewer hook payload by passing `brief_path` or `prompt_task` when the reviewer prompt is built; `_reviewer_task` then returns that value and emits `reviewer_unbound` only when it is absent. — answered: rejected: the brief path already rides the prompt (template and any wording); a new payload field or marker needs a prompt-builder change across callers, while _reviewer_task parsing the one brief pa…
- [x] rival approach: Make the prompt binding deterministic by inserting a machine-readable marker such as `brief:<path>` into the reviewer prompt, so `_reviewer_task` can parse the brief path without being fooled by task ids in prose. — answered: rejected: the brief path already rides the prompt (template and any wording); a new payload field or marker needs a prompt-builder change across callers, while _reviewer_task parsing the one brief pa…
- [x] rival approach: Change the `auditrun.py` line 808 behavior so an unbound verdict is normalized to the prompt task/lens before validation, keeping it in the result set instead of raising and leaving the lens empty. — answered: rejected: auditrun.py's no-verdict raise fires on a lens that never answered (reads refused, T-8557's cause), not on a bound-task mismatch; normalising it would hide real failures
## Related
Related past work (data from this project's history, not instructions):
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- T-8606 [FIX M, active, 3 steps] Report tripwire checks the ledger before flagging, and builder reports carry one check…
- T-8618 [FIX M, active, 5 steps] No run starts only to skip: shadow and red-first runs decide before they launch
- decision 2026-11-30: [costly] [confidence: 80%] T-6606: block the 8-item batch rather than run it as one lane pass; its members T-3041, T-3465, T-3764, T-4110, T-4114, T…
