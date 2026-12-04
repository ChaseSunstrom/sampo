---
id: T-5045
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:01:21Z
updated: 2026-11-30T11:02:37Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:59:11Z
plan0_scope: []
inferred_deps: [T-4226]
inferred_why: T-4226: named in its request
reviewed_tip: 6a166c75de30fdb33e9520bb0d584d636fbc7b32
lane_stop_tip: beb73f76f532fb54f552ab1f88b03f738040deb0
recoveries: [red_after_merge@2026-11-21T21:35:09Z]
lane_stop: merged 2026-11-22T08:00:20Z
review_tree: b5bcaea8b4e6
changes_asked: a10cfc62478b987c3
changes_asked_at: 2026-11-22T04:08:26Z
changes_asked_tree: b5bcaea8b4e6
accepted_at: 1795321978.7
verified: strong
unproven: [docs]
---
# A builder subagent stuck in one tool call is noticed within minutes (slice of T-4320, T-4226)
## Raw request
> A builder subagent stuck in one tool call is noticed within minutes (slice of T-4320, T-4226)
## Interpretation
Reading 1 (chosen): the PreToolUse typed stamp (core.stamp_typed) already carries agent id; add the command text, and a selfcheck check lists stamps with an agent whose running call is older than a limit, naming agent, command, age and action (stop it or message it). Reading 2 (ruled out): a model-based watcher, because no model call is wanted and the stamp has the facts. The fm-builder brief already gives every test command a timeout (plugin/agents/fm-builder.md:37).
## Assumptions (confidence)
## Acceptance criteria
- [x] a subagent tool call running past the limit is named with agent, command and age plus the action, within the drive/timer tick, on any project — verify with `python3 plugin/tests/run.py test_stuck_agent_call`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend stamp_typed with a command field (core.py:807, hooks.py:2304) and add a stuck_agent_calls check to selfcheck.CHECKS (selfcheck.py:194) beside slow_jobs; likely outcome: the note reaches the drive/ahead line within minutes. 2) do less: only shorten builder timeouts; fails if a call without timeout still hangs for hours. 3) new daemon polling processes; fails on cost and complexity. Choice 1 (85%): reuses the stamp and selfcheck path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/agents/fm-reproducer.md; past FIXes T-4826.
## Execution prompt
## Steps
1. [x] stamp the call's command on the typed stamp, add a selfcheck check that names stuck agent calls, test first in plugin/tests/test_stuck_agent_call.py
## Resume here
## Docs impact
docs/map/files-lib-4.md (fmselfcheck line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 10 tests in 16.9s (1 jobs, 8 at a time; slowest: StuckAgentCall 2s; cpu 10.5 s) / OK [ran] [tree 2c65bfab1ccc] [world c30dcdb9a4] (2026-11-18T22:01:46Z)
- (step 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 10 tests in 16.9s (1 jobs, 8 at a time; slowest: StuckAgentCall 2s; cpu 10.5 s) / OK [ran] [tree 2c65bfab1ccc] [world c30dcdb9a4] (2026-11-18T22:01:46Z)
- (step 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 8 at a time; slowest: ; cpu 3.7 s); 10 more green in the cache / OK [ran] [tree 2c65bfab1ccc] [world c30dcdb9a4] (2026-11-18T22:01:58Z)
- (step 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 16 tests in 13.1s (1 jobs, 8 at a time; slowest: StuckAgentCallReview 4s; cpu 6.7 s); 10 more green in the cache / OK [ran] [tree b57eeb2e8d3a] [world c30dcdb9a4] (2026-11-18T23:08:17Z)
- (audit intent) `Read diff vs criterion, followed lane helpers, Stop sweep, act loop, tick` → changes needed (cwd filter for lane folders, Bash-only, no trigger while parent waits); all fixed in ac10e57a6 with tests first [tree 5594a56bf914] (2026-11-18T23:08:54Z)
- (audit adversary) `Followed tool_use_id into filename, command/agent text into notify path, stamp forging` → ok: no exploitable path (filename sanitised and cut to 80, notify never takes shell text, calls dir guarded) [tree 5594a56bf914] (2026-11-18T23:08:55Z)
- (audit edge) `Dedupe in act, stamp lifetimes, boot-id absence, denied/interrupted calls, cwd fallback` → second hang same day was never told: fixed via level=newest stamp start; stale-stamp lifetime low, noted [tree 5594a56bf914] (2026-11-18T23:08:55Z)
- (audit operator) `Costed hooks per tool call and per subagent Pre; checked docs/map against code` → ok: small bounded cost like the typing stamp; docs/map matches [tree 5594a56bf914] (2026-11-18T23:08:55Z)
- (audit maintainer) `Checked each test against the code whose removal should turn it red` → low: SessionEnd, housekeeping, +N more untested; helpers copy typed ones [tree 5594a56bf914] (2026-11-18T23:08:56Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-25 && python3 plugin/tests/run.py test_stuck_agent_call 2>&1 | tail -30` → ✗ exit 1 · Ran 31 tests in 14.4s (3 jobs, 8 at a time; slowest: StuckAgentCallReview 3s, StuckAgentCall 1s, StuckAgentCallSecond 1s; cpu 9.3 s) / FAILED (1 classes: test_stuck_agent_call.StuckAgentCallSecond) [ran] [tree c3714642b6ed] [world c30dcdb9a4] (2026-11-19T17:08:09Z)
- (audit intent) `fm-reviewer 2026-11-19: fm-reviewer checked the three fix claims of beb73f76f against selfcheck.py, core.py and hooks.py, and grepped every caller of selfcheck.notify and serve._notify` → met: homes come from the main checkout (main_worktree or p.root), the stamp stores plain(redact(cmd))[:400] and the Hit redacts again on read, the hook tick passes tell=notify_detached; risk.py and blocked.py still call notify unchanged [tree 5c21bd5b139b] (2026-11-19T17:21:38Z)
- (audit adversary) `fm-reviewer 2026-11-19: followed the command text through the stamp file, Hit, alerts.jsonl, the tell, the self_tell event, notify-send and the user's notify command; looked for injection into the detached child` → holds: every sink after the Hit gets the redacted string; the child is python -I -c with a constant and the text as argv data, no shell; residual LOW: a token split by a zero-width character is stored unredacted on disk until the call ends [tree 5c21bd5b139b] (2026-11-19T17:21:38Z)
- (audit edge) `fm-reviewer 2026-11-19: read plain, redact, main_worktree, _lane_homes and _spawn; traced FOREMAN_NO_BACKGROUND and failure paths` → met: no background flag leaves the alerts row as the record; spawn and git failures fall back; LOW: plain drops newlines so a multi-line command reads glued in the alert [tree 5c21bd5b139b] (2026-11-19T17:21:38Z)
- (audit operator) `fm-reviewer 2026-11-19: costed the hook path per tool call, the once-a-minute rate limit and the child` → met: one stat per stamped call; once a minute a listing, small reads and one git rev-parse from a lane; the 10-30 s notifier is off the hook path (a nice-19 Popen, ~1 ms) [tree 5c21bd5b139b] (2026-11-19T17:21:38Z)
- (audit maintainer) `fm-reviewer 2026-11-19: compared notify, deliver and notify_detached for drift; read the tests and the map entry` → met with nits: the alerts row is written in two identical places, and no test runs the detached child's command; the map clause is edited in place (one line, 1917 characters) [tree 5c21bd5b139b] (2026-11-19T17:21:39Z)
- (ac 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 31 tests in 23.3s (3 jobs, 16 at a time; slowest: StuckAgentCallReview 4s, StuckAgentCall 2s, StuckAgentCallSecond 1s; cpu 15.5 s) / OK [ran] [tree b5bcaea8b4e6] [world c30dcdb9a4] (2026-11-21T21:37:06Z)
- (audit intent) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: stuck_agent_calls resolves homes before checking for stuck calls (selfcheck.py:233), non-atomic minute gate (hooks.py:2406), long legit tools counted as stuck after 12 min (hooks.py:2394) [tree c24ff3b0c7e3] (2026-11-22T03:18:04Z)
- (audit adversary) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: stuck_agent_calls resolves homes before checking for stuck calls (selfcheck.py:233), non-atomic minute gate (hooks.py:2406), long legit tools counted as stuck after 12 min (hooks.py:2394) [tree c24ff3b0c7e3] (2026-11-22T03:18:04Z)
- (audit edge) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: stuck_agent_calls resolves homes before checking for stuck calls (selfcheck.py:233), non-atomic minute gate (hooks.py:2406), long legit tools counted as stuck after 12 min (hooks.py:2394) [tree c24ff3b0c7e3] (2026-11-22T03:18:05Z)
- (audit operator) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: stuck_agent_calls resolves homes before checking for stuck calls (selfcheck.py:233), non-atomic minute gate (hooks.py:2406), long legit tools counted as stuck after 12 min (hooks.py:2394) [tree c24ff3b0c7e3] (2026-11-22T03:18:05Z)
- (audit maintainer) `fm-reviewer (Sonnet) reviewed the merge's net change (merge^1..merge) on trunk foreman/build on 2026-11-21, five lenses, after a recovery builder redid the lane` → approve with nits: LOWs: stuck_agent_calls resolves homes before checking for stuck calls (selfcheck.py:233), non-atomic minute gate (hooks.py:2406), long legit tools counted as stuck after 12 min (hooks.py:2394) [tree c24ff3b0c7e3] (2026-11-22T03:18:05Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → → changes needed: HIGH act(checks=subset) in the minute tick wipes every other check's acted and first state (selfcheck.py:731), defeating the action caps and the 2 h escalation; MEDIUM a lone hang is not ticked within minutes [tree 8d6088ac117c] (2026-11-22T04:09:54Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: the tick runs ahead of the guard with no deadline check (plausible, unproven) [tree 8d6088ac117c] (2026-11-22T04:09:55Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: empty-cwd stamps leak across projects; selfcheck-act.json written without a lock [tree 8d6088ac117c] (2026-11-22T04:09:55Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: a duplicate map entry; the per-minute tick cost is unmeasured [tree 8d6088ac117c] (2026-11-22T04:09:56Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → → changes needed: the review subclass doubles 10 tests and no test pins that a subset act keeps other checks' state [tree 8d6088ac117c] (2026-11-22T04:09:56Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: all seven findings fixed at their causes; the subset prune keeps other checks' state [tree 1d339f76a0fc] (2026-11-22T04:32:57Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree 1d339f76a0fc] (2026-11-22T04:32:57Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW a tick cut after the tell re-tells a minute later; the act-state write is unlocked against the Stop sweep [tree 1d339f76a0fc] (2026-11-22T04:32:57Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW while any stamp exists every PreToolUse pays a parse plus find_project [tree 1d339f76a0fc] (2026-11-22T04:32:57Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW three older fmselfcheck map duplicates predate this task [tree 1d339f76a0fc] (2026-11-22T04:32:57Z)
- (ac 1) `python3 plugin/tests/run.py test_stuck_agent_call` → exit 0 · Ran 29 tests in 32.6s (4 jobs, 16 at a time; slowest: StuckAgentCallReview 3s, StuckAgentCall 3s, StuckAgentCallThird 2s; cpu 12.8 s; waited 10 s of 33 s wall for a slot (30%), 16 s summed over jobs) / OK [ran] [tree 1f0cd781a357] [world c30dcdb9a4] (2026-11-22T09:01:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a166c75d)` → as recorded before the merge, after lane tip 6a166c75d [tree 1f0cd781a357] (2026-11-22T09:01:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a166c75d)` → as recorded before the merge, after lane tip 6a166c75d [tree 1f0cd781a357] (2026-11-22T09:01:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a166c75d)` → as recorded before the merge, after lane tip 6a166c75d [tree 1f0cd781a357] (2026-11-22T09:01:47Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a166c75d)` → as recorded before the merge, after lane tip 6a166c75d [tree 1f0cd781a357] (2026-11-22T09:01:47Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6a166c75d)` → as recorded before the merge, after lane tip 6a166c75d [tree 1f0cd781a357] (2026-11-22T09:01:47Z)
## Log
- 2026-11-18T21:01:21Z created
- 2026-11-18T21:01:52Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_stuck_agent_call`
- 2026-11-18T21:53:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5045.builder.md
- 2026-11-18T21:58:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5045.builder.md
- 2026-11-18T21:59:11Z focused
- 2026-11-18T21:59:11Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:52:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T17:06:40Z focused
- 2026-11-19T17:21:36Z review nit (LOW) plugin/lib/sampo/core.py:1022: redaction runs before plain(), so a secret split by a zero-width character is stored unredacted in state/calls until the call ends (the alert stays clean: the Hit redacts again) Fix: redact(plain(str(command)))[:CALL_CMD], or redact again after plain
- 2026-11-19T17:21:37Z review nit (LOW) plugin/lib/sampo/core.py:1022: plain() removes newlines and tabs, so a multi-line command is glued together in the stamp and the alert Fix: fold whitespace to single spaces before plain()
- 2026-11-19T17:21:37Z review nit (LOW) plugin/lib/sampo/hooks.py:2354: the once-a-minute gate is a non-atomic mtime check then open('w'): two subagents in the same millisecond both tell the same hang Fix: take the stamp with O_CREAT|O_EXCL on a per-minute name, or flock around act
- 2026-11-19T17:21:37Z review nit (LOW) plugin/tests/test_stuck_agent_call.py:252: every test mocks _spawn, so nothing runs the detached child's command; a break there would silently end desktop delivery Fix: one test that runs the _spawn argv with a notify command writing a file
- 2026-11-19T17:21:39Z check started on beb73f76f (pid 2091941, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5045.log)
- 2026-11-19T17:21:39Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:57:34Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:33Z land: parked: takes docs/map/files-lib-4.md (93342 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-21T21:35:09Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_c3d9fea7-18b-25 removed, work kept on worktree-wf_c3d9fea7-18b-25 — recovery 1 of 2: red after merge
- 2026-11-21T21:35:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5045.builder.md
- 2026-11-21T21:36:22Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0a84316f8ef3f94f: its start point is now this checkout's (was cae11e48d); work done in the other is not in this diff
- 2026-11-21T21:36:22Z focused
- 2026-11-22T02:28:18Z merged worktree-agent-a0a84316f8ef3f94f in merge train
- 2026-11-22T08:00:20Z merged worktree-agent-a0a84316f8ef3f94f in merge train
- 2026-11-22T09:02:06Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:02:25Z done
- 2026-11-22T09:02:25Z land: close commit pending
- 2026-11-22T09:02:46Z committed 66084d936 (1 file)
- 2026-11-22T09:02:50Z land: close committed
- 2026-11-22T09:02:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0a84316f8ef3f94f
- 2026-11-30T11:02:37Z not reverted: test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_overrefusal.HeredocFilterTail, test_guard_sampo.SameAsFm, test_guard_writer_index.Allowed, test_guard_writer_index.Reach, test_guard_writer_index.Refused, test_pass4.GuardHeredoc, test_speed_promises.Live, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 3bccd04ed's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4747-recheck: Verdict: changes needed.** The stamp is the right design, but its time windows and its spend-on-refusal rule let typed text through. Two hooks.j…
- T-4780 [FIX M, done, 1 steps] The PreToolUse Bash hook timed out three times on 2026-11-15 while a train ran (load 17… — lesson: a measurement added to a security hook m…
- T-4679 [FIX S, done, 1 steps] FIX: a CI watch past 20 minutes falls to 'service' in the drive while the wait timer… — lesson: two readers of one threshold need one table…
- decision 2026-11-16: Do not install rtk. Over 7 days this project's 33,461 model calls re-read 3.16B cached tokens; tool outputs are 19% of that, and the commands rtk fi…
## Close fields
CHANGELOG: A subagent's Bash call hung past 12 minutes is named in the drive and the tick with its agent, command and age, and told to message or stop it (T-5045)
TITLE: Name a subagent's hung Bash call within minutes (T-5045)
LESSON: A watch built on a stamp that only some calls leave (typers) misses the calls it exists for; stamp the thing being watched, in its own store, with its own clear paths.
NUMBERS: none: a new check; no metric existed before
DOCS: docs/map/files-lib-4.md (fmselfcheck line)
## Measurements
none: a new check; no metric existed before
## Lessons
- A watch built on a stamp that only some calls leave (typers) misses the calls it exists for; stamp the thing being watched, in its own store, with its own clear paths.
## Files touched
- plugin/tests/test_stuck_agent_call.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/selfcheck.py
- docs/map/files-lib-4.md
