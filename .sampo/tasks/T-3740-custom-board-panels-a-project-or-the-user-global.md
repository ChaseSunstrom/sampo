---
id: T-3740
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-3738,T-3662]
source: user
created: 2026-11-07T22:17:30Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6665
---
# Custom Board panels: a project (or the user, globally) adds panels drawn by the panel kit's kinds and bound to its own data: a JSON file in the project or a 127.0.0.1 URL refreshed at a set cadence, or a command from the user's own config only (never from a repo file, which anyone can write); added from the Board's edit mode or sampo board panel add, previewed with sample data
## Raw request
> Custom Board panels: a project (or the user, globally) adds panels drawn by the panel kit's kinds and bound to its own data: a JSON file in the project or a 127.0.0.1 URL refreshed at a set cadence, or a command from the user's own config only (never from a repo file, which anyone can write); added from the Board's edit mode or sampo board panel add, previewed with sample data
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a custom panel of any kit kind bound to a JSON file or a local URL draws on the Board and updates at its cadence; a repo-defined command is refused and named, a user-config command runs niced with a timeout — verify with `python3 plugin/tests/run.py test_board test_live`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests  <- CURRENT
2. [ ] panel source types and their refresh in live.py
3. [ ] edit-mode add panel with a kind picker and sample-data preview
4. [ ] QA screenshots
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T22:17:30Z created
- 2026-11-18T20:15:20Z slice: T-5001 custom panels backend
- 2026-11-18T20:15:20Z slice: T-5002 live board snapshot field (after T-5001)
- 2026-11-18T20:15:21Z slice: T-5003 board edit mode UI (after T-5002 and T-3731, same board.js)
- 2026-11-26T01:50:13Z batched into T-6665
## Follow-ups captured
