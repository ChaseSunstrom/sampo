---
id: T-3889
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:19:36Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# On the jarvis CT (container), the sudo password is `root`. When a sudo prompt on that…
## Raw request
> sudo password on the jarvis ct is root
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- On the jarvis CT (container), the sudo password is `root`. When a sudo prompt on that host asks for a password, supply it and carry on without asking the user again.
- Use it only for sudo on the jarvis CT. Don't try it on other hosts, containers, accounts, services or login prompts, and don't use it to guess or brute-force anything else.
- Pass it through stdin or the prompt (e.g. `sudo -S`), never as a command-line argument, environment variable or URL, so it stays out of process lists and shell history.
- Don't write it into repo files, scripts, configs, commits, logs, test fixtures, docs, PR text or the memory index. Redact it in any output or report that would otherwise show it.
- Before running a privileged command, confirm the target really is the jarvis CT (hostname, container ID or SSH target). If it's ambiguous, check first rather than assuming.
- Use sudo only when a task needs elevated rights, and keep each privileged command as narrow as the task allows.
- Having the password is not approval for destructive, irreversible or outward-facing actions, such as deleting data, repartitioning, wiping, firewall or SSH changes that could lock the user out, or publishing to external services. Those still need the user's explicit grant.
- If the password is rejected, report that plainly with the error, and don't retry repeatedly or look for other credentials.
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
- 2026-11-08T07:19:36Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
