---
id: T-3708
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T19:36:33Z
updated: 2026-12-02T22:30:21Z
steer_method_rate: 0.218
batched_in: T-6598
---
# Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
## Raw request
> isnt rm helpful though? we don't want to directly disable it
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`, `find -delete`, or similar) just because it can be destructive. Don't add blanket deny rules, remove it from allowlists, or shadow or alias it away. Keep it available and make it safe to use.
- Apply the control to the target and the context, not to the command. Allow deletes freely inside scratch, build, cache, temp, and task-created paths. Require explicit user approval for anything outside them or anything that can't be recovered.
- Before any delete or overwrite, look at the target first: list it, resolve globs and variables to concrete paths, check for symlinks, and check whether it is tracked, in version control, or backed up. Then show or state what will go.
- Prefer the narrowest form: exact paths over wildcards, no `rm -rf` on a broad or computed path, no unquoted or unset variables, no `/`, `~`, or a project root as a target. Use a dry run or preview (`-n`, `--dry-run`, `-i`) when the tool offers one.
- Prefer reversible deletion where it exists: move to trash or a quarantine directory, or rely on a git-tracked state, before a permanent removal. Permanent removal of untracked or user-owned data needs the user's explicit grant, and approval for one deletion doesn't carry over to the next.
- When a guardrail is wanted, implement it as a scoped permission rule, a path allowlist, a confirmation prompt, a pre-delete check, or a hook that inspects the target. Don't implement it as a ban on the command.
- When reviewing or changing existing settings, hooks, or policies, check whether they block `rm` or similar tools entirely. If so, replace the blanket block with a scoped rule and report the change.
- Verify the result with checks that a safe delete inside the allowed scope succeeds and that a delete outside it, or a risky pattern such as a broad glob, an empty variable, or a protected path, is stopped or prompts. Report the actual output, and say so if a check was skipped or failed.
- Update the docs, comments, or config notes that describe the policy so they say the command is allowed under guardrails and explain why.
- Apply the same principle to other helpful but risky tools: restrict by scope and confirmation, and don't remove the tool.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-6FEC8F): open the real thing the user looks at (the prompt) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T19:36:33Z created
- 2026-11-26T01:49:24Z batched into T-6598
- 2026-12-02T22:30:21Z reported again on 2026-11-07T19:42:39Z (K-6FEC8F, said 2x: keep rm available) while open; the work goes on
## Follow-ups captured
