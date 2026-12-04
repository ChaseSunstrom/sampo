---
id: T-3950
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py, docs/map/files-lib-1.md]
depends_on: []
source: genesis
created: 2026-11-08T17:11:18Z
updated: 2026-11-18T11:38:26Z
builder_model: haiku
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-18T03:11:24Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py]
builder_returned: 2026-11-18T04:20:48Z
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: 4a8ccf578fc54d7795747ea4712cb9602f3c9bd5
verified: strong
unproven: [docs]
---
# Lease conflict sends the holder a bus note, rate-limited, with a read receipt
## Raw request
> FEATURE: Lane-to-lane note on lease conflict: when preclaim/conflict names a holder lane, send it a bus note (data, rate-limited to one per pair per 10 min) and show it in its next unread. DONE-WHEN: a test shows two lanes, a conflict, the holder reads the note once, the sender can see it was read; A/B measure: lane blocks resolved without the main thread, and minutes to resolve, from guard and lease events. @plugin/lib/sampo/bus.py
## Interpretation
Reading 1: when bus.conflict denies an edit because another session holds the lease, also send that holder (v['session']) a bus note 'session X was blocked on file::symbol: tell it when you are done' at most once per sender-holder pair per 10 min; the holder's next tool call shows it through the existing PreToolUse bus note; bus read_receipt(msg) tells the sender whether the holder's seen-<sid> mark passed the note; a verb prints the A/B: lease blocks resolved without the main thread and minutes to resolve, from guard and lease events. Reading 2 (ruled out): notifying a lane pre-claim (lane-ID) holder, because pre-claims are advisory and never deny, so no conflict reaches this path.
## Assumptions (confidence)
## Acceptance criteria
- [x] two sessions, A holding a lease and B denied: A's next unread shows one note naming B and the file, a second denial within 10 min sends none, and B can see the note was read — verify with `python3 plugin/tests/run.py test_bus`
- [x] a sampo lease-stats style verb prints blocks, resolved without the main thread, and median minutes to resolve, with n, from fixture events — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
No lane-to-lane chat verb, no change to what a lease denies, no notes for advisory pre-claims.
## Approach (options → choice → why)
1) do less: put the holder's name in the denial text (done today, with a bus send hint). fails if: the holder never learns it blocks someone, which is the gap. likely outcome: no change. 2) use what exists: bus.send (type note), bus.unread's seen-<sid> mark as the receipt, the conflict() denial site, _bus_note in hooks.py for delivery, c.log_event for the block events. fails if: send from inside the PreToolUse hook is slow on a 500-line mail file; it is one locked append, the same cost as any bus send. 3) full: a lane-to-lane chat verb and an arbiter. fails if: it creates traffic before the 30-messages-in-23-days demand is measured. Choice 2 (85%): all pieces exist; Reading 2 ruled out since pre-claims never block.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_cli.py, MASTER.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-2993, T-3014, T-3049, T-3194, T-3354.
## Execution prompt
Files: plugin/lib/sampo/bus.py (send ~53, unread ~74, conflict ~548, _leases, cmd_lease ~597), plugin/lib/sampo/hooks.py (conflict call ~2492; _bus_note ~2817 delivers mail, no change expected), plugin/tests/test_bus.py. Test first with two session ids. Rate limit: look back 600 s in mail.jsonl for the same from and to. The note text is data (bus already redacts and caps). Also log lease_block and lease_resolved events so the A/B is computable; 'without the main thread' means no steer or message from the main session between the two events.
## Steps
1. [x] Red first in plugin/tests/test_bus.py: copy the lease/conflict fixtures (self.snap, the two-session env used by test_drop_confirms_what_it_dropped); A takes a lease, B's edit is denied via bus.conflict; assert A's bus.unread has one note, a second denial adds none, bus.read_receipt reports unread then read after A calls unread
2. [x] plugin/lib/sampo/bus.py conflict() (~566, where v is found): before returning the denial call _tell_holder(p, sender, v, what) which checks mail.jsonl for the pair within 600 s, then send(v['session'], text, 'note', sender); add read_receipt(to, t) comparing seen-<to> to t; log c.log_event(p, 'lease_block', data={holder, symbol, note_sent}) and a lease_resolved event when the lease later drops
3. [x] plugin/lib/sampo/cli.py: sampo lease stats (action on the lease verb) prints the A/B: blocks, resolved without the main thread (a lease_resolved with no main-session steer in between), median minutes, n; log the baseline in Measurements
## Resume here
## Docs impact
docs/map/files-lib-1.md (the bus/lease entry)
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_bus` → ✗ exit 1 · Ran 17 tests in 30.7s (3 jobs, 8 at a time; slowest: Lease 8s, Approvals 4s, FailingMark 1s; cpu 10.2 s; waited 12 s of 31 s wall for a slot (41%), 21 s summed over jobs); 22 more green in the cache / FAILED (1 classes: test_bus.Lease) [ran] [tree f0218c11741d] [world c30dcdb9a4] (2026-11-18T03:17:37Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 39 tests in 322.1s (21 jobs, 8 at a time; slowest: Watch 4s, Approvals 4s, Bus 3s; cpu 18.7 s; waited 315 s of 322 s wall for a slot (98%), 865 s summed over jobs) / OK [ran] [tree 988ab4546ab8] [world c30dcdb9a4] (2026-11-18T03:23:10Z)
- (step 3) `python3 plugin/tests/run.py test_bus -k lease_stats -k blocking_lease` → exit 0 · Ran 2 tests in 2.3s (1 jobs, 8 at a time; slowest: Lease 1s; cpu 1.3 s) / OK [ran] [tree 988ab4546ab8] [world c30dcdb9a4] (2026-11-18T03:23:15Z)
- (audit intent) `reviewer read bus.conflict, lease release and stats against the criteria` → a lease conflict mails the holder a note and logs lease_block; release logs lease_resolved; stats count both [tree b8bd0765ec02] (2026-11-18T04:21:56Z)
- (audit adversary) `reviewer traced the note path under lock contention` → a LockTimeout in the note let the edit through (fail-open); now caught, the denial stands; tests pin it and the lease_resolved log, fixed at 4e1f36d90 [tree b8bd0765ec02] (2026-11-18T04:21:56Z)
- (audit maintainer) `reviewer read the diff and test_bus` → expiries log nothing, so stats say expired or held blocks count as unresolved; a follow-up is held for the expiry log [tree b8bd0765ec02] (2026-11-18T04:21:56Z)
- (step 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 42 tests in 7.1s (7 jobs, 8 at a time; slowest: Lease 4s, Approvals 3s, Watch 3s; cpu 11.9 s) / OK [ran] [tree b8bd0765ec02] [world c30dcdb9a4] (2026-11-18T10:17:35Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 12 tests in 8.0s (4 jobs, 8 at a time; slowest: Approvals 3s, Watch 3s, FailingMark 0s; cpu 6.9 s); 30 more green in the cache / OK [ran] [tree 530ee616d25d] [world c30dcdb9a4] (2026-11-18T11:32:53Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 12 tests in 8.0s (4 jobs, 8 at a time; slowest: Approvals 3s, Watch 3s, FailingMark 0s; cpu 6.9 s); 30 more green in the cache / OK [ran] [tree 530ee616d25d] [world c30dcdb9a4] (2026-11-18T11:32:53Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → met; a lease conflict mails the holder and logs lease_block, release logs lease_resolved, stats count both [tree 530ee616d25d] (2026-11-18T11:32:53Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → a LockTimeout in the note let the edit through; fixed at 4e1f36d90, the denial stands, tests pin it [tree 530ee616d25d] (2026-11-18T11:32:53Z)
## Log
- 2026-11-08T17:11:18Z created
- 2026-11-08T18:29:45Z planned from capture
- 2026-11-18T03:10:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3950.builder.md
- 2026-11-18T03:11:24Z focused
- 2026-11-18T03:11:24Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-18T03:54:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T04:21:57Z check started on 4e1f36d90 (pid 1544800, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3950.log)
- 2026-11-18T04:36:38Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged worktree-agent-aadd7f0af0b87604e in merge train
- 2026-11-18T10:07:40Z verified: the full suite is green on 598919ed6, which contains 4a8ccf578
- 2026-11-18T10:08:17Z land: close refused: T-3950 not finished, nothing ran: 2 things missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_bus.py: copy the l…) has no verify command or evidence of its own; edited outside scope [plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py]: docs/map/files-lib-1.md; widen it (sampo task set T-3950 scope=…) or say why after your last edit of … @ dc7acd745103 4e1f36d90 2b4e6afe56d6
- 2026-11-18T10:12:51Z land --merged: left active: T-3950 not finished, nothing ran: 2 things missing; give --run "<cmd>" (or record evidence): step 1 (Red first in plugin/tests/test_bus.py: copy the l…) has no verify command or evidence of its own; edited outside scope [plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py]: d…
- 2026-11-18T10:17:37Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_bus.py', 'docs/map/files-lib-1.md']
- 2026-11-18T10:17:37Z scope widened to docs/map/files-lib-1.md: the docs map line for bus.py's new holder notice belongs with the change
- 2026-11-18T11:33:25Z done
- 2026-11-18T11:38:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aadd7f0af0b87604e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and [stale: plugin/…
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-09: Recommendation: build on the substrate Sampo already runs (bus, second/rival, Kalevala towers, leases) rather than a new orchestration layer, cheape…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_bus.py, plugin/tests/test_cl…
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/tests/test_bus.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A lease denial now tells the holder with one bus note per session pair per 10 minutes, `sampo bus receipt` shows whether it was read, and `sampo lease stats` prints blocks, those resolved without the main thread and the median minutes to resolve (T-3950).
TITLE: Lease denial notes the holder, with read receipt and lease stats (T-3950)
LESSON: Rate limits belong in the data they limit, such as a mail-file window per sender and holder pair, so no extra state file is needed and a test can drive the clock directly.
NUMBERS: none: no live lease events exist yet, so the baseline of blocks resolved without the main thread and minutes to resolve starts at the first `sampo lease stats` run.
DOCS: docs/map/files-lib-1.md (the bus/lease entry)
## Measurements
none: no live lease events exist yet, so the baseline of blocks resolved without the main thread and minutes to resolve starts at the first `sampo lease stats` run.
## Lessons
- Rate limits belong in the data they limit, such as a mail-file window per sender and holder pair, so no extra state file is needed and a test can drive the clock directly.
## Plan gaps
- failed first: step 2 plugin/lib/sampo/bus.py conflict() (~566, where v is found): before returning the denial call _tell…
## Files touched
- plugin/tests/test_bus.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-1.md
