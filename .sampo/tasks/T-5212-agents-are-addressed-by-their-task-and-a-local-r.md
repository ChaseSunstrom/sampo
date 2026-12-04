---
id: T-5212
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bus_agents.py]
depends_on: [T-5210, T-5211]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-11-26T01:51:16Z
parent: T-4317
big_key: c4
big_sig: b1cc8c50
harness_plan: big
batched_in: T-6785
---
# Agents are addressed by their task and a local run reads its mail with true receipts
## Raw request
> Child c4 of T-4317 (The council): Agents are addressed by their task and a local run reads its mail with true receipts
## Interpretation
T-4317's Design, the interfaces this child touches:
- decision: models advise, proof decides: a done is checked only after the parse, keep and proof checks pass (proof_back, the done chain at smith.py:4331), and no vote turns a red check green; a guard refusal stays a refusal and is never put to the council
- note: grounded: smith's guard runs the PreToolUse hook as fm-code-ID (smith.py:2349, Run.hook), the hook's bus note (hooks.py:3339 and _bus_note at hooks.py:3758) calls bus.note, whose bus.unread (bus.py:74) moves the seen mark, and Run.guard keeps only the permission decision, so today a sampo code run's mail is marked read and never shown
- decision: a sampo code run's commands speak as the run: Run.env (smith.py:2288) sets FOREMAN_SESSION_ID to fm-code-ID and drops CLAUDE_CODE_SESSION_ID, which core.session_id reads first (core.py:3570), so a sampo bus send or sampo bus the local model runs is signed by and reads for the run, never the Claude session that started it (which would be a false receipt)
- note: bus.py's _for (bus.py:69) delivers only to a name of 6 or more characters by prefix, so a short name such as run never matches; handover.rows reads hand messages by their exact to field, and sampo run moves its own seen mark (seen-run) when it picks a handed task, so the receipt says read only then
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
- note: external waits, set as depends_on at expand: c2 and c3 wait for T-3010 (active lane, verifier-guided search: about 360 changed lines in smith.py, inside Run.run_cmd where c3 checks and beside the phase loop's done chain where c2 checks); c3 also waits for T-4301 (parked lane, about 190 lines in smith.py's _drive, _piece and _make_task, plus two lines right after run_bounded in Run.run_cmd, next to where c3 checks); c4 follows c3
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bus send T-ID reaches the agents working that task; mail to a sampo code run is in its model's next turn with its receipt unread before that turn and read after; the guard's PreToolUse call for the run leaves the mail unread; a sampo bus command the run's model runs sends as and reads for fm-code-ID, never the Claude session that started the run — verify with `python3 plugin/tests/run.py test_bus_agents`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: a note to a task id with a stub live session, and a scripted sampo code run started with CLAUDE_CODE_SESSION_ID set  <- CURRENT
2. [ ] then resolve task ids in bus.send (bus.rows pairs sessions with tasks), show unread mail at the start of each smith turn, keep the PreToolUse hook's bus note from marking fm-code mail seen, and set the run's identity in Run.env
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
