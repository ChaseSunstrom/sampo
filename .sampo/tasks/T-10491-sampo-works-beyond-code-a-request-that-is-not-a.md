---
id: T-10491
type: FEATURE
tier: HUGE
status: captured
priority: normal
scope: []
depends_on: [T-10542, T-10543, T-10544, T-10545, T-10546, T-10547, T-10548, T-10549, T-10550, T-10551]
source: user
created: 2026-12-03T19:01:12Z
updated: 2026-12-04T00:44:48Z
asked: verbatim
big_branch: big/T-10491
big_cut: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# Sampo works beyond code: a request that is not a code change (research, a document, an…
## Raw request
> FEATURE: Sampo works beyond code: a request that is not a code change (research, a document, an analysis, an ops chore, a message to send, a scheduled job) is taken, planned, run by agents and checked like a code task, with its own done-when and evidence
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A request tagged DOCUMENT:, ANALYSIS:, OPS: or MESSAGE: (RESEARCH: already exists) becomes a task of that kind, with a done-when and a verify command filled from the kind and a one-line type announcement, like a code task
- [ ] Each kind carries a default policy (auto, ask first, notify after) read from one table; outward kinds (a message to send, a publish) default to ask first, and a machine or project setting overrides the default
- [ ] sampo check deliverable proves a non-code output with a command that can fail: a document (required headings, word bounds, no placeholder text, every link and citation resolves in the workspace), an analysis (a table whose cells recompute from its cited source file), a research brief (every claim cites a saved note)
- [ ] Non-code work runs in its own task workspace by a worker role that has no code-editing tools; a write outside the workspace is refused
- [ ] A message to send is a draft until a human approves it; an approved draft goes out through a sink (a notify command, a file, or a registered connector), and the guard refuses any outward send that did not come through an approved draft
- [ ] A non-code task cannot close without fresh deliverable evidence and an audit lens that fits its kind (claims cited, numbers recomputed, steps undoable), recorded by sampo task finish
- [ ] A recurring or scheduled non-code job (a weekly digest, a nightly check) is a standing order of a kind, and a test run executes it once against safe input and shows what it would produce and send, sending nothing
- [ ] A lane or a headless sampo run works a non-code task unattended, in its workspace, with the worker role, and stops at its ask-first points
- [ ] sampo work history lists the runs of non-code tasks and jobs, each with its status (running, succeeded, failed, waiting on a person), reason and evidence
- [ ] The docs name every kind, verb and setting, with one worked example per kind that runs
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:01:12Z created
- 2026-12-03T19:05:08Z set tier=XL
- 2026-12-03T19:05:10Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-12-03T19:07:01Z set tier=HUGE
- 2026-12-03T19:07:04Z big expand: c1=T-10542, c2=T-10543, c3=T-10544, c4=T-10545, c5=T-10546, c6=T-10547, c7=T-10548, c8=T-10549, c9=T-10550, c10=T-10551
## Follow-ups captured
## Design
Goal: a request that is not a code change is taken, planned, run and proved like a code task. A code task has a brief, a done-when, a verify command and evidence; a non-code task gets the same, with proofs that fit its kind. Nothing here needs a network or a real service: connectors are tested against fakes.

Already built, reused (children build only what is missing): the task loop and brief (core.py), RESEARCH type and its cited-note close need (core.py _need_research, `sampo research`), office asserters (office.py, `sampo check office`), standing orders (orders.py), the notify command (serve.py cmd_notify), door sorting of one-way steps (doors.py), guard categories and grants (hooks.py, grants.py), autonomy levels (core.py effective_autonomy), lanes (lanes.py), the read-only MCP server (mcp.py), plugin find and install (plugins.py).

Overlap with sibling features, named so nothing is built twice:
- T-10492 (connector layer: registry, permissions, per-connector tests) owns real services. This feature ships only the Sink interface and two sinks (a file and the notify command); a connector later registers as a sink without changing any child here.
- T-10493 (layered settings) owns the settings store and its page. This feature adds named keys through the existing machine and project meta (kinds policy) and moves onto T-10493's store when it lands.
- T-10494 (human in the loop per stage) owns per-stage ask delivery to terminal, page, phone and chat. This feature owns the per-kind default (which kinds ask first) and the draft-then-approve step for outward messages; the approval is a verb now, and T-10494 delivers the ask where the human is.
- T-6407 (organizations and teams) and T-4311 (other machines) own sharing and machines. Non-code tasks use the same state and claims; nothing here knows about organizations.

