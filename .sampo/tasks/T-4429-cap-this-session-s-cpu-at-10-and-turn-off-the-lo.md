---
id: T-4429
type: CLEAN
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T02:15:43Z
updated: 2026-11-12T04:13:22Z
base: 8525de6378f59d29a3c4ef19707b92f6b60d1981
base_tree: 7dc7bd636ca2295ba30159ff64f0cfc4dc430312
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-12T02:15:46Z
plan0_scope: []
paused_tree: 7dc7bd636ca2295ba30159ff64f0cfc4dc430312
---
# Cap this session's CPU at 10% and turn off the local models that run on this machine (user request 2026-11-11)
## Raw request
> Cap this session's CPU at 10% and turn off the local models that run on this machine (user request 2026-11-11)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the session's scope carries a 10% CPU quota — verify with `python3 plugin/bin/sampo cpu`
- [ ] no local model server runs or is enabled on this machine, and Sampo routes nothing to it — verify with `systemctl is-active ollama.service; systemctl is-enabled ollama.service`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] set the cap with sampo cpu cap  <- CURRENT
2. [ ] stop and disable the on-machine model server; switch Sampo's on-machine profiles off
## Resume here
<!-- auto -->
- 2026-11-12T02:39:02Z step 1/2: set the cap with sampo cpu cap
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/db.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/money.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/dates.py, ~/.cache/claude-ops/exam2/packs/diag-dispatch-stalls/repo/dispatch/worker/main.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/__init__.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0001_initial.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0002_collections.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0003_bank_import.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0004_pending_changes.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0005_outbox.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0006_junior.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/migrations/m0007_minor_units.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/crl/assemble.py, ~/.cache/claude-ops/exam2/packs/fore-ledger-cutover/repo/duesbook/plans.py, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/crl/probe.py
## Docs impact
## Verification evidence
## Log
- 2026-11-12T02:15:43Z created
- 2026-11-12T02:15:46Z focused
- 2026-11-12T02:15:46Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-12T02:15:56Z guard authorization added: system
- 2026-11-12T02:29:21Z cap set: 10% of the machine (1.6 of 16 cores), measured 10.1%. On-machine model server: nothing loaded, last generation 20:08; stopping the system service needs the user's password (sudo and polkit both refuse)
- 2026-11-12T04:12:45Z blocked: step 2 needs the user's password: the on-machine model server is a system service (sudo and polkit refuse); Sampo-side switch is T-4430
- 2026-11-12T04:13:22Z blocked: cap was set (10.1% measured) and lifted again at the user's word; step 2 waits on the user's password to stop the on-machine model server; Sampo-side switch is T-4430
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3993 [PERFORMANCE S, done, 1 steps] Cap this Claude Code session's CPU at 25% of the machine (user 2026-11-08: 'can you cap this sessions CPU usage % to 25') — lesson:…
- T-4181 [FEATURE M, done, 4 steps] A standing steer meter read by a local model (part 1 of T-4169): every user message,… — lesson: Run a new meter on the real data before…
- decision 2026-11-11: ponytail: already off for the foreman project (settings.local.json, since T-4130); turned off for the JARVIS project the same way (its 'simplest, sh…
