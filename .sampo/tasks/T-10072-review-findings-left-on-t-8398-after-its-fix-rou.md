---
id: T-10072
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py, plugin/web/live/index.html, plugin/web/live/live.js, plugin/tests/test_control.py, plugin/lib/sampo/events.py, plugin/lib/sampo/say.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/tests/test_sampo_say.py, plugin/tests/test_live_map_coverage.py]
depends_on: []
source: discovered
created: 2026-12-02T15:41:15Z
updated: 2026-12-02T15:41:15Z
asked: derived
deferred_from: T-8398
inferred_deps: [T-8398]
inferred_why: T-8398: named in its request
---
# Review findings left on T-8398 after its fix rounds
## Raw request
> The lane pilot accepted T-8398 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/say.py:26 A steer addressed to a lane id such as T-8398 passes the 6-character check, so say.post writes it with to 'T-8398' and logs an events row with outcome 'sent', but bus._addressed only matches 'all' or a session-id prefix, so no session or runner ever reads it
> - intent: MEDIUM plugin/tests/test_live_map_coverage.py:132 The coverage test passes if successful verbs write no row: the source-text check at line 132 is satisfied by the error-path call at cli.py:14806, and the per-verb loop at lines 138-146 calls cli._verb_event directly rather than through cli.ma
> - intent: MEDIUM plugin/lib/sampo/events.py:18 The request says every pilot review, train, runner slot and gate emits an event, but no code emits kind 'pilot' or 'train', the runner emits one row only per steering message it reads (say.py:47-50), not per tick or slot, and the land train run by the run
> - intent: MEDIUM plugin/lib/sampo/say.py:47 A decision message (requirement or question) starts no conductor and the pilot never reads the inbox: runner_tick only writes an events row with outcome 'decision' (say.py:47-50), needs_decision (say.py:39-41) has no production caller, and lanepilot.py has n
> - intent: MEDIUM plugin/lib/sampo/cli.py:12221 The request asks for one inbox reachable from the CLI, the web console and the phone, but only the CLI verb is added. The AC (test_sampo_say) covers only the CLI, and CHANGELOG.md:13 and MASTER.md:359 present `sampo say` as the shipped inbox with no note 
> - intent: MEDIUM plugin/lib/sampo/cli.py:14755 No production emitter sets cost, and the hook, runner and say rows carry no task or lane, so the request's cost field is always 0 and the map's lane and tool-call zooms put every hook row under '-'. Only the verb row sets lane (cli.py:14755) and only the 
> - intent: LOW plugin/tests/test_live_map_coverage.py:187 The hook half of the coverage test checks only that hooks.json has a non-empty key list and that the strings '_hook_event(' and '_EVENTS.emit("hook"' appear in source, so a hook that bypasses hooks.run would pass.
> - adversary: MEDIUM plugin/lib/sampo/bus.py:851 A mail.jsonl row whose t is a Python int too large for a float passes _mail's isinstance and finite checks, then _num's float(v) at bus.py:131 raises OverflowError outside the try in _mail (bus.py:848-850 catches only OSError and ValueError). unread then
> - adversary: MEDIUM plugin/lib/sampo/bus.py:106 A builder whose CLAUDE_CODE_SESSION_ID and FOREMAN_SESSION_ID are unset runs sampo say --to all 'stop and drop your lane': say.py:60 passes cli.session(), which is core.py:4983 reading only the environment, bus.py:106 stores from as 'user', and every ses
> - adversary: LOW plugin/lib/sampo/say.py:25 A six-character target made only of non-word characters, such as '......', passes the length check at say.py:25; bus.send's _sid (bus.py:106) turns it into '', no session matches an empty target (bus.py:119-121), yet post still writes the row and emits outco
> - edge: MEDIUM plugin/lib/sampo/bus.py:131 A mail.jsonl row whose "t" is a 400-digit integer passes _num's `v - v == 0` test, then float(v) raises OverflowError; _mail (bus.py:846-851) catches only OSError and ValueError, so the error escapes unread (bus.py:140) into runner_tick (say.py:47), the serve
> - edge: MEDIUM plugin/lib/sampo/bus.py:121 A mail row whose "to" is a non-string truthy value (for example 12345678) reaches len(to) in _addressed, raising TypeError from _for (bus.py:125) inside unread (bus.py:147) and watch (bus.py:395); _mail normalises only t (bus.py:851), so the error follows the
> - edge: LOW plugin/lib/sampo/say.py:25 The 6+ character length check runs on the raw --to value, but bus.send stores _sid(to) (bus.py:106), which strips every non-word character except hyphen; a target like '......' is written with "to": "", which no session ever matches (bus.py:121), and the command 
> - edge: LOW plugin/lib/sampo/hooks.py:143 run()'s finally calls _hook_event on every exit, so a hook whose _run raised still writes a row with outcome "ok" (hooks.py:155), which misreports a failed hook as a clean one.
> - edge: LOW plugin/lib/sampo/say.py:35 The runner's seen mark is the single file seen-runner in the machine-wide bus dir (say.py:13, bus.py:28-29, bus.py:139), so with two runners on one machine (two projects, two sampo run processes) the first to tick marks each broadcast read and the other never see
> - edge: LOW plugin/lib/sampo/bus.py:849 A row with an integer of more than 4300 digits makes json.loads raise ValueError, which _mail turns into return [] (bus.py:849-850), so every session and the runner see no mail at all until that row is removed, with no error.
> - maintainer: MEDIUM plugin/tests/test_live_map_coverage.py:132 The verb coverage test passes with the success-path emitter deleted: removing plugin/lib/sampo/cli.py:14808 leaves the substring '_verb_event(' in cli.main via the error call at cli.py:14806, and the per-verb loop (lines 138-146) calls cl
> - maintainer: MEDIUM plugin/tests/test_live_map_coverage.py:188 The hook coverage test never calls hooks.run; it only greps source for '_hook_event(' and '_EVENTS.emit("hook"' (lines 188-189), so a hook path that writes no row still passes, and hooks/fast (lines 2-3) says the native sampo-fast answers
> - maintainer: MEDIUM plugin/lib/sampo/events.py:17 The module docstring (lines 1-2) and the STAGES comment for 'runner' say every runner tick and pilot review writes a row, but the only emit with kind 'runner' is say.py:50, one row per steer read, so a runner tick with an empty inbox writes no runner_
> - maintainer: LOW plugin/lib/sampo/cli.py:12225 The steer kind list is written three times (say.KINDS at say.py:11, bus.TYPES at bus.py:24, and this argparse choices literal), so a kind added to say.KINDS is refused by `sampo say --kind` as an invalid choice.
> - maintainer: LOW plugin/tests/test_live_map_coverage.py:145 Several assertions restate the implementation: line 145 computes the expected kind with the same events.verb_stage the code uses, line 135 asserts the dict literal STAGES['verb']=='verb', and line 219 asserts the key set of the dict it just 
> - maintainer: LOW plugin/lib/sampo/cli.py:14755 _verb_event writes args.id into the row's lane field as well as task, so for a task verb the map's lane zoom groups by task id, and test_a_positional_named_like_a_verb_does_not_pick_the_stage (test_live_map_coverage.py:157) pins that meaning for the fiel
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
- 2026-12-02T15:41:15Z created
## Follow-ups captured
