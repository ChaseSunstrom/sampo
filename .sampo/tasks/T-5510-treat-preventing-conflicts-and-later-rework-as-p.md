---
id: T-5510
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T01:50:15Z
updated: 2026-11-27T03:39:02Z
steer_method_rate: 0.218
done_in: T-6611
---
# Treat preventing conflicts and later rework as part of the task itself. Before declaring…
## Raw request
> and preventing conflicts/fixes that need done, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat preventing conflicts and later rework as part of the task itself. Before declaring any piece of work done, check that it won't force a follow-up fix.
- Before editing, look at the current state of the target: uncommitted changes, the branch's divergence from its base, and files other sessions or people may be touching. Don't overwrite or clobber work you haven't read.
- Keep changes scoped and minimal so they overlap as little as possible with parallel work. Avoid drive-by reformatting, renames, or unrelated edits in shared files.
- Sync with the base branch as often as the workflow allows (fetch, then rebase or merge, as the project does it). Resolve conflicts locally and verify the result, rather than leaving them for the user or a reviewer.
- Find every surface a change touches before making it: callers, imports, types, configs, migrations, generated files, lockfiles, tests, docs, and changelogs. Update them in the same change so nothing is left broken or stale.
- Run the project's build, type check, linter, and tests before finishing. Fix any failures the change caused instead of deferring them. Report plainly any failure you couldn't fix, and any check you skipped.
- Anticipate known breakage: API or schema changes, dependency version bumps, and lockfile or generated-file merge conflicts. Handle them proactively, and flag anything that needs a coordinated change.
- Fix the root cause when you find a defect, then look for the same pattern elsewhere in the codebase, so it doesn't resurface as another fix later.
- Keep outward or irreversible actions (force-push, pushing to shared branches, deleting branches or files, publishing) behind explicit user approval. Do the local prevention work without asking.
- At the end, report what you checked, what conflicts or fixes you prevented, and any remaining risks.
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
- 2026-11-22T01:50:15Z created
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
