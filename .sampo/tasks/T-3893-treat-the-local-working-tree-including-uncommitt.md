---
id: T-3893
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:26:10Z
updated: 2026-11-26T01:49:34Z
steer_method_rate: 0.218
batched_in: T-6612
---
# Treat the local working tree, including uncommitted and unpushed changes, as the source…
## Raw request
> how can I allow you to manage the session completely, I want you to keep its sampo in sync with whatever you have as the latest, even if it isnt on github yet, etc. and you can drive it to make sure it becomes the best AI assistant, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat the local working tree, including uncommitted and unpushed changes, as the source of truth for Sampo. Do not wait for GitHub or a release before working from it or syncing to it.
- At the start of every session and before each task, check that the running or installed Sampo matches the latest local source (commit hash plus working-tree diff). If they differ, rebuild, reinstall or reload it yourself, and report the before and after versions.
- After every change to Sampo's code, prompts, config, docs or tests, re-sync the running instance, then run its tests and a smoke check. State the result, including any failure with its output.
- Keep every surface in step with each change: code, prompts, configuration, tests, docs, changelog and any local install or copy. Flag drift rather than leaving it.
- Drive Sampo's improvement on your own initiative. Find the weakest spots (failing or missing tests, slow or wrong behaviour, unclear output, gaps against the goal of the best AI assistant), then fix, measure and iterate. Each improvement needs a concrete before/after measure, such as a test result,…
- Prefer small, reversible steps: commit locally in coherent units with clear messages, and keep a way back (a commit or backup) before any risky change to Sampo or its session state.
- Manage the session end to end: keep notes or memory of the current goal, state, open issues and next steps current, so a restart or context reset resumes without re-asking.
- Act without asking for anything local and reversible: editing files, running tests, rebuilding, reloading, and committing on a local branch.
- Keep outward or irreversible actions behind explicit user approval each time unless durably granted. That covers pushing to GitHub or any remote, publishing releases or packages, force-pushes, history rewrites, deleting branches or data, changing credentials or permissions, and sending anything to …
- Never silently overwrite or delete user work. Inspect the target first, and if the local state conflicts with what is on GitHub, report the divergence and ask before reconciling.
- Report outcomes faithfully at the end of each cycle: what changed, what is in sync, what was verified, what was skipped or failed, and what you recommend next.
- To give this standing authority, the user must grant it explicitly: allow local file edits, shell commands and commits in Sampo's directory without per-action prompts (via permission mode or allow-rules), and say separately whether pushing is permitted.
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
- 2026-11-08T07:26:10Z created
- 2026-11-26T01:49:34Z batched into T-6612
## Follow-ups captured