interface: kinds.KINDS is a dict of kind name to Kind(name, tag, done_when, verify, policy, outward, lens); lookup is kinds.get(name)
interface: kinds.policy(project, kind) returns "auto", "ask" or "notify" (machine or project meta key kind_policy.<KIND> beats the table default)
interface: deliverable.check(path, spec) returns (ok, [problems]); spec is a dict with kind, headings, min_words, max_words, table, source, cites
interface: work.workspace(project, task_id) returns the task's folder state/work/T-N, created on first call; work.inside(project, task_id, path) is true only for a path under it
interface: outbox.new(project, task_id, sink, to, subject, body) writes a draft; outbox.approve(project, draft_id) and outbox.send(project, draft_id) are the only path to a sink; a Sink has name and deliver(draft) returning (ok, detail)
interface: orders gain an optional kind field; orders.test_run(project, order_id) runs the order once into its workspace and returns what it would produce and send, sending nothing
decision: a non-code task is a task, never a second system: same ids, brief, evidence, ledger, lanes and close; only the kind changes the template, the proof and the audit lens
decision: kinds are DOCUMENT, ANALYSIS, OPS and MESSAGE, beside the existing RESEARCH; a scheduled job is an order of one of them, not a fifth kind
decision: outward means anything leaving the machine to a person or service (a message, a publish); outward kinds default to ask first, everything else to auto, and no setting turns a send into an unapproved one under a routine
decision: a message from a routine or order is always a draft until a human approves; a send the user asked for in chat follows the autonomy level (full approves it itself after self-critique, standard asks)
decision: non-code work runs in state/work/T-N, never in the repo tree; the worker role has read, write inside the workspace, web fetch and the deliverable check, and no code edit or shell outside it
decision: proofs are code, not a model: deliverable.check reads files and recomputes numbers; a model may draft the work and may advise, never decide done
decision: every child tests against fakes (a fake sink, a fixture source file, a temp project); no test touches the network or a real account
decision: shared files are owned by one child at a time; a later child that touches the same file lists the earlier one in its after line
## Breakdown
[c1] Non-code kinds, tags and per-kind policy
type: FEATURE
tier: M
files: plugin/lib/sampo/kinds.py, plugin/tests/test_kinds.py, plugin/lib/sampo/core.py
covers: 1, 2
criterion: DOCUMENT:, ANALYSIS:, OPS: and MESSAGE: lines intake as tasks of that kind with a done-when and verify filled, and policy() gives outward kinds ask and the rest auto, overridable by meta :: python3 -m pytest plugin/tests/test_kinds.py::KindsRegistry -q
step: write kinds.py with the Kind table (name, tag, done_when, verify, policy, outward, lens), then add the tags to core.WORK_TAGS and TYPES and let intake fill the brief from the kind

[c2] sampo check deliverable
type: FEATURE
tier: M
files: plugin/lib/sampo/deliverable.py, plugin/tests/test_deliverable.py, plugin/lib/sampo/cli.py
after: c1
covers: 3
criterion: a document with a missing heading, a placeholder, or an unresolved citation fails, an analysis whose cell does not recompute from its source file fails, and a clean one passes :: python3 -m pytest plugin/tests/test_deliverable.py::DeliverableCheck -q
step: write deliverable.check for the document spec (headings, word bounds, placeholder words, citations resolving to workspace notes) and register the check verb beside check office

[c3] Task workspace and worker role
type: FEATURE
tier: M
files: plugin/lib/sampo/work.py, plugin/agents/fm-worker.md, plugin/templates/brief-kind.md, plugin/tests/test_work.py
after: c1, c2
covers: 4
criterion: workspace() makes state/work/T-N once, inside() accepts a path under it and refuses .. and symlink escapes, and the worker role file lists no code-edit tool :: python3 -m pytest plugin/tests/test_work.py::NonCodeWorkspace -q
step: write work.py (workspace, inside, list of produced files) and the fm-worker agent file with its tool list, then the per-kind brief template

[c4] Outbox: drafts, approval, sinks
type: FEATURE
tier: M
files: plugin/lib/sampo/outbox.py, plugin/tests/test_outbox.py, plugin/lib/sampo/cli.py
after: c1, c3
covers: 5
criterion: a message from a routine stays a draft, send refuses an unapproved draft, an approved draft reaches a fake sink once and never twice, and the file sink writes it under the workspace :: python3 -m pytest plugin/tests/test_outbox.py::OutboxDrafts -q
step: write outbox.py with the draft record (state file, status draft, approved, sent, discarded), the Sink interface and the file and notify sinks, then the sampo outbox verbs

