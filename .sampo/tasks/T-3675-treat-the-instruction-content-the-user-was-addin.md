---
id: T-3675
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T17:04:22Z
updated: 2026-11-26T01:49:34Z
steer_method_rate: 0.218
batched_in: T-6612
---
# Treat the instruction content the user was adding to each CLAUDE.md as machine-specific…
## Raw request
> I dont want every claude.md to have that because its a public plugin, how can we make it my machine specific or smoething? but yes, make sure the AI is aware of everything, and not just specifically CLAUDE
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat the instruction content the user was adding to each CLAUDE.md as machine-specific and personal. Never commit it to the public plugin repo, in any CLAUDE.md or any other tracked file.
- Remove it from the CLAUDE.md files it was already added to. Look at each file first and delete only the lines that were added for this, leaving the plugin's own content intact. Do not delete or overwrite anything else.
- Put the content in one machine-local source file outside the repo, such as `~/.config/ai-local/instructions.md`. This file is the single source of truth.
- Make each AI tool read that source through its own user-level or untracked mechanism, with no tracked file in the plugin repo referencing it:
- Claude Code: `~/.claude/CLAUDE.md` (user scope), or a gitignored `CLAUDE.local.md` where project scope is needed.
- Other agents (AGENTS.md readers, Gemini, Cursor, Copilot, and similar): use their global or user-level config, or a symlink or import of the same source file.
- Do not cover only Claude. Check which AI tools the user has installed or configured on this machine, and give each one a working path to the instructions.
- Add the local-only filenames (`CLAUDE.local.md`, `AGENTS.local.md`, and similar) to `.git/info/exclude`, or to the user's global gitignore, rather than the repo's tracked `.gitignore`. That way the exclusion doesn't reveal the setup either.
- Verify the result:
- `git status` and `git diff` show no machine-specific content staged or tracked.
- A grep of the repo for distinctive phrases from the instructions finds no matches.
- Each configured tool resolves the local file (symlinks are valid, imports load).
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
- 2026-11-07T17:04:22Z created
- 2026-11-26T01:49:34Z batched into T-6612
## Follow-ups captured
