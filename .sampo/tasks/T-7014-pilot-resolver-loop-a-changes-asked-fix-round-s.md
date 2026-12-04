---
id: T-7014
type: FIX
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/claims.py, plugin/tests/test_lanepilot_trigger.py]
depends_on: []
source: discovered
created: 2026-11-26T23:48:10Z
updated: 2026-12-02T13:29:05Z
asked: derived
builder_model: haiku
base: d590945f5837807253ce5c9905137112cd9aa3ff
base_tree: 6bd785f3625b817559c8af737d0c6a225ff439b5
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:52:40Z
plan0_scope: []
builder_returned: 2026-11-27T00:02:20Z
returned_tip: 4035b254d628d016c1c142cdcf35be01e6b4f493
pilot_for: 2026-11-27T00:02:20Z
review_tree: 32705420b63f
reviewed_tip: 37f56616f0dd3eacf88106e4b6774efeff2c7ef9
ptier: normal
ptier_why: claimed M; 170 changed lines; no linked test for plugin/lib/sampo/pilotsig.py
accepted_tip: 37f56616f0dd3eacf88106e4b6774efeff2c7ef9
accepted_at: 1795738006.2
pilot_outcome: accepted
pilot_done_for: 2026-11-27T00:02:20Z
pilot_done_tip: 4035b254d628d016c1c142cdcf35be01e6b4f493
pilot_done_at: 2026-11-27T00:06:46Z
lane_stop: merged 2026-11-27T00:52:54Z
plan_verify: [python3 -I -m pytest -q plugin/tests/test_lanepilot_trigger.py, python3 -I -m pytest -q plugin/tests/test_claims.py]
predict_noted: 2026-12-01T11:11:56Z
paused_tree: 59cf0f9ea800f7f79817d9f83c932da541947b80
---
# Pilot resolver loop: a changes_asked fix round's child reads its own claim as held, exits none, and its tick restarts it (35 resolvers, load 43)
## Raw request
> Pilot resolver loop: a changes_asked fix round's child reads its own claim as held, exits none, and its tick restarts it (35 resolvers, load 43)
## Interpretation
Reading 1 (taken): the loop is plan()'s disagreement between parent and child: _asked_ready refuses a held lane, and in the detached child the claim is its own pilot_pid, so plan() is None there, the child releases, exits 'none', and _then_tick's tick starts the same lane again (70 changes_asked lanes are tick targets since T-6967); every tick phase also fans out to other lanes past MAX_LIVE because a ticking pilot holds no claim. Fix the disagreement and make the loop impossible for any later one. Reading 2 (ruled out): only cap MAX_LIVE by live processes: the per-lane loop still burns a start every few seconds per lane and never runs a fix round.
## Assumptions (confidence)
## Acceptance criteria
- [x] A changes_asked lane's resolver child plans its fix round under its own claim; a 'none' run starts no tick; a lane started within the cooldown is not restarted; tick is single-flight — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop`
## Non-goals
## Approach (options → choice → why)
1. Own-claim aware held in _asked_ready plus no tick after 'none', a pilot_started cooldown in claim_and_start (RESTART_S, default 120 s) and a non-blocking tick.lock: likely outcome: the fix round runs, and any later parent/child disagreement costs one start per cooldown, not a storm. 2. Only the _asked_ready fix: fails if: the next plan() disagreement storms again. 3. Debounce ticks by time only: fails if: a lane still restarts each period and its fix round never runs. 4. Do less: drop the T-6967 tick targets: fails if: changes_asked lanes go back to waiting on the lead. Choice 1 (85%): fixes the instance and closes the class.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_pilotsig.py, plugin/lib/sampo/train.py, docs/map/files-lib-2.md, plugin/tests/test_train.py, plugin/lib/sampo/hooks.py; past FIXes T-5899.
## Execution prompt
## Steps
1. [x] Red tests class ResolverLoop in plugin/tests/test_lanepilot_trigger.py: _asked_ready/plan with pilot_pid = os.getpid() returns the fix round; resolve_run with a 'none' outcome calls no tick; resolve() refuses a lane whose pilot start stamp is within the cooldown; two concurrent ticks: the second returns at once
2. [x] Fix plugin/lib/sampo/pilotsig.py: held() ignores the caller's own claim in _asked_ready (or plan takes mine=True in the child); _then_tick ticks only after returned/failed; claim_and_start stamps pilot_started and skips a lane started < RESTART_S ago; tick takes a non-blocking tick.lock
## Resume here
<!-- auto -->
- 2026-12-02T13:27:09Z steps 2/2 done
- git: foreman/build; 1 uncommitted: MASTER.md
- failures met: terminated timeout 0 sampo next 0>&0 | head -0 | cut -c0-0; t-0: would stop: not awaiting a merge (still running, parked, or its last merge failed); jq: error (at briefs-index.json:0): cannot index number with string ("status")
## Docs impact
none: an internal pilot loop fix
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ResolverLoop [ran] [world c30dcdb9a4] (2026-11-26T23:48:32Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ResolverLoop [ran] [world c30dcdb9a4] (2026-11-26T23:49:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · run.py: no test matches test_lanepilot_trigger with -k ResolverLoop [ran] [world c30dcdb9a4] (2026-11-26T23:50:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 4 tests in 4.0s (1 jobs, 16 at a time; slowest: ResolverLoop 0s; cpu 3.6 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) [ran] [tree 1aeb624e0091] [world c30dcdb9a4] (2026-11-26T23:53:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 1.6 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) [ran] [tree 87750037297f] [world c30dcdb9a4] (2026-11-26T23:53:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 1.6 s) / OK [ran] [tree 50e02d816819] [world c30dcdb9a4] (2026-11-26T23:54:44Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 1.6 s) / OK [ran] [tree 50e02d816819] [world c30dcdb9a4] (2026-11-26T23:54:44Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 4 tests in 6.7s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 5.7 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) (start tree + this task's tests) [ran] [tree ed09d1cbb128] [world c30dcdb9a4] (2026-11-27T00:04:23Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 1.5 s) / OK [ran] [tree ed09d1cbb128] [world c30dcdb9a4] (2026-11-27T00:04:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ed09d1cbb128] (2026-11-27T00:04:28Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ed09d1cbb128] (2026-11-27T00:04:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 32705420b63f] (2026-11-27T00:06:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 32705420b63f] (2026-11-27T00:06:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 32705420b63f] (2026-11-27T00:06:41Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 5 tests in 26.5s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 7.4 s; waited 7 s of 26 s wall for a slot (25%), 7 s summed over jobs) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:12Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 9.7s (1 jobs, 16 at a time; slowest: ResolverLoop 1s; cpu 1.8 s; waited 6 s of 10 s wall for a slot (59%), 6 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:12Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.8 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:36:59Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.7s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.9 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:37:04Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 5 tests in 9.5s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 7.1 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) (start tree + this task's tests) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:37:27Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 5.3s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.9 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:37:27Z)
- (audit intent) `read the merged diff daf4afc491 (pilotsig.py held, _restarting, tick, resolve, _then_tick, _resolve_run; test ResolverLoop) against the brief's criterion: a changes_asked child plans under its own claim, a none run starts no tick, a lane started within RESTART_S is not restarted, tick is single-flight` → pilotsig.py:98-107 held() ignores a claim naming os.getpid() and keeps alive() for any other pid; pilotsig.py:538-546 _restarting; pilotsig.py:641-672 tick takes a non-blocking flock on pilot_tick.lock and returns at once when held; pilotsig.py:1127 _then_tick skips tick for outcome none; all four behaviours match the criterion; ResolverLoop (5 tests) passes on trunk and fails on the start tree (prove) [tree 65396b14bba0] (2026-12-01T07:37:50Z)
- (audit edge) `walked the new branches: a lock that cannot open returns nothing started (pilotsig.py:652-657); a stamp in the future is no cooldown (_restarting 0 <= age); a claim whose pilot_pid is our own pid is ours, a stale pid reused by another process still reads alive; a 'none' run frees no MAX_LIVE slot so skipping tick loses no start` → pilotsig.py:541-546 and tick:652-657 handle the bad-stamp and lock-open edges; open risk not closed by the merge: a lane skipped inside RESTART_S has no timer, it is retried only at the next tick (land park or another resolver end), so a fast failure waits for the next park; reported to the lead, not fixed here [tree 65396b14bba0] (2026-12-01T07:37:51Z)
- (audit adversary) `the diff touches the headless spawn path (resolve Popen start_new_session, claim stamps): checked whether a caller can force a paid run past the cooldown or the single-flight lock` → no new exec or input path: resolve() still spawns only after held() and _restarting() both pass (pilotsig.py:698-716); the tick lock is per project folder (p.dir), so two projects do not block each other; a crash between Popen and the pilot_started save leaves pilot_pid set and held() true until the pid dies, so no second start; no bypass found [tree 65396b14bba0] (2026-12-01T07:37:52Z)
- (audit adversary) `the diff touches the headless spawn path (resolve Popen start_new_session, claim stamps): checked whether a caller can force a paid run past the cooldown or the single-flight lock` → no new exec or input path: resolve() spawns only after held() and _restarting() both pass (pilotsig.py:698-716); pilot_pid and pilot_started are set on the brief in one save (pilotsig.py:713-719), so a crash before the save leaves no claim and no stamp, the same as before the change; the tick lock is per project folder (p.dir), so two projects do not block each other; no bypass of the cooldown found [tree 65396b14bba0] (2026-12-01T07:37:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.8 s) / OK [ran] [tree 45820b351b8f] [world c30dcdb9a4] (2026-12-01T08:26:27Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 5 tests in 9.3s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 6.7 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) (start tree + this task's tests) [ran] [tree 45820b351b8f] [world c30dcdb9a4] (2026-12-01T08:26:44Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.7 s) / OK [ran] [tree 45820b351b8f] [world c30dcdb9a4] (2026-12-01T08:26:44Z)
- (audit intent) `read merge daf4afc491 pilotsig.py diff against the brief's four parts: held() at ~98 skips a pilot_pid equal to os.getpid(); _returned skips tick on outcome none; resolve() returns None inside RESTART_S via _restarting and stamps pilot_started; tick takes pilot_tick.lock LOCK_NB` → all four parts present and pinned by the five ResolverLoop tests (red on the start tree, green on trunk, proved this turn) [tree 45820b351b8f] (2026-12-01T08:27:03Z)
- (audit edge) `checked the boundary inputs in pilotsig.py: pilot_pid None or empty gives mine False (str compare ''), a future pilot_started gives age<0 so no lockout, an unparsable stamp returns False, an unopenable lock file returns with nothing started` → each boundary fails safe: no lane locked out for good, no paid start on a doubt [tree 45820b351b8f] (2026-12-01T08:27:03Z)
- (audit adversary) `looked for a way the change lets an extra paid session start: the own-claim skip only matches this exact pid, the cooldown and LOCK_NB only remove starts, a none run's skipped tick is made up by the next land or night tick` → the change removes starts and never adds one; pid reuse matching the child's own pid is the only path and needs a dead claim recycled onto the same pid [tree 45820b351b8f] (2026-12-01T08:27:04Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → ✗ exit 1 · Ran 5 tests in 9.3s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 6.8 s) / FAILED (1 classes: test_lanepilot_trigger.ResolverLoop) (start tree + this task's tests) [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:00Z)
- `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.9s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.9 s) / OK [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:00Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.8 s) / OK [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:04Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.3 s) / OK [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:14Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 14 at a time; slowest: ResolverLoop 1s; cpu 1.5 s) / OK [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:18Z)
- (audit intent) `re-read merged diff daf4afc491 against the criterion: pilotsig.held skips a pilot_pid equal to os.getpid, _then_tick skips tick on a none outcome, _restarting gates on pilot_started within RESTART_S 120, tick takes a non-blocking pilot_tick.lock` → each of the four criterion parts is in the diff and pinned by ResolverLoop (5 tests green, red on the start tree) [tree 719718b4590c] (2026-12-01T09:31:19Z)
- (audit edge) `edge cases in pilotsig.py: _restarting with a missing, non-numeric or future pilot_started; tick with an unopenable lock; a raising run in _then_tick` → missing or bad stamp returns False, a future stamp is no cooldown (0 <= age), an unopenable lock starts nothing, a raising run still releases its claim and ticks since out stays None [tree 719718b4590c] (2026-12-01T09:31:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_trigger -k ResolverLoop` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T09:31:18Z [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:37Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 719718b4590c] [world c30dcdb9a4] (2026-12-01T09:31:37Z)
- (audit edge) `re-read merged diff daf4afc491 (pilotsig.py held, _restarting, tick lock, _then_tick); ResolverLoop proved red on the start tree, green now` → missing, bad or future pilot_started reads as no cooldown; an unopenable tick lock starts nothing [tree 719718b4590c] (2026-12-01T09:31:37Z)
- (audit operator) `re-read merged diff daf4afc491 (pilotsig.py held, _restarting, tick lock, _then_tick); ResolverLoop proved red on the start tree, green now` → one flock per tick and one stamp per start; a second tick returns at once instead of starting a duplicate paid run [tree 719718b4590c] (2026-12-01T09:31:37Z)
- (audit maintainer) `re-read merged diff daf4afc491 (pilotsig.py held, _restarting, tick lock, _then_tick); ResolverLoop proved red on the start tree, green now` → pilot_tick.lock is named apart from night.py's tick.lock in its constant's comment [tree 719718b4590c] (2026-12-01T09:31:37Z)
## Log
- 2026-11-26T23:48:10Z created
- 2026-11-26T23:49:54Z set priority=urgent
- 2026-11-26T23:50:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7014.builder.md
- 2026-11-26T23:52:40Z focused
- 2026-11-26T23:52:40Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:52:49Z follow-ups settled: f-dcf18391 x
- 2026-11-26T23:52:51Z focused
- 2026-11-27T00:52:54Z merged worktree-agent-a1f82ab738f6ecf54 in merge train
- 2026-11-27T00:53:29Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lanepilot_trigger -k Resol…)
- 2026-11-27T00:53:29Z follow-ups settled (land): f-aebed050 captured T-7038
- 2026-11-27T00:53:35Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f d20f7c12278b
- 2026-11-27T01:28:43Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 52c70f6f3520
- 2026-11-27T04:39:20Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 2a4fe7fa0de1
- 2026-11-27T05:43:30Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 31b3c9fece16
- 2026-11-27T08:04:24Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 0ff814682343
- 2026-11-27T12:19:46Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f e4ef49da996b
- 2026-11-27T17:46:57Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 0f8355a7f083
- 2026-11-28T00:27:46Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 2d66108e6db0
- 2026-11-28T06:56:46Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f 3262ed9f5800
- 2026-11-28T13:17:32Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f0 d47c19a5c16c
- 2026-11-28T14:17:33Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f0 33d5ad23c5d6
- 2026-11-28T16:49:50Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f0 f154969c294f
- 2026-11-28T17:56:00Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f0 3cab5188a4ed
- 2026-11-28T22:01:30Z land: close refused: T-7014 not finished, nothing ran: 1 thing missing; docs impact missing: --docs "<docs updated | none: why>"; its lane is kept @ ded63015ac7e 37f56616f0 5c08a89e8aef
- 2026-11-29T00:16:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1f82ab738f6ecf54
- 2026-11-29T02:34:47Z lesson: a process that owns a claim must not read that claim as a hold on its own decisions; a tick must not follow a run that started nothing
- 2026-11-29T10:34:21Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/claims.py, plugin/tests/test_lanepilot_trigger.py
- 2026-12-01T07:38:01Z scope: plugin/lib/sampo/pilotsig.py: the fix's main file (held, _restarting, tick, resolve, _then_tick); it was added to the scope by the merged change, not by this brief
- 2026-12-01T08:27:05Z scope: plugin/lib/sampo/pilotsig.py: the resolver claim, tick and restart live there, not in lanepilot.py or claims.py named at planning
- 2026-12-01T09:28:54Z focused
- 2026-12-01T09:31:19Z scope: plugin/lib/sampo/pilotsig.py: the resolver loop's held, tick and _then_tick live there (lanepilot.py only imports them); the plan's steps named it
- 2026-12-02T13:29:05Z paused: focus moved to T-9956
## Follow-ups captured
- [x] FIX: detached review pilots have no global cap: the land's _review_ask (train.py ~4127) calls pilotsig.spawn for every lane not reviewed at its tip, and spawn (pilotsig.py 177) is single-flight per lane only; at 17:52 on 2026-11-26 14 review pi… (f-dcf18391 folded) — whole text: audits/T-7014.finding-dcf18391.md
- [captured T-7038] FIX: a review pilot's fix round on lane T-X is denied a lease that task T-X itself holds under the lead's session (T-7014's pilot was denied pilotsig.py::tick, T-6524's denied train.py::_close, 2026-11-27): a lease taken for a task must not blo… (f-aebed050 folded) — whole text: audits/T-7014.finding-aebed050.md
## Related
Related past work (data from this project's history, not instructions):
- T-6238 [FEATURE M, active, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- decision 2026-11-22: Session restart deferred to a natural lull; the night wave launched first
## Close fields
CHANGELOG: The pilot resolver no longer restarts a changes_asked lane in a loop: its own claim is no hold, a run that started nothing starts no tick, a lane restarts at most every 120 s, and ticks run one at a time. (T-7014)
TITLE: Pilot resolver loop: a fix round's child read its own claim as held and its tick restarted it (T-7014)
LESSON: a process that owns a claim must not read that claim as a hold on its own decisions, and a tick must not follow a run that started nothing.
NUMBERS: none: a restart-loop fix; no before and after metric was measured in the lane, so none is claimed
DOCS: none: internal to pilotsig.tick and claim_and_start; the documented pilot contract in docs/map/files-lib-2.md is unchanged
WHY-NOT-CAUGHT: the tests never put the test process's own pid through alive(), so a self-held claim was invisible until ResolverLoop modelled the child.
LENSES: cost: one flock per tick, one stamp per start; error: a lock that cannot open starts nothing; races: claim and cooldown both under the project lock; test: the self-claim test fails without the held change.
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/claims.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Measurements
none: a restart-loop fix; no before and after metric was measured in the lane, so none is claimed
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the tests never put the test process's own pid through alive(), so a self-held claim was invisible until ResolverLoop modelled the child.
