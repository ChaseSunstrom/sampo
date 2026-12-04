---
id: T-4317
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4313, T-5208, T-5209, T-5210, T-5211, T-5212, T-5213, T-5214, T-5215]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
batched_in: T-6730
---
# The council
## Raw request
> Milestone m5 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The council. Outcome: a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
## Interpretation
a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4317.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a small and a big model check each other at the plan, the claim of done and each destructive or outward step, with a disagreement rule that decides who is asked next; orchestrators hand work to orchestrators; agents message each other with read receipts
- [ ] in a sampo code run with two models, the other model checks the plan before any step runs and an objected plan is re-planned once with the objection quoted — verify with `python3 plugin/tests/run.py test_council_smith`
- [ ] a claim of done is checked by the other model after the parse, keep and proof checks pass; an objection sends it back once and a green proof stands over a split vote — verify with `python3 plugin/tests/run.py test_council_smith`
- [ ] each destructive or outward step runs only when the checker agrees; a vote still split refuses it, with the reason sent back to the model — verify with `python3 plugin/tests/run.py test_council_steps`
- [ ] a disagreement rule decides who is asked next: the author once, the checker once, the tie seat when one is set, the seat with the better proved record, else the cautious side wins — verify with `python3 plugin/tests/run.py test_council`
- [ ] every council check is a ledger event and sampo council shows checks, objections, split votes and who was right where proof later decided — verify with `python3 plugin/tests/run.py test_council`
- [ ] an agent is addressed by the task it works, and a sampo code run's model is shown its mail; the read receipt says read only once it was shown — verify with `python3 plugin/tests/run.py test_bus_agents`
- [ ] an orchestrator hands a task to another orchestrator, which can hand parts onward; each link shows sent, read, taken and done, and the giver hears once when its piece is done — verify with `python3 plugin/tests/run.py test_handover`
- [ ] sampo run takes the hand-offs addressed to it before its queue and reports back to the giver — verify with `python3 plugin/tests/run.py test_handover_run`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4317, then sampo big check T-4317  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-19T05:04:29Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:03Z big expand: c1=T-5208, c2=T-5209, c3=T-5210, c5=T-5211, c4=T-5212, c6=T-5213, c7=T-5214, c8=T-5215
- 2026-11-19T06:23:08Z expanded by the milestone planner workflow: c1=T-5208 c2=T-5209 c3=T-5210 c5=T-5211 c4=T-5212 c6=T-5213 c7=T-5214 c8=T-5215; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
decision: m5 of T-4233. Done means: in a sampo code run with two models the other model checks the plan, the claim of done and each destructive or outward step before it stands; a disagreement rule decides who is asked next; every check is on the ledger and sampo council reads it; any agent is addressed by the task it works and a local run is shown its mail, with true read receipts; an orchestrator hands a task to another orchestrator, which can hand parts onward, and each giver hears when its piece is done
interface: plugin/lib/sampo/council.py holds the council and calls no model: seats(model, planner, escalate, council) gives the small, big and tie seat names; check(point, author, checker, ask, text, tie=None, record=None) runs the rule and returns the decision with every turn; a seat is asked through an ask(profile, system, prompt) callable that returns the reply text, which smith passes in (its slot and complete_retrying path)
interface: council.py also holds log(p, run, task, decision), which writes the one council ledger event, and record(p), each seat's proved rows (a done it agreed or objected to, and the task's later fate); smith passes record(p) as check's record, so the proved-record stage is live from c2 on; the sampo council report (c7) reads the same events and the same record
interface: a verdict is one JSON object with agree (true or false) and why (one line); a reply that does not parse is no verdict and never counts as agreement
interface: points are plan, done and step; council.risky(cmd) gives destructive, outward or None from a pure table: rm -r, git reset --hard, git clean, git checkout -- and git restore of the tree, a forced push, SQL drop or truncate; git push, gh or glab writes, curl or wget with a body or a non-GET method, scp, rsync or ssh to a host, npm, cargo or twine publish
decision: council.risky reuses the guard's publish table rather than a second copy: plugin/lib/fmguard.py _PUBLISH (fmguard.py:11336) through _check_publish (fmguard.py:11478) names the publish verbs, as risk.py and other sampo modules already import fmguard; council.py adds only the rest (rm -r, the git tree resets, a forced push off the default branch, curl or wget writes, scp, rsync, ssh, SQL drop or truncate), so the guard and the council never disagree on what a publish is
decision: the seats check each other: whoever wrote the plan or the step is the author and the other seat checks it; with --planner the big model plans and the small one checks the plan; the small model acts and the big one checks its done and its risky steps
decision: the disagreement rule (inside council.check): an objection goes back to the author once, quoted, to revise or rebut; the checker reads the answer once; still split, the tie seat is asked when one is set; still split, the seat with the better proved record at that point decides when it has 5 or more proved rows; else the cautious side wins (plan: re-planned once with the objections quoted; done: the proof decides and the objection is kept as a finding; a destructive or outward step: refused, the reason sent back to the model)
decision: models advise, proof decides: a done is checked only after the parse, keep and proof checks pass (proof_back, the done chain at smith.py:4331), and no vote turns a red check green; a guard refusal stays a refusal and is never put to the council
decision: every check is one ledger event named council (c.log_event through council.log) carrying run, task, point, each seat with its verdict and why, the turns taken and the decision; sampo council reads them: checks per point, objections, split votes, decisions, and who was right where proof decided (a done the checker objected to whose task was later reopened, read with outcomes.outcomes and tripwire.REOPENED as sampo tripwire ab does)
decision: the council is on by default in a sampo code run that has two different profiles (--model and --planner, else --escalate); --council NAME is the tie seat, or the checker when the run has one model; --no-council turns it off; with one model and no --council it is off and the journal says so once
interface: bus.send(to, text, kind, sender) also takes a task id; it reaches the agents working that task (fm-code-ID for a sampo code run, a lane's builder, a live session focused on it, as bus.rows already pairs each live session with its active task); bus.read_receipt keeps its meaning: true only once the addressee was shown the message
decision: a sampo code run shows its unread mail to its model at the start of its next turn, and only then is that mail marked seen; the PreToolUse hook never marks an fm-code session's mail seen on its behalf
note: grounded: smith's guard runs the PreToolUse hook as fm-code-ID (smith.py:2349, Run.hook), the hook's bus note (hooks.py:3339 and _bus_note at hooks.py:3758) calls bus.note, whose bus.unread (bus.py:74) moves the seen mark, and Run.guard keeps only the permission decision, so today a sampo code run's mail is marked read and never shown
decision: a sampo code run's commands speak as the run: Run.env (smith.py:2288) sets FOREMAN_SESSION_ID to fm-code-ID and drops CLAUDE_CODE_SESSION_ID, which core.session_id reads first (core.py:3570), so a sampo bus send or sampo bus the local model runs is signed by and reads for the run, never the Claude session that started it (which would be a false receipt)
interface: plugin/lib/sampo/handover.py: give(p, tid, to, sender, why) returns the record, take(p, hid, by), rows(p) and tree(p); a hand-off is a bus message of type hand naming the task, so its read receipt is the bus's; one given by an agent that holds a taken hand-off records that one as its parent, which makes the tree
decision: a hand-off's state is derived, never stored twice: sent, read (the bus receipt), taken (take), done (the task's own status); the giver gets one bus note when the task it handed is done or dropped
note: the close note goes in cli.py's task done path beside outcomes.record_close (cli.py near line 1136) and in the drop path, both in cli.py, which c5 owns; core.py is not needed
note: bus.py's _for (bus.py:69) delivers only to a name of 6 or more characters by prefix, so a short name such as run never matches; handover.rows reads hand messages by their exact to field, and sampo run moves its own seen mark (seen-run) when it picks a handed task, so the receipt says read only then
decision: sampo run is an orchestrator: hand-offs addressed to run are taken before its queue order (serve.py _next_runnable sorts them first, as it already sorts a standing goal's tasks first) and the giver hears back the same way
decision: a new module adds its plugin/lib shim (fmcouncil.py, fmhandover.py; test_rename_aliases requires one for every sampo module) and its MASTER.md module line (test_docs requires it) and docs/map/files-lib-4.md line: c1 for council.py, c5 for handover.py
decision: file order: plugin/lib/sampo/cli.py is edited by c2, then c5, then c7; council.py and test_council.py by c1, then c7; smith.py by c2, then c3, then c4; bus.py by c5, then c4; MASTER.md and docs/map/files-lib-4.md by c1, then c5
note: external waits, set as depends_on at expand: c2 and c3 wait for T-3010 (active lane, verifier-guided search: about 360 changed lines in smith.py, inside Run.run_cmd where c3 checks and beside the phase loop's done chain where c2 checks); c3 also waits for T-4301 (parked lane, about 190 lines in smith.py's _drive, _piece and _make_task, plus two lines right after run_bounded in Run.run_cmd, next to where c3 checks); c4 follows c3
decision: relied on and not redone: T-3950 (done) bus notes with read receipts between sessions (bus.read_receipt, sampo bus receipt); T-3949 (done) a small model reads a Claude builder's claim of done (tripwire.py), whose reopened reading the council record reuses; T-3933 (done) the orchestration research note and T-3952 (done) the Haiku-then-Sonnet ladder (two seats beat three, the Opus rung rescued none), which set at most one extra seat
note: not duplicates, checked: T-2981 (active, the Ward risk head) is a trained head that may only turn a guard allow into an ask, and in sampo code an ask is a refusal that stays out of the council; T-3951 (active, panel outcome join) measures panels, not seats; T-3330 (fleet claims) is cross-machine claims, not hand-offs; no task addresses agents by task, hands work between orchestrators or runs a two-model council
note: open: sampo run and the exam do not pass --planner to sampo code (serve.py names no planner), so unattended runs keep the council off until a runner passes two profiles; this milestone's criteria are about a sampo code run with two models, so that wiring is follow-up work
note: no test calls a model: smith tests use the scripted fake model with two profiles; bus and hand-off tests use stub sessions in a temp state dir
## Breakdown
[c1] Council core: seats, verdicts, the disagreement rule, risky steps, the ledger event and each seat's proved record
type: FEATURE
tier: M
files: plugin/lib/sampo/council.py, plugin/lib/fmcouncil.py, MASTER.md, docs/map/files-lib-4.md, plugin/tests/test_council.py
covers: 5
criterion: the rule picks who is asked next for each split (author once, checker once, the tie seat when set, the seat with the better proved record at 5 or more rows, else the cautious side), risky sorts destructive and outward commands both ways and agrees with the guard's publish table, an unparsable reply is no verdict, log writes one council event and record reads each seat's proved rows from council events and stub outcomes :: python3 plugin/tests/run.py test_council
step: write test_council first: rule cases with scripted ask callables, the risky table both ways (a publish verb from fmguard's _PUBLISH, rm -r, a forced push, a plain command), log and record over stub council and outcome events
step: then council.py (seats, check, verdict parsing, risky, log, record) with the fmcouncil shim and its MASTER.md and docs/map/files-lib-4.md lines

[c2] sampo code asks the council at the plan and at the claim of done
type: FEATURE
tier: M
files: plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py, plugin/tests/test_council_smith.py
after: c1
covers: 2, 3
criterion: with two scripted profiles an objected plan is re-planned once with the objection quoted, an objected done goes back for one more turn, a green proof stands over a split vote, each check is a council ledger event written by council.log, and --no-council or a single model asks nobody :: python3 plugin/tests/run.py test_council_smith
step: test first with the scripted fake model and two profiles (planner and model)
step: then call council.check, with council.record(p) as its record, after the plan passes check_plan in _plan and after proof_back in the done chain of the phase loop (smith.py near 4331); add --council and --no-council to sampo code

[c3] sampo code asks the council before each destructive or outward step
type: FEATURE
tier: M
files: plugin/lib/sampo/smith.py, plugin/tests/test_council_steps.py
after: c2
criterion: a run command that council.risky names runs only when the checker agrees, a vote still split ends refused with the reason sent back to the model, a plain command asks nobody, and a guard refusal stays a refusal and is never put to the council :: python3 plugin/tests/run.py test_council_steps
covers: 4
step: test first with the scripted fake model in a temp project where the guard allows rm -r and a push to a local bare remote
step: then check in Run.run_cmd after the guard passes and before run_bounded, logging each check with council.log

[c4] Agents are addressed by their task and a local run reads its mail with true receipts
type: FEATURE
tier: M
files: plugin/lib/sampo/bus.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/hooks.py, plugin/tests/test_bus_agents.py
after: c3, c5
covers: 7
criterion: sampo bus send T-ID reaches the agents working that task; mail to a sampo code run is in its model's next turn with its receipt unread before that turn and read after; the guard's PreToolUse call for the run leaves the mail unread; a sampo bus command the run's model runs sends as and reads for fm-code-ID, never the Claude session that started the run :: python3 plugin/tests/run.py test_bus_agents
step: test first: a note to a task id with a stub live session, and a scripted sampo code run started with CLAUDE_CODE_SESSION_ID set
step: then resolve task ids in bus.send (bus.rows pairs sessions with tasks), show unread mail at the start of each smith turn, keep the PreToolUse hook's bus note from marking fm-code mail seen, and set the run's identity in Run.env

[c5] Orchestrators hand work to orchestrators
type: FEATURE
tier: M
files: plugin/lib/sampo/handover.py, plugin/lib/fmhandover.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bus.py, MASTER.md, docs/map/files-lib-4.md, plugin/tests/test_handover.py
after: c2
covers: 8
criterion: sampo hand give, take and list show each link as sent, read, taken or done from the bus receipt and the task's status, a hand-off given by a taker is its child in the tree, and the giver gets exactly one bus note when the task is done or dropped :: python3 plugin/tests/run.py test_handover
step: test first with two stub sessions and a three-link chain, closing one task by sampo task done and dropping another
step: then handover.py with its fmhandover shim and MASTER.md and docs/map/files-lib-4.md lines, the hand bus type, the sampo hand verb, and the close note in cli.py's done and drop paths

[c6] sampo run takes the hand-offs addressed to it first and reports back
type: FEATURE
tier: S
files: plugin/lib/sampo/serve.py, plugin/tests/test_handover_run.py
after: c5
covers: 9
criterion: a task handed to run is picked before the queue order, taken under the name run with its receipt read only once picked, and its giver hears when it is done :: python3 plugin/tests/run.py test_handover_run
step: test first with a stub runner and two queued tasks, one of them handed; then prefer handed tasks in _next_runnable, take them under the name run and move the seen-run mark when one is picked

[c7] sampo council reports the record
type: FEATURE
tier: S
files: plugin/lib/sampo/council.py, plugin/lib/sampo/cli.py, plugin/tests/test_council.py
after: c1, c5
covers: 6
criterion: sampo council, and sampo council --json, shows checks per point, objections, split votes, decisions and who was right where proof decided, from events written by council.log and stub outcomes; with no council events it says so in one line :: python3 plugin/tests/run.py test_council
step: extend test_council first with events written through council.log and a reopened task; then the report in council.py and the sampo council verb registered in cli.py

[c8] One scripted run goes through the council, the mail and a hand-off end to end
type: FEATURE
tier: S
files: plugin/tests/test_council_e2e.py
after: c4, c6, c7
covers: 1
criterion: one scripted two-model sampo code run is checked at its plan, its done and one risky step; sampo council --json then lists those three checks; a note sent to its task id is in its next turn and its receipt turns read only then; a task handed to run is picked first by sampo run's picker and its giver gets one note when it closes :: python3 plugin/tests/run.py test_council_e2e
step: one test module over the real modules with the scripted fake model and stub sessions in a temp state dir; it fails if any child's piece is left out
## Integration
criterion: the council, the messages and the hand-offs hold together: a scripted two-model run checks its plan, its done and one risky step, sampo council lists all three, a note to its task reaches it with a receipt, and a handed task reaches sampo run; the bus, run, shim and module-map suites they touch stay green :: python3 plugin/tests/run.py test_council test_council_smith test_council_steps test_bus_agents test_handover test_handover_run test_council_e2e test_bus test_serve test_rename_aliases
covers: 1
## Children
c1 → T-5208  Council core: seats, verdicts, the disagreement rule, risky…  (block 0410f7a8)
c2 → T-5209  sampo code asks the council at the plan and at the claim of…  (block 851403e9)
c3 → T-5210  sampo code asks the council before each destructive or outw…  (block 92c5a66b)
c5 → T-5211  Orchestrators hand work to orchestrators  (block 3b7f40c4)
c4 → T-5212  Agents are addressed by their task and a local run reads it…  (block b1cc8c50)
c6 → T-5213  sampo run takes the hand-offs addressed to it first and rep…  (block 9ff12584)
c7 → T-5214  sampo council reports the record  (block 7f1ebb84)
c8 → T-5215  One scripted run goes through the council, the mail and a h…  (block d68ef3d0)
