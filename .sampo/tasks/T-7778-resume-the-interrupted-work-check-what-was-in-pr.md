---
id: T-7778
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-29T00:16:46Z
updated: 2026-11-30T10:56:37Z
asked: derived
steer_method_rate: 0.218
done_in: T-8323
---
# Resume the interrupted work: check what was in progress when the power cut shut the…
## Raw request
> continue, a fuse blew in my room, so it shut my PCs off, maybe don't use the local AI on this machine as much specifically, atleast 100%
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Resume the interrupted work: check what was in progress when the power cut shut the machine off, verify that files, repository state and any partial outputs are intact, and continue from the last proven point, re-running anything that was cut off mid-run.
- On this machine specifically, never drive local AI inference at 100%: cap its load (for example concurrency, GPU/CPU share or power draw) below maximum, and use it less where other permitted options can do the work.
- Apply the cap to every path that uses this machine's local AI (planning, proving, tests, benchmarks, background and parallel jobs), counting their combined load. Other machines are not covered by this limit.
- Before starting local AI work, confirm the limit is in effect, and check actual utilization while it runs. Report what was set and measured.
- Persist the limit in this machine's configuration or settings so it survives restarts, and update any related docs or tests.
- Do not shift work to paid or outside services, or change system-wide hardware or power settings, without the user's grant.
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
- 2026-11-29T00:16:46Z created
- 2026-11-29T23:25:57Z batched into T-8323
- 2026-11-30T10:56:37Z done in T-8323 (batch)
## Follow-ups captured
