---
id: T-3850
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T05:44:03Z
updated: 2026-11-26T01:49:37Z
steer_method_rate: 0.218
batched_in: T-6615
---
# Treat finished, verified work as meant to be merged. Don't leave branches or PRs open…
## Raw request
> also the CC mod UI/live website update haven't been merged either, why has almost nothing been merged
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat finished, verified work as meant to be merged. Don't leave branches or PRs open once they pass, and don't let completed work pile up unmerged.
- Answer the "why" with evidence. List every open branch, PR and pending change, including the CC mod UI and the live website update. For each, state its status: unmerged, blocked, failing checks, awaiting review, conflicted, or never opened. Give the cause, not a guess.
- Cover every unmerged item, not just the two named. Check all workstreams for work that is done but unmerged, and report it in one table.
- Clear the blockers you can. Rebase and resolve conflicts, fix failing tests or lint, update docs and changelog, and re-run the full checks. Report results as they are, including failures.
- Verify each item before merging. The CC mod UI needs build, tests and a visual or functional check. The website update needs a build and a preview check, covering every page and asset it touches.
- Merge items that are verified and covered by the user's grant to merge. If no grant covers an item, present it as ready and ask once, in a batch, rather than per item.
- Treat deploying or publishing the live website as a separate outward step from merging. Don't push to production, force-push, or delete branches without explicit approval for that action. Approval for one merge doesn't extend to the next deploy.
- After merging, confirm the merge landed on the target branch, that CI is green, and that the working state matches. Then tell the user which items are merged, which remain, and why.
- Going forward, surface stalled or unmerged work proactively at the end of each task. Don't wait for the user to ask why nothing has merged.
- If the cause is process, such as no merge permission, a missing review, or an unclear target branch, say so plainly and propose the fix.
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
- 2026-11-08T05:44:03Z created
- 2026-11-26T01:49:37Z batched into T-6615
## Follow-ups captured
