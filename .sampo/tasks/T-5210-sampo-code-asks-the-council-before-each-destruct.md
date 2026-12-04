---
id: T-5210
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/tests/test_council_steps.py]
depends_on: [T-5209, T-3010, T-4301]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-12-01T22:29:13Z
parent: T-4317
big_key: c3
big_sig: 92c5a66b
harness_plan: big
batched_in: T-6785
---
# sampo code asks the council before each destructive or outward step
## Raw request
> Child c3 of T-4317 (The council): sampo code asks the council before each destructive or outward step
## Interpretation
T-4317's Design, the interfaces this child touches:
- decision: models advise, proof decides: a done is checked only after the parse, keep and proof checks pass (proof_back, the done chain at smith.py:4331), and no vote turns a red check green; a guard refusal stays a refusal and is never put to the council
- note: grounded: smith's guard runs the PreToolUse hook as fm-code-ID (smith.py:2349, Run.hook), the hook's bus note (hooks.py:3339 and _bus_note at hooks.py:3758) calls bus.note, whose bus.unread (bus.py:74) moves the seen mark, and Run.guard keeps only the permission decision, so today a sampo code run's mail is marked read and never shown
- decision: a sampo code run's commands speak as the run: Run.env (smith.py:2288) sets FOREMAN_SESSION_ID to fm-code-ID and drops CLAUDE_CODE_SESSION_ID, which core.session_id reads first (core.py:3570), so a sampo bus send or sampo bus the local model runs is signed by and reads for the run, never the Claude session that started it (which would be a false receipt)
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
- note: external waits, set as depends_on at expand: c2 and c3 wait for T-3010 (active lane, verifier-guided search: about 360 changed lines in smith.py, inside Run.run_cmd where c3 checks and beside the phase loop's done chain where c2 checks); c3 also waits for T-4301 (parked lane, about 190 lines in smith.py's _drive, _piece and _make_task, plus two lines right after run_bounded in Run.run_cmd, next to where c3 checks); c4 follows c3
## Assumptions (confidence)
## Acceptance criteria
- [ ] a run command that council.risky names runs only when the checker agrees, a vote still split ends refused with the reason sent back to the model, a plain command asks nobody, and a guard refusal stays a refusal and is never put to the council — verify with `python3 plugin/tests/run.py test_council_steps`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with the scripted fake model in a temp project where the guard allows rm -r and a push to a local bare remote  <- CURRENT
2. [ ] then check in Run.run_cmd after the guard passes and before run_bounded, logging each check with council.log
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-19T06:19:16Z set depends_on=['T-5209', 'T-3010', 'T-4301']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
- [ ] FIX: night.py:477, night.py:700 and smith.py:11162 truncate a lock with open "w" before flock (same bug as T-8263's pid write); open a+, lock, then truncate (f-538a65b1 discovered)
