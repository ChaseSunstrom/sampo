---
id: T-5209
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py, plugin/tests/test_council_smith.py]
depends_on: [T-5208, T-3010, T-5144, T-5145]
source: user
created: 2026-11-19T06:12:03Z
updated: 2026-12-01T07:38:36Z
parent: T-4317
big_key: c2
big_sig: 851403e9
harness_plan: big
batched_in: T-6785
---
# sampo code asks the council at the plan and at the claim of done
## Raw request
> Child c2 of T-4317 (The council): sampo code asks the council at the plan and at the claim of done
## Interpretation
T-4317's Design, the interfaces this child touches:
- decision: models advise, proof decides: a done is checked only after the parse, keep and proof checks pass (proof_back, the done chain at smith.py:4331), and no vote turns a red check green; a guard refusal stays a refusal and is never put to the council
- note: grounded: smith's guard runs the PreToolUse hook as fm-code-ID (smith.py:2349, Run.hook), the hook's bus note (hooks.py:3339 and _bus_note at hooks.py:3758) calls bus.note, whose bus.unread (bus.py:74) moves the seen mark, and Run.guard keeps only the permission decision, so today a sampo code run's mail is marked read and never shown
- decision: a sampo code run's commands speak as the run: Run.env (smith.py:2288) sets FOREMAN_SESSION_ID to fm-code-ID and drops CLAUDE_CODE_SESSION_ID, which core.session_id reads first (core.py:3570), so a sampo bus send or sampo bus the local model runs is signed by and reads for the run, never the Claude session that started it (which would be a false receipt)
- note: the close note goes in cli.py's task done path beside outcomes.record_close (cli.py near line 1136) and in the drop path, both in cli.py, which c5 owns; core.py is not needed
- decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
- note: external waits, set as depends_on at expand: c2 and c3 wait for T-3010 (active lane, verifier-guided search: about 360 changed lines in smith.py, inside Run.run_cmd where c3 checks and beside the phase loop's done chain where c2 checks); c3 also waits for T-4301 (parked lane, about 190 lines in smith.py's _drive, _piece and _make_task, plus two lines right after run_bounded in Run.run_cmd, next to where c3 checks); c4 follows c3
## Assumptions (confidence)
## Acceptance criteria
- [ ] with two scripted profiles an objected plan is re-planned once with the objection quoted, an objected done goes back for one more turn, a green proof stands over a split vote, each check is a council ledger event written by council.log, and --no-council or a single model asks nobody — verify with `python3 plugin/tests/run.py test_council_smith`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with the scripted fake model and two profiles (planner and model)  <- CURRENT
2. [ ] then call council.check, with council.record(p) as its record, after the plan passes check_plan in _plan and after proof_back in the done chain of the phase loop (smith.py near 4331); add --council and --no-council to sampo code
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:03Z created
- 2026-11-19T06:19:16Z set depends_on=['T-5208', 'T-3010', 'T-5144', 'T-5145']
- 2026-11-26T01:51:16Z batched into T-6785
## Follow-ups captured
- [ ] FEATURE: Runner planning pass rewrites the scope of a task that already has a written plan scope: T-9287 lost its privacy files (fmguard.py, panels.py, smith.py, custompanels.py), T-9299 and T-9300 changed too; a planned task's scope must only be s… (f-739a7d25 discovered) — whole text: audits/T-5209.finding-739a7d25.md
