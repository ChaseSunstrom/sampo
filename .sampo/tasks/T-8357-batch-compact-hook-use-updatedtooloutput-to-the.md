---
id: T-8357
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/hooks/compact, plugin/hooks/hooks.json, plugin/tests/test_compact.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/serve.py, plugin/tests/test_replay.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_ecosystem.py]
depends_on: []
source: user
created: 2026-11-29T23:26:36Z
updated: 2026-12-03T12:51:42Z
asked: derived
batch: [T-6945, T-6946, T-7041, T-7079, T-7426, T-7427, T-7429]
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
---
# Batch: Compact hook: use updatedToolOutput to …; The installed plugin's compact hook pri…; Check whether a PostToolUse …
## Raw request
> T-6945: Compact hook: use updatedToolOutput to replace Read and MCP tool output too, not only Bash (noticed by T-6149's builder)
> T-6946: The installed plugin's compact hook prints a bare full-output path; it should name 'sampo out' so the reader knows how to open it (noticed by T-6149)
> T-7041: FEATURE: Check whether a PostToolUse hook can replace Read, Grep and MCP output in Claude Code. Schema in 2.1.332 takes updatedToolOutput for any tool; the runtime gate that drops a rewrite is unresolved. If it applies, widen the compact-output matcher (plugin/hooks/compact) to those tools with tests per response shape (T-6149 follow-up)
> T-7079: FEATURE: state once which Claude Code lines a mod cannot restyle (the 'Ran N stop hooks' line is CC's own, with 3 Stop hooks here: Sampo's 2 plus the user's shepherd-on-stop.sh) and make the mod's own hook output say so, see T-3162.
> T-7426: FEATURE: Stable codes for every land, pilot and runner hold or refusal (e.g. LAND-PILOT-NOT-STARTED, LANE-LEFTOVER-IGNORED): each one counted per hour; past a threshold (N lanes or M hours) eco.capture_once files one task keyed by the code with three sample lanes and the log line
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
> T-7427: FEATURE: Runner self-capture: "slots free, none filled" for 10 minutes with a non-empty queue files a task naming the biggest blocking reason (files of unlanded lanes, held, deps, plan gap) with the lanes it names; a runner that regresses after a restart goes back to the last good trunk commit and files the cause
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
> T-7429: FEATURE: Missed-alarm replay test: a fixture replays a trimmed copy of 2026-11-27's runner journal, land.log and pilot ledger and asserts every cause A–F above becomes a self-filed task or an action within its alarm window
> CONTEXT: User 2026-11-27: "why is landing taking so long? and how can we make it so the runner/pilot can capture tasks on their own and such? literally everything possible, etc."
> CONTEXT: Measured 2026-11-27: builder-done to on trunk median 39.97 h, p90 136 h; 53 lanes returned and not landed, 16 parked past 2 h, 100 at the pilot stage; the runner says every minute "7 slot(s) free, none filled; 138 waits on an unlanded lane's files". Causes: A pilot refused closed tasks (T-7414), B take-back gaps (T-7386; blocked and capped lanes still get no action), C ~52 hand closes (T-7329, T-7411, T-6137, T-7044), D EXCEPTION_TRIES dead-ends, E denied lens reads (T-7418), F empty NUMBERS. Every one was found by the lead reading logs hours or days later.
> CONTEXT: Brainstorm record: research brainstorm-20261127 (266 ideas, 6 lenses, 4 rounds). Existing pieces to build on, not duplicate: eco.capture_once (core.py ~9120, repeat-exception andon), watchdog.hoist (stage alarms), lanepilot's deferred out-of-scope findings, train_base_red captures.
> MUST: everything general (any repo and language), works headless and in the Claude Code plugin; the SubagentStop hook path reads no git and runs no subprocess; Haiku-first, cheap; every self-filed task is deduped by a stable key and carries its evidence line.
> NEVER: a lead turn needed for a routine stuck lane; a finding that only prints to a log.
## Interpretation
Seven members in two halves. Half 1, the compact output mod: T-6945 and T-7041 widen the compact hook's PostToolUse rewrite (plugin/hooks/compact, matcher in plugin/hooks/hooks.json:34-132) from Bash to Read, Grep and MCP output, but only if Claude Code applies updatedToolOutput for those tools; T-6946 makes the printed full-output path name 'sampo out'; T-7079 states once which Claude Code lines a mod cannot restyle (the 'Ran N stop hooks' line) and makes the mod's output say so. Half 2, the capture chain for a slow land: T-7426 gives every land, pilot and runner hold a stable code counted per hour, and past a threshold eco.capture_once (eco.py:38) files one task keyed by the code; T-7427 makes the runner file a task when slots stay free with a non-empty queue for 10 minutes; T-7429 is a replay test of 2026-11-27's journal that asserts causes A-F each become a task or action. Reading 1 (chosen): two separate changes sharing one plan, because the replay test (T-7429) checks both halves. Reading 2 (ruled out): ship the compact mod alone first; ruled out because the brief names the land chain as the user's main ask and the mod work is small.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6945, T-7041, T-6946 and T-7079: the compact rewrite covers Read, Grep and MCP output per response shape, names 'sampo out', and the mod states which Claude Code lines it cannot restyle — verify with `python3 plugin/tests/run.py test_compact`
- [ ] T-7426: every land, pilot and runner hold has a stable code counted per hour, and past a threshold eco.capture_once files one task keyed by the code with three sample lanes — verify with `python3 plugin/tests/run.py test_ecosystem`
- [ ] T-7427: slots free with a non-empty queue for 10 minutes files one self-captured task naming the biggest blocking reason, deduped by key — verify with `python3 plugin/tests/run.py test_serve -k SelfCapture`
- [ ] T-7429: a replay of the trimmed 2026-11-27 journal, land.log and pilot ledger makes every cause A-F a task or an action inside its alarm window — verify with `python3 plugin/tests/run.py test_replay`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build on eco.capture_once and watchdog.hoist, add the stable codes at each existing hold site, and widen the compact matcher after a probe shows the rewrite applies; fails if: a hold site has no code yet, then add one at that site. 2. new capture service: a separate daemon that reads the journals and files tasks; likely outcome: a second source of truth that drifts from the runner and needs its own state. 3. do less: keep the compact mod on Bash only and file the codes as log lines; likely outcome: the replay test has nothing to assert, and the user's 'a finding that only prints to a log' rule is broken. Choice 1 (75%): reuse capture_once and the existing hold sites; the replay test then proves the chain end to end.
## Risks and rollback
The SubagentStop path must read no git and run no subprocess. A widened compact matcher must not rewrite MCP output that carries secrets; keep the rewrite to the same shapes the tests cover. The stable-code threshold must dedupe by key or it files a task per hour.
## Execution prompt
## Steps
1. [ ] T-6945/T-6946/T-7079 red-first: add a Read and an MCP case to plugin/tests/test_compact.py; first probe whether updatedToolOutput applies to Read in the installed Claude Code (T-7041), then widen the matcher in plugin/hooks/hooks.json and the rewrite in plugin/hooks/compact.  <- CURRENT
2. [ ] T-7426 red-first: a HoldCodes case in plugin/tests/test_ecosystem.py for the threshold and dedupe; add stable codes at the land, pilot and runner hold sites in plugin/lib/sampo/lanepilot.py and plugin/lib/sampo/eco.py.
3. [ ] T-7427 red-first: a SelfCapture case in plugin/tests/test_serve.py with a fake clock (10 minutes); implement in plugin/lib/sampo/serve.py using eco.capture_once.
4. [ ] T-7429 red-first: a replay fixture in plugin/tests/test_replay.py built from a trimmed copy of the journal; assert causes A-F each map to a task or action.
5. [ ] Per step run only the new case; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:36Z created
- 2026-11-30T06:41:04Z overlap: T-8662 (in T-8673) gives every refusal one parseable next command; T-7426's stable hold codes should use the same helper (brainstorm T-8623)
- 2026-12-01T03:45:29Z set scope=['plugin/hooks/compact', 'plugin/hooks/hooks.json', 'plugin/tests/test_compact.py', 'plugin/lib/sampo/eco.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_replay.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_ecosystem.py']
- 2026-12-03T12:51:42Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
