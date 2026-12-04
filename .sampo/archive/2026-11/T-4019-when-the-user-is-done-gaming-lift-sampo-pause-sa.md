---
id: T-4019
type: CLEAN
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T00:40:22Z
updated: 2026-11-09T03:03:19Z
verified: ok
unproven: [meaning]
---
# When the user is done gaming: lift sampo pause (sampo pause off), set the sampo-ui mod's…
## Raw request
> When the user is done gaming: lift sampo pause (sampo pause off), set the sampo-ui mod's motion back from off (pluginConfigs sampo-ui@sampo in ~/.claude/settings.json; set 2026-11-09 for the user's Rocket League frames), restart the land loop (run_land5.sh with T-3989 T-4013 T-4014 first), re-run T-4018's close, then T-4016's JARVIS package prune and T-4008's commit
## Interpretation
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
- `sh -c '! test -e ~/.claude/foreman/state/PANIC'` → exit 0 · (no output) [ran] [tree 946b8d1a88a3] [world 3c28630d6b] (2026-11-09T03:03:18Z)
- (audit self) `self: every item of the resume checklist done: pause lifted by the user, pane motion restored, land loop restarted, T-4018 and T-4016 closed, T-4008 committed in its lane and queued` → no findings [tree 946b8d1a88a3] (2026-11-09T03:03:18Z)
## Log
- 2026-11-09T00:40:22Z created
- 2026-11-09T02:08:13Z progress: pane motion restored, land loop restarted, T-4018 closed (095d62e26), T-4016 closed (248 old versions pruned, 24 GB freed), T-4008 committed in its lane (301af6f4d) and queued first; left: sampo pause off (the user's)
- 2026-11-09T03:03:19Z done
## Follow-ups captured