[c5] Close gates and audit lens for non-code tasks
type: FEATURE
tier: M
files: plugin/lib/sampo/core.py, plugin/lib/sampo/kinds.py, plugin/tests/test_kind_close.py
after: c2, c4
covers: 6
criterion: a DOCUMENT task finishes only with fresh deliverable evidence and its kind's lens, a MESSAGE task only with a sent or discarded draft, and RESEARCH keeps its cited-note need :: python3 -m pytest plugin/tests/test_kind_close.py::KindClose -q
step: add kinds.close_needs(brief) to the done-gap table in core.py and route sampo task finish's lens list through the kind's lens

[c6] Guard for non-code work
type: FEATURE
tier: M
files: plugin/lib/sampo/hooks.py, plugin/tests/test_noncode_guard.py
after: c3, c4
covers: 4, 5
criterion: with a non-code task focused a write outside its workspace is refused with a way forward, and a send that is not outbox send of an approved draft is refused in the outward category :: python3 -m pytest plugin/tests/test_noncode_guard.py::NonCodeGuard -q
step: in the pre-tool hook, ask work.inside for a focused non-code task and add the outward category check beside the existing outbound ledger event

[c7] Scheduled non-code jobs and the test run
type: FEATURE
tier: M
files: plugin/lib/sampo/orders.py, plugin/lib/sampo/cli.py, plugin/tests/test_orders_kind.py
after: c4, c5
covers: 7
criterion: an order of kind DOCUMENT fires on its period into a task, a test run makes the draft and the files but sends nothing, and an order message is always a draft :: python3 -m pytest plugin/tests/test_orders_kind.py::KindOrders -q
step: add the kind field to an order and to sampo order add, let run() capture the task with the kind's brief, then orders.test_run

[c8] Unattended runs: lanes and headless run
type: FEATURE
tier: M
files: plugin/lib/sampo/lanes.py, plugin/tests/test_lane_noncode.py
after: c3, c5, c6
covers: 8
criterion: a lane brief for a DOCUMENT task opens in the task workspace with the worker role instead of a code worktree, and an ask-first kind stops with a pending approval instead of sending :: python3 -m pytest plugin/tests/test_lane_noncode.py::LaneNonCode -q
step: in lane brief, branch on the task's kind to the workspace and the fm-worker role, and carry the kind's policy into the lane's stop points

[c9] Run history: sampo work history
type: FEATURE
tier: S
files: plugin/lib/sampo/workhist.py, plugin/tests/test_workhist.py, plugin/lib/sampo/cli.py
after: c7, c8
covers: 9
criterion: history lists each non-code task and order run with its status, reason and evidence, newest first, and a waiting-on-a-person run says which draft or ask it waits on :: python3 -m pytest plugin/tests/test_workhist.py::WorkHistory -q
step: read the ledger events of non-code tasks and the outbox states into rows and register the sampo work history verb

[c10] Docs and one worked example per kind
type: FEATURE
tier: S
files: docs/beyond-code.md, MASTER.md, plugin/tests/test_beyond_code_docs.py
after: c9
covers: 10
criterion: the doc names every kind, verb and setting the registry holds and each example command exists :: python3 -m pytest plugin/tests/test_beyond_code_docs.py::BeyondCodeDocs -q
step: write docs/beyond-code.md from kinds.KINDS and the verbs, add the MASTER.md map lines, then the test that compares the doc to the registry
## Integration
criterion: one DOCUMENT request goes from intake through the workspace and the deliverable check to a closed task, and one MESSAGE request goes from a draft through approval to a fake sink, in a temp project :: python3 -m pytest plugin/tests/test_beyond_code_flow.py::BeyondCodeFlow -q
covers: 1, 3, 4, 5, 6
criterion: a scheduled digest order tested, fired and sent through an approved draft leaves one history row per run, and a default policy of ask first holds the send until approval :: python3 -m pytest plugin/tests/test_beyond_code_flow.py::BeyondCodeSchedule -q
covers: 2, 7, 8, 9
## Children
c1 → T-10542  Non-code kinds, tags and per-kind policy  (block dee98712)
c2 → T-10543  sampo check deliverable  (block 2f514fd0)
c3 → T-10544  Task workspace and worker role  (block 5d3664fb)
c4 → T-10545  Outbox: drafts, approval, sinks  (block db5f53b7)
c5 → T-10546  Close gates and audit lens for non-code tasks  (block caea8142)
c6 → T-10547  Guard for non-code work  (block 4eb28194)
c7 → T-10548  Scheduled non-code jobs and the test run  (block 7b94c946)
c8 → T-10549  Unattended runs: lanes and headless run  (block 58a6d923)
c9 → T-10550  Run history: sampo work history  (block 004c60fc)
c10 → T-10551  Docs and one worked example per kind  (block 27771a33)
