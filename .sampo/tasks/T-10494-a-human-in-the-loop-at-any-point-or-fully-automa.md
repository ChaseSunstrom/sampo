---
id: T-10494
type: FEATURE
tier: XL
status: captured
priority: normal
scope: []
depends_on: [T-10552, T-10553, T-10554, T-10555, T-10556, T-10557, T-10558, T-10559]
source: user
created: 2026-12-03T19:01:12Z
updated: 2026-12-04T00:44:15Z
asked: verbatim
big_branch: big/T-10494
big_cut: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
---
# A human in the loop at any point, or fully automatic: per stage (intake, plan, build,…
## Raw request
> FEATURE: A human in the loop at any point, or fully automatic: per stage (intake, plan, build, review, land, ship, outward actions) a setting chooses auto, ask first, notify after or off, with the ask delivered where the human is (terminal, page, phone, chat) and the run waiting or going on by that setting
> CONTEXT: the user, 2026-12-03: "and stuff from things like grokbot, etc. not specific to code, etc. integrations wtih a bunch of things, able to granularly configure everything, humans in the loop at any point, or fully automatic, etc." Asked right after "what about all of the features? like that multi machine/organization stuff?" (T-6407 Sampo Factory, T-4311 other machines).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] each of the stages intake, plan, build, review, land, ship and outward has a mode (auto, ask, notify or off) from a layered setting (machine profile, project, task; an organization floor only tightens), and sampo gate show, set and explain read and change it and say which layer decided
- [ ] a stage set to ask files an ask card (stage, task, tool name, redacted parameters, expiry) that only a human can answer, the terminal by the user's next typed prompt and any other channel by a one-time token; an agent cannot answer, and a guard category is never opened by a stage setting
- [ ] the run follows the mode: ask parks the task as awaiting-human and takes the next queued one, notify goes on and tells a human after, off skips the stage where that loses nothing, auto goes on; an ask that is not answered in its time pauses, denies or proceeds by its setting
- [ ] an ask and its answer travel over any registered channel (terminal, notify command, inbox file, page, and the connectors of T-10492 through the same interface), a failed delivery is recorded and tried on the next channel, and a reply is checked against its token
- [ ] notify-after events are batched into a digest sent once when something clears a bar, and a user absent past a limit pauses the asking stages instead of letting asks pile up
- [ ] Allow once, Always allow and Deny work on a card, Always allow saving a plain rule (at most 20, ask wins, an organization only tightens), and the same rules answer a later identical ask without a human
- [ ] a message the agent would send outward is held as a draft until a human sends it, or an ask is answered yes, and the send goes through a registered connector
- [ ] one action log shows every ask, answer, expiry, auto-pass and draft with who or what decided, and sampo doctor warns on an ask stuck past its expiry and on a channel that failed three times in a row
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
- 2026-12-03T19:05:12Z set tier=XL
- 2026-12-03T19:05:14Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-12-03T19:07:06Z big expand: c1=T-10552, c2=T-10553, c3=T-10554, c4=T-10555, c5=T-10556, c6=T-10557, c7=T-10558, c8=T-10559
## Follow-ups captured
## Design
note: Done = every stage of the work (intake, plan, build, review, land, ship, outward) has one mode chosen by a setting: auto, ask (stop and wait for a human), notify (go on, tell a human after) or off (skip the stage); an ask reaches the human where they are (terminal, notify command, inbox file, page, and chat or phone once T-10492 connectors exist) as a card and the run waits or goes on by the setting; the human can step in at any stage and the same table can run everything with no human at all.
note: existing, done: autonomy levels standard, full and slow, and effective_autonomy that drops a notch past the daily risk budget or while plans miss (plugin/lib/sampo/core.py:7619 project_autonomy, :7629 effective_autonomy); this is the coarse dial the new table refines, and its defaults are derived from it (standard = plan ask for L and one-way doors ask, full = nothing asks mid-run), so nothing changes for a project that sets no stage.
note: existing, done: guard categories and grants, and sampo ask raising a permission prompt that only the user's next typed prompt decides (plugin/lib/sampo/cli.py:6767 cmd_ask, plugin/lib/sampo/hooks.py:3020 pending_approvals, :6557 _grant, plugin/lib/sampo/grants.py); this stays the only way to grant a guard category and is never replaced: the stage table is a second, softer layer above it and the stricter of the two always wins (a stage set to auto never opens a guard door).
note: existing, done: sampo notify COMMAND runs the user's command with the message as $1 and records the last result and failures in a row in meta (plugin/lib/sampo/serve.py:3295 _notify, :3353 cmd_notify, doctor.check_notify); this becomes the notify-command channel, unchanged for existing users.
note: existing, done: doors sorts steps into two-way and one-way doors (plugin/lib/sampo/doors.py); sampo decide records defaults with --kind costly|outward for the final report (cli.py:7073 cmd_decide); the away summary on return (plugin/lib/sampo/away.py); the ledger and sampo trace (plugin/lib/sampo/ledger.py, core.py:5337 ledger_events); the settings schema of the two UIs (plugin/lib/sampo/settings.py). Children reuse these and build only the stage table, the ask record, the waiting, the channels, the digest, the rules and the drafts.
note: overlap, depend on it: T-10492 (one connector layer for chat, email, calendar, trackers, webhooks) owns every real outside service. This task defines only the Channel interface a connector registers to deliver an ask and take its reply, plus four built-in channels needing no service (terminal, notify command, inbox file, page); chat and phone delivery arrive when T-10492 registers its connectors, and every test here uses a fake channel. The outward-draft child holds the message and calls the connector's send through the same registry; it writes no connector.
note: overlap, depend on it: T-10493 (granular configuration, layered global, organization, project, task, shown in one place) owns the settings layering and the one editing place. This task keeps its own small table (mode per stage, layered machine profile, project meta, task key) behind policy_for(), so it works today; when T-10493 lands its schema reads and writes the same keys (stage.<name>.mode, stage.<name>.timeout, stage.<name>.channel) with no change here.
note: overlap, depend on it: T-6407 (Sampo Factory, organizations, roles, a web UI) owns organization and team tiers and the web page that views everything. This task reads an optional organization floor from the same layering (an organization may only tighten a stage, never loosen it) and exposes the pending asks and the action log as plain data a page can show; it builds no web UI and no account system. T-4311 (reach other machines) is the model for telling every session and box about a change; nothing here needs it.
note: overlap, depend on it: T-10491 (work beyond code) adds non-code task types; they use the same stage names, with outward as the stage for messages sent, purchases and posts. This task needs no non-code type to exist and changes nothing when one is added.
decision: the modes are exactly auto, ask, notify, off; a stage with no setting takes the default its autonomy level implies (policy_for(p, stage, task) never returns none); off is legal only where skipping the stage cannot lose work (review, ship, outward, intake of a source) and is refused with the reason at build and land.
decision: the stricter of the stage table and the guard always wins, and the table can only loosen what the autonomy level asked, never a guard category; an organization floor and a task key can tighten any layer, and ask beats auto at every layer (the Grok Bot rule: ask wins).
decision: an ask is answered only by a human: the terminal channel by the user's next typed prompt (the same consent reader as sampo ask), any other channel by a reply carrying the one-time token delivered only in that channel's message; an agent holds no token and sampo gate answer from an agent session is refused, the same way an agent cannot grant itself a category.
decision: ask-first never blocks the whole project: the task parks as awaiting-human with the ask id and the run takes the next queued task; an ask from background work expires after 30 minutes by default (stage.<name>.timeout), and on expiry the setting on_timeout chooses pause (default), deny or proceed-with-default (proceed only where decide records the default as costly or outward in the final report).
decision: a message the agent would send outward is a draft by default and only a human's send, or an ask answered yes, releases it; chat-requested sends follow the stage mode.
interface: hitl.policy_for(p, stage, task=None) -> {"mode": "auto"|"ask"|"notify"|"off", "timeout": seconds, "on_timeout": "pause"|"deny"|"proceed", "channels": [names], "why": [layer lines]}: the one function every stage asks, in plugin/lib/sampo/hitl.py
interface: hitl.STAGES = ("intake", "plan", "build", "review", "land", "ship", "outward"); hitl.MODES = ("auto", "ask", "notify", "off")
interface: hitl.gate(p, stage, task, summary, detail=None) -> {"go": bool, "mode": ..., "ask_id": id or None, "note": text}: called at a stage boundary; auto and notify return go True (notify queues its after-note), off returns go False with a note, ask files an ask, parks the task and returns go False
interface: hitl.open_ask(p, stage, task, summary, detail) -> ask dict {"id", "stage", "task", "summary", "tool", "params", "created", "expires", "channels", "token_hash", "state": "open"|"yes"|"no"|"expired"|"always"}, kept in meta pending_asks (separate from pending_approvals); hitl.answer(p, ask_id, answer, via, token=[REDACTED] -> ask dict, refused for an agent
interface: hitlchan.Channel (name, deliver(ask, text) -> bool, poll() -> list of (ask_id, answer, token)); hitlchan.REGISTRY, register(channel), deliver(p, ask) over the ask's channels, in plugin/lib/sampo/hitlchan.py; T-10492 connectors register here
interface: hitlrules.match(p, stage, tool, params) -> "allow"|"ask"|None over at most 20 plain rules of 1,000 characters each, ask winning; hitldraft.hold(p, task, channel, payload) -> draft id, hitldraft.send(p, draft_id, via) -> bool
note: companions: every new module adds an old-path shim in plugin/lib/ (fmhitl.py, fmhitlchan.py, fmhitlrules.py, fmhitldraft.py; test_rename_aliases wants one), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry in docs/map/files-lib-8.md; the child that adds the module does all three, which is why the children are ordered in one chain.
note: unverified here: how a hosted agent product such as Grok Bot expires and orders its approval cards comes from its public docs and search summaries (research-general.md section 5); the 30 minute expiry, ask-wins and the 20-rule cap are taken as defaults kept as data, so a correction is one line.
## Breakdown
[c1] The stage table and sampo gate show, set, explain
type: FEATURE
tier: M
files: plugin/lib/sampo/hitl.py, plugin/lib/fmhitl.py, plugin/lib/sampo/cli.py, plugin/tests/test_hitl_policy.py, MASTER.md, docs/map/files-lib-8.md
covers: 1
criterion: policy_for returns auto, ask, notify or off for each of the seven stages, taking the task key over the project over the machine profile over the default the autonomy level implies, ask winning over auto and an organization floor only tightening, refuses off for build and land, and sampo gate set, show and explain read and write it and name the deciding layer :: python3 plugin/tests/run.py test_hitl_policy
step: failing tests over a fixture project, one case per layer pair and per refusal
step: plugin/lib/sampo/hitl.py with STAGES, MODES, policy_for and its layer reader (meta key stages, profile key, task key stage_<name>); the gate verb registered lazily in cli.py; its fmhitl.py shim, MASTER.md bullet and docs/map entry

[c2] An ask files a card and only a human answers it
type: FEATURE
tier: M
files: plugin/lib/sampo/hitl.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hitl_ask.py
after: c1
covers: 2
criterion: open_ask stores a card with stage, task, tool, redacted parameters, expiry and a token hash in meta pending_asks, sampo gate pending lists it, the user's next typed prompt at the terminal answers yes, no or always, a token-less answer from an agent session or a print-mode prompt is refused, a wrong token is refused and a right one is single-use, and no answer ever grants a guard category :: python3 plugin/tests/run.py test_hitl_ask
step: failing tests with a fixture prompt hook call for the user's reply, one for a print-mode reply and one for a wrong token
step: hitl.open_ask, answer, pending and the redaction through core.redact; the prompt hook reads a reply to the oldest open terminal ask through the same consent reader pending_approvals uses (hooks.py:3020), as a separate list

[c3] The run waits, goes on or skips by the setting
type: FEATURE
tier: M
files: plugin/lib/sampo/hitl.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/release.py, plugin/tests/test_hitl_stages.py
after: c2
covers: 3
criterion: hitl.gate parks a task as awaiting-human on ask and the next queued task is taken, goes on for auto and notify, returns go False for off where legal, an unanswered ask past its timeout pauses, denies or proceeds by on_timeout (proceed recorded with sampo decide as costly or outward), and the plan, land and ship boundaries call it so that plan=ask holds an L plan, land=ask holds a train merge and ship=notify ships and queues its after-note :: python3 plugin/tests/run.py test_hitl_stages
step: failing tests with a fixture task per stage and a patched clock for the expiry
step: hitl.gate and expire; one guarded call at each boundary (plan approval in core, land in train._run before the fast-forward, ship in release.ship), reading the autonomy-derived default when no stage is set so an unconfigured project behaves exactly as before

[c4] Channels: the interface, four built-ins and a fake
type: FEATURE
tier: M
files: plugin/lib/sampo/hitlchan.py, plugin/lib/fmhitlchan.py, plugin/lib/sampo/serve.py, plugin/tests/test_hitl_channels.py, MASTER.md, docs/map/files-lib-8.md
after: c3
covers: 4
criterion: an ask is delivered to each channel of its setting in order and a failed delivery is recorded and the next channel tried, the terminal, notify-command (the existing _notify, unchanged for a project with no stage set), inbox-file and page channels each deliver and take a reply, a fake channel registered by a test takes an answer carrying the token and rejects one without it, and sampo gate channels and sampo gate test NAME list and probe them :: python3 plugin/tests/run.py test_hitl_channels
step: failing tests with the fake channel and a failing channel first in the list
step: hitlchan.py with Channel, REGISTRY, register, deliver and poll and the four built-ins; serve._notify becomes the notify-command channel's transport with its meta result record kept; its shim, MASTER.md bullet and docs/map entry; T-10492 connectors later register here

[c5] Notify after, the digest and the absent user
type: FEATURE
tier: M
files: plugin/lib/sampo/hitl.py, plugin/lib/sampo/hitldigest.py, plugin/lib/fmhitldigest.py, plugin/lib/sampo/away.py, plugin/tests/test_hitl_digest.py, MASTER.md, docs/map/files-lib-8.md
after: c4
covers: 5
criterion: notify-mode events queue and one digest goes out through the channels only when the queue clears its bar (a count or an urgent event), an empty queue sends nothing, and a user with no reply or prompt past the absence limit gets the asking stages paused with one note and the asks kept for their return, while a reply resumes them :: python3 plugin/tests/run.py test_hitl_digest
step: failing tests with a patched clock and the fake channel of c4
step: hitldigest.py with the queue, the bar and send; the absence check in away.py reading the last prompt time; its shim, MASTER.md bullet and docs/map entry

[c6] Always allow saves a rule; rules answer later asks
type: FEATURE
tier: M
files: plugin/lib/sampo/hitlrules.py, plugin/lib/fmhitlrules.py, plugin/lib/sampo/hitl.py, plugin/tests/test_hitl_rules.py, MASTER.md, docs/map/files-lib-8.md
after: c5
covers: 6
criterion: an answer of always saves a plain rule from the card, hitlrules.match answers the same later ask allow without a human, a rule that says ask beats one that says allow, a twenty-first rule or one over 1,000 characters is refused, an organization rule may only tighten, and a rule never answers for a guard category :: python3 plugin/tests/run.py test_hitl_rules
step: failing tests over a rule file fixture, one case per refusal
step: hitlrules.py with match, add, remove, list (sampo gate rules) and the cap; hitl.open_ask asks match first and records the rule id that answered; its shim, MASTER.md bullet and docs/map entry

[c7] Outward messages are drafts until a human sends them
type: FEATURE
tier: M
files: plugin/lib/sampo/hitldraft.py, plugin/lib/fmhitldraft.py, plugin/lib/sampo/hitl.py, plugin/tests/test_hitl_draft.py, MASTER.md, docs/map/files-lib-8.md
after: c6
covers: 7
criterion: hitldraft.hold saves a message an agent would send (channel, recipient, body, task) as a draft and sends nothing, sampo gate drafts lists it, a human's send or an ask answered yes releases it through the registered fake connector exactly once, an edit before sending keeps the draft id, and outward=auto sends at once while outward=off drops it with a note :: python3 plugin/tests/run.py test_hitl_draft
step: failing tests with a fake connector registered in hitlchan.REGISTRY that records what it was sent
step: hitldraft.py with hold, list, edit, send and drop; hitl.gate for the outward stage calls hold; its shim, MASTER.md bullet and docs/map entry

[c8] One action log and the doctor checks
type: FEATURE
tier: M
files: plugin/lib/sampo/hitl.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/tests/test_hitl_log.py, plugin/tests/test_hitl_integration.py
after: c7
covers: 8
criterion: sampo gate log lists every ask, answer, expiry, auto-pass, rule answer and draft from the ledger with who or what decided and the channel, as text and as json a page can show, and sampo doctor warns on an ask open past its expiry and on a channel with three failures in a row and passes otherwise :: python3 plugin/tests/run.py test_hitl_log
step: failing tests that file one of each event and read the log and the doctor result
step: ledger events written at each hitl transition in c2 to c7's functions; hitl.log reads core.ledger_events; doctor.check_hitl beside check_notify; the log verb in cli.py; then the end-to-end test_hitl_integration over a fixture project and the fake channel
## Integration
criterion: a fixture project with plan=ask over a fake channel, ship=notify and outward=draft runs one task end to end: the plan stops with a card on the fake channel and the task parks, a wrong token is refused and the right one releases it, the build and land go on, the ship goes on and its after-note reaches the digest, an outward message sits as a draft until released, the action log shows each step, and the same project set to every stage auto runs with no card at all :: python3 plugin/tests/run.py test_hitl_integration
covers: 1, 2, 3, 4, 5, 6, 7, 8
## Children
c1 → T-10552  The stage table and sampo gate show, set, explain  (block 07145cfc)
c2 → T-10553  An ask files a card and only a human answers it  (block 7ed5ab64)
c3 → T-10554  The run waits, goes on or skips by the setting  (block 67b85728)
c4 → T-10555  Channels: the interface, four built-ins and a fake  (block 709fe112)
c5 → T-10556  Notify after, the digest and the absent user  (block ea9c3bac)
c6 → T-10557  Always allow saves a rule; rules answer later asks  (block 41778c54)
c7 → T-10558  Outward messages are drafts until a human sends them  (block 0e57d927)
c8 → T-10559  One action log and the doctor checks  (block 56e548ad)
