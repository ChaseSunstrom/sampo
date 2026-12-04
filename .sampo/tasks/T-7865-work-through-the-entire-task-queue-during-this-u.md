---
id: T-7865
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-29T05:17:25Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Work through the entire task queue during this unattended run; finishing every queued…
## Raw request
> I want atleast all of the queue done before I wake up, not just like 10 tasks that were actually just fixes for previous tasks breaking things, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Work through the entire task queue during this unattended run; finishing every queued task is the target, not stopping after a handful.
- Count progress only by queued tasks completed; fix-ups for breakage you introduced do not count as progress.
- Before marking any task done, run the full existing test suite, build and lint, not just tests for the changed area, so regressions are caught inside that task.
- Do not move to the next task while anything the current task broke is unresolved; fix it inside the same task rather than opening a follow-up "fix" task.
- Add or update tests for each task's new behaviour and for any regression found, so the same breakage cannot recur in later tasks.
- Check each change against every surface it touches (callers, configs, docs, migrations, CLI/API contracts) before committing, to prevent knock-on breakage.
- Keep each task's changes scoped to that task; avoid opportunistic refactors that risk breaking other work in the queue.
- If a task is blocked (missing credentials, ambiguous spec, needs a user decision), record why in the queue or log and move on to the next task instead of stalling or guessing.
- Do not take outward-facing, destructive or irreversible actions (pushing to shared remotes, deploying, deleting data, publishing) without the user's existing grant; queue them for the user's review instead.
- At the end of the run, leave a summary listing completed tasks, blocked or skipped tasks with reasons, any regressions found and fixed, and the final test/build status.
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
- 2026-11-29T05:17:25Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
