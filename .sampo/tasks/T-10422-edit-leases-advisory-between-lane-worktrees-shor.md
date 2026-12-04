---
id: T-10422
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:33Z
updated: 2026-12-03T15:38:57Z
asked: derived
---
# Edit leases: advisory between lane worktrees, short idle TTL with holder liveness, exempt same-lane fixers
## Raw request
> Edit leases: advisory between lane worktrees, short idle TTL with holder liveness, exempt same-lane fixers
## Interpretation
Reading 1 (chosen): bus.conflict (plugin/lib/sampo/bus.py ~1146) denies an edit whenever another session holds a non-advisory lease on the file, and leases last LEASE_S = 20 min even when the holder is idle; 1,165 'Sampo lease' denials since 11-23 (fixer 619, lane-child 383, builder 198). Make the lease advisory (a note on the edit, no deny) when the editor is in a lane worktree and the holder is another lane's session, keep the deny for the main checkout and for explicit 'sampo lease take' leases, exempt same-lane fixers, and stop a lease blocking once its holder has been idle about 5 min. Reading 2 (ruled out): simply cut LEASE_S to 5 min for everyone, because renewal is per edit so a working holder is safe, but a thinking holder would then lose protection in the main checkout where a lease is the only guard against two sessions editing one file, and it does nothing for the 619 fixer denials.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane edit conflicting with another lane's lease gets an advisory note, not a deny; an idle holder (5 min or more) no longer blocks; main checkout and explicit take still deny — verify with `python3 plugin/tests/run.py test_bus -k LaneLeaseAdvisory`
## Non-goals
## Approach (options → choice → why)
Option 1: in bus.conflict return (text, advisory) based on editor context (p.lane set and holder session is a lane/builder/fixer, not an explicit take) and cap a lease's effective expiry at holder last-seen + IDLE_S (5 min, from the live-session statusline stamp); hooks.py prints the advisory as additionalContext and allows the edit. likely outcome: removes the refusals the data names, small diff in two files. Option 2: use-what-exists: reuse the existing advisory flag on a lease (v.get('advisory'), used by lane pre-claims) by marking auto-taken lane leases advisory at take time in auto_take. likely outcome: no change to conflict, but explicit takes by lanes and old leases stay denying and the idle bound is still missing. Option 3: do-less: only lower LEASE_S to 5 min. fails if: a holder that is thinking over 5 min loses its lease in the main checkout, and fixer denials of 619 persist within the first 5 min. Option 4: drop the lease check for every lane edit and rely on the merge. fails if: a lane edits a file a main-checkout session holds and the merge conflict lands on a person's edit. Choice 1 (70%): it targets both causes (lane denials and idle holders) while keeping the main checkout and explicit takes strict.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: add class LaneLeaseAdvisory to plugin/tests/test_bus.py covering lane-vs-lane advisory note, idle holder lapse, main-checkout deny, explicit-take deny, same-lane fixer allowed  <- CURRENT
2. [ ] bus.conflict: return a deny or an advisory by editor context and holder liveness, with an idle bound from the holder's last seen time
3. [ ] hooks.py PreToolUse: emit the advisory as context and allow the edit; keep the intent deny consistent; run test_bus and test_hooks green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bus -k LaneLeaseAdvisory` → ✗ exit 1 · run.py: no test matches test_bus with -k LaneLeaseAdvisory [ran] [world c30dcdb9a4] (2026-12-03T15:38:57Z)
## Log
- 2026-12-03T15:38:33Z created
## Follow-ups captured
