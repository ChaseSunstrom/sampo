---
id: T-4941
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T03:22:02Z
updated: 2026-11-28T03:06:16Z
done_in: T-6698
---
# A test (or tool run) leaks Sampo's state-fallback marker into the real home:…
## Raw request
> a test (or tool run) leaks Sampo's state-fallback marker into the real home: ~/.local/state/foreman/.foreman-state.json exists with a state folder under a FOREMAN_HOME of /fh4780 (no such folder); core._activate_fallback (core.py ~488-503) writes it when FOREMAN_HOME/state is unwritable and XDG_STATE_HOME/foreman is usable, so a test that sets FOREMAN_HOME but not HOME/XDG_STATE_HOME writes into the user's real XDG folder; the native fast path then defers every call on this machine (found by T-3608's builder). Find the writer (grep tests for FOREMAN_HOME without HOME or XDG_STATE_HOME isolation), isolate it, and add a run.py check that fails a run which creates or changes that real marker; do not delete the user's file without knowing what wrote it
> (a follow-up captured on T-3288)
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
## Log
- 2026-11-18T03:22:02Z created
- 2026-11-26T01:50:31Z batched into T-6698
- 2026-11-28T03:06:16Z done in T-6698 (batch)
## Follow-ups captured
