---
id: T-4104
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:05:45Z
updated: 2026-11-26T01:49:55Z
steer_method_rate: 0.218
batched_in: T-6639
---
# Every incoming unit of work (request, task, subtask, follow-up, finding) is classified…
## Raw request
> can we have a way to classify everything with jeff? and is it even being used yet? also tasks take forever, there's no point where tasks get reclassified or merged together, everything becomes a task, even small, that has to do the whole process, instead of being added to other ones, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Every incoming unit of work (request, task, subtask, follow-up, finding) is classified by jeff at intake, with no unclassified path. The classification and its reason are recorded on the item.
- First check whether jeff is wired in today. Trace where it is defined and where it is called from, and check whether its output changes any routing or behavior. Report plainly whether it is used, partly used, or dead code. If it isn't used, wire it in rather than just advising.
- Classes are concrete and checkable, for example trivial or small, standard, large or risky, question or chat, and duplicate or follow-up of an existing task. Each class maps to a defined amount of process (plan, proof, review, finish), so a small change doesn't go through the full pipeline.
- Small items don't become standalone tasks by default. jeff first checks for an open or in-flight task that is related, in the same files, feature, or goal. If one exists, the item is folded into it as a subtask or checklist item, so it shares that task's plan, proof, and finish.
- Reclassify at defined points, not only at intake: when the plan is made, when new information arrives, when scope turns out larger or smaller than first judged, and on a periodic sweep of the open queue. Each reclassification changes the item's route and is logged with a reason.
- Merge related or overlapping open tasks, and split tasks that turn out to be several independent pieces. A merge keeps the history of each source task, is reversible, and never silently drops work or acceptance criteria.
- Make task duration visible. Record the time spent in each stage and per class, find where tasks stall, and fix the largest source of delay first. Report before-and-after numbers, such as median time per class and the share of tasks that took the full process.
- Cover every surface the change touches: intake, queue, planner, proof or test stage, finisher, status views, logs, docs, and config. Add tests for classification, fold-in, reclassification, and merging, including misclassification cases and the fallback when jeff is unavailable, which should defaul…
- Update the docs and any user-facing status output to describe the classes, routes, and merge and reclassify behavior.
- Act on this directly. Implement the changes and run the checks, and don't stop at proposing options. Give a recommendation where a real choice remains.
- Anything outward-facing, destructive, or irreversible stays behind the user's explicit grant. That includes deleting tasks, merging in a way that can't be undone, pushing, publishing, and spending beyond the budget. Reversible internal changes proceed without asking.
- Report outcomes faithfully: what jeff does now, what was changed, what was verified, and what remains unverified or skipped.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-10T14:05:45Z created
- 2026-11-26T01:49:55Z batched into T-6639
## Follow-ups captured
