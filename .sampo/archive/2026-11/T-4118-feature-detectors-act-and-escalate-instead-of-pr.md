---
id: T-4118
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:40:17Z
updated: 2026-11-11T05:55:21Z
base: c2d529d34c9c11f4bc6b4afcfcbbea8f02566e11
base_tree: d737165db7d1afe3df8011193533045e44d5a1c6
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-10T15:04:06Z
plan0_scope: []
inferred_deps: [T-4115]
inferred_why: T-4115: named in its request
verified: strong
unproven: [docs, meaning, red, ui-unshot]
lane_stop: merged 2026-11-11T05:50:34Z
lane_stop_tip: 8384a3eb3145ef8b0210178795d447d33e403e69
lane_verified: 1b693da4bcee5958025b6f6b20a484ddc57a2d1b
---
# FEATURE!: detectors act and escalate instead of printing: each self-check (asks waiting,…
## Raw request
> FEATURE!: detectors act and escalate instead of printing: each self-check (asks waiting, usage burn, unshipped, idle capacity, load, a background job failing, a box out of sync) names its action (start a lane, pause new lanes, ship, re-measure, sampo notify the user) and runs it with drive on or off; today every check ends as a line in sampo next (core.py:5231) or the session-start note, read only when drive is on CONTEXT: steer audit T-4115 (2026-11-10; research steer-audit-2026-11-10): 134 steers in 262 messages, 68% repeat an earlier one; the prompt-side detectors match 17% of steers; live proof: burn.json said weekly usage runs out 93 h before reset and nothing acted; the JARVIS sync failed 11 times unseen
## Interpretation
Every self-check that finds something either does the safe thing itself or tells the user, whether or not drive is on and whether or not the model reads sampo next.
A complete version has:
- Findings with an action: a check returns its line plus an optional action (a sampo verb from an allow-list) and whether to tell the user.
- An actor: runs a finding's action once per key, with a backoff (no repeat inside 30 min, at most 3 tries a day), each run logged as a ledger event with its exit.
- Escalation: a finding that has no safe action, or whose action failed, or that has stood past its deadline, goes to the user once per key per day (again only if it gets worse) through the notify command (sampo notify; notify-send by default where it exists) and the pane's alert row (foreman-ui parity).
- Triggers that don't depend on drive: the Stop hook (throttled, it already computes the lines), the hourly tick and session start; T-4127 adds idle.
- First actions: unshipped past 6 h with the publish grant -> sampo ship (T-4121 folds in); usage on pace to run out (burn.json) -> tell the user; the user's asks open 2 h+ -> tell the user once a day with the oldest; a background job slower than 1.5x typical -> tell; a stale heartbeat -> tell.
- Measured: findings acted on or told vs. findings that only printed; the steers that come back on a covered root.
## Assumptions (confidence)
## Acceptance criteria
- [x] a finding with a safe action runs it once, backs off and logs it; drive off still acts — verify with `python3 plugin/tests/run.py test_selfcheck -k act`
- [x] a finding to tell reaches the notify command once per key per day, again only when worse — verify with `python3 plugin/tests/run.py test_selfcheck -k tell`
- [x] a failed or overdue action escalates to the user — verify with `python3 plugin/tests/run.py test_selfcheck -k escalate`
## Non-goals
## Approach (options → choice → why)
1) Extend selfcheck: checks may return a Finding(text, key, action, tell); a new act(p) runs actions and escalations from the Stop hook and the tick; fails if: the Stop hook's latency budget is blown (act runs detached).
2) A rules file (detector -> action) read by a generic engine; fails if: a second abstraction for the same checks, and rules drift from the code that computes them.
3) Leave it to the steward model (T-4109) to decide actions; fails if: it isn't built yet, and the user's ask is now.
4) A separate daemon watching state; fails if: platform-specific, another process to keep alive.
Choice 1 (80%): the checks already exist and run on every Stop; adding an action and a tell to each is the shortest path, and the steward later replaces only the decision, not the plumbing.
## Risks and rollback
An action runs unattended: only `sampo lane land` is wired (it holds the land lock and runs the gates), at most one per 30 min and 3 a day, logged as self_act. Tells are capped at one a day per check. Rollback: revert the merge; selfcheck-act.json and alerts.jsonl are inert without it.
## Execution prompt
## Steps
1. [x] red tests: a finding with an action runs it once and backs off; one with tell notifies once a day; a failed action escalates
2. [x] Finding type and act(p) in selfcheck; ledger events act/tell; notify through meta notify, else notify-send
3. [x] wire act into the Stop hook (detached) and fm night --tick; drive off still acts
4. [x] first actions: unshipped -> ship with the grant; burn, asks, slow jobs, stale beats -> tell
5. [x] pane alert row (foreman-ui) shows the last tells; docs: MASTER.md row
## Resume here
## Docs impact
docs/map/files-lib-4.md (the fmselfcheck row)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_selfcheck -k SelfAct` → red as expected (exit 1) · Ran 5 tests in 0.7s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.6 s) / FAILED (1 classes: test_selfcheck.SelfAct) [ran] [tree 048d5458e999] [world c30dcdb9a4] (2026-11-10T15:01:06Z)
- (step 2) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 9 tests in 3.7s (1 jobs, 16 at a time; slowest: SelfCheck 1s; cpu 3.5 s); 9 more green in the cache / OK [ran] [tree 9f2ba0a57832] [world c30dcdb9a4] (2026-11-10T15:04:19Z)
- (step 3) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 2.9 s); 13 more green in the cache / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:48:19Z)
- (step 4) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 4 tests in 3.0s (1 jobs, 16 at a time; slowest: SelfCheckBehaviour 0s; cpu 2.8 s); 15 more green in the cache / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:48:22Z)
- (step 5) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 19 more green in the cache / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:48:24Z)
- (step 5) `claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 217 tests across 9 files. [17.31s] [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:48:42Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:36Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck -k tell` → exit 0 · Ran 3 tests in 0.7s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:37Z)
- (ac 3) `python3 plugin/tests/run.py test_selfcheck -k escalate` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:38Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → ✗ exit 1 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 2.4 s) / FAILED (1 classes: test_selfcheck.SelfAct) (start tree + this task's tests) [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:42Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:42Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · reused: the same command passed on this tree and world at 2026-11-11T04:49:42Z [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:44Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck -k tell` → exit 0 · reused: the same command passed on this tree and world at 2026-11-11T04:49:37Z [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:44Z)
- (ac 3) `python3 plugin/tests/run.py test_selfcheck -k escalate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-11T04:49:38Z [ran] [tree 82a741ed9ada] [world c30dcdb9a4] (2026-11-11T04:49:44Z)
- (audit intent) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the user asked why Sampo never saw or fixed what they had to say; the audit's cross-cutting cause was checks that only print, and now each of the first six acts or tells with drive off as well [tree 82a741ed9ada] (2026-11-11T04:49:44Z)
- (audit adversary) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the only action is a fixed argv of Sampo's own binary (no shell, no text from a finding in the command); a tell's text goes through plain() and is cut to 300 chars before notify-send; alerts rows are parsed defensively and a bad row is skipped [tree 82a741ed9ada] (2026-11-11T04:49:44Z)
- (audit edge) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → no display and no notify command still leaves the alerts row and the pane toast; a spawn that fails (OSError, or the no-background env) escalates at once; a check that raises is skipped by the existing runner; the daily counter resets by date; an old alerts file is read from its last 50 rows only [tree 82a741ed9ada] (2026-11-11T04:49:44Z)
- (audit operator) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → at most 3 actions and one tell per check a day, each in the ledger (self_act, self_tell) so sampo log shows what Sampo did unattended; pause is honoured by lane land itself [tree 82a741ed9ada] (2026-11-11T04:49:44Z)
- (audit maintainer) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → checks stay plain functions; Hit is a str subclass so every existing caller that joins or prints a finding is unchanged; a new check opts in by returning Hit(action=..., tell=...) [tree 82a741ed9ada] (2026-11-11T04:49:44Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:52:25Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck -k tell` → exit 0 · Ran 3 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:52:26Z)
- (ac 3) `python3 plugin/tests/run.py test_selfcheck -k escalate` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.4 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:52:26Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → ✗ exit 1 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 2.1 s) / FAILED (1 classes: test_selfcheck.SelfAct) (start tree + this task's tests) [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:52:30Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:52:30Z)
- (audit intent) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the user asked why Sampo never saw or fixed what they had to say; the audit's cross-cutting cause was checks that only print, and now each of the first six acts or tells with drive off as well [tree c3ab66ac5b5a] (2026-11-11T04:52:33Z)
- (audit adversary) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the only action is a fixed argv of Sampo's own binary (no shell, no text from a finding in the command); a tell's text goes through plain() and is cut to 300 chars before notify-send; alerts rows are parsed defensively and a bad row is skipped [tree c3ab66ac5b5a] (2026-11-11T04:52:33Z)
- (audit edge) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → no display and no notify command still leaves the alerts row and the pane toast; a spawn that fails (OSError, or the no-background env) escalates at once; a check that raises is skipped by the existing runner; the daily counter resets by date; an old alerts file is read from its last 50 rows only [tree c3ab66ac5b5a] (2026-11-11T04:52:33Z)
- (audit operator) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → at most 3 actions and one tell per check a day, each in the ledger (self_act, self_tell) so sampo log shows what Sampo did unattended; pause is honoured by lane land itself [tree c3ab66ac5b5a] (2026-11-11T04:52:33Z)
- (audit maintainer) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → checks stay plain functions; Hit is a str subclass so every existing caller that joins or prints a finding is unchanged; a new check opts in by returning Hit(action=..., tell=...) [tree c3ab66ac5b5a] (2026-11-11T04:52:33Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 64.1s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.9 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:57:31Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck -k tell` → exit 0 · Ran 3 tests in 59.1s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.8 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:58:31Z)
- (ac 3) `python3 plugin/tests/run.py test_selfcheck -k escalate` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.6 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:58:32Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → ✗ exit 1 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 2.2 s) / FAILED (1 classes: test_selfcheck.SelfAct) (start tree + this task's tests) [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:58:36Z)
- `python3 plugin/tests/run.py test_selfcheck -k act` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: SelfAct 0s; cpu 0.5 s) / OK [ran] [tree c3ab66ac5b5a] [world c30dcdb9a4] (2026-11-11T04:58:36Z)
- (audit intent) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the user asked why Sampo never saw or fixed what they had to say; the audit's cross-cutting cause was checks that only print, and now each of the first six acts or tells with drive off as well [tree c3ab66ac5b5a] (2026-11-11T04:58:39Z)
- (audit adversary) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → the only action is a fixed argv of Sampo's own binary (no shell, no text from a finding in the command); a tell's text goes through plain() and is cut to 300 chars before notify-send; alerts rows are parsed defensively and a bad row is skipped [tree c3ab66ac5b5a] (2026-11-11T04:58:39Z)
- (audit edge) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → no display and no notify command still leaves the alerts row and the pane toast; a spawn that fails (OSError, or the no-background env) escalates at once; a check that raises is skipped by the existing runner; the daily counter resets by date; an old alerts file is read from its last 50 rows only [tree c3ab66ac5b5a] (2026-11-11T04:58:39Z)
- (audit operator) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → at most 3 actions and one tell per check a day, each in the ledger (self_act, self_tell) so sampo log shows what Sampo did unattended; pause is honoured by lane land itself [tree c3ab66ac5b5a] (2026-11-11T04:58:39Z)
- (audit maintainer) `self: read the whole diff. act() keeps per-check state (first, acted, told, level) in selfcheck-act.json; an action starts detached at nice 19 at most once per 30 min and 3 a day and is logged with its pid; a tell goes out once a day per check, again only when its level rises; an action that can't start, or whose finding still stands 2 h after it was first seen, escalates to a tell; a resolved check drops its timers. night.tick calls act inside its own try, so a failing check costs the tick a note, not its other work. notify writes alerts.jsonl first, then the user's notify command or notify-send; under tests no popup and no spawn. test_selfcheck 19 green, the mod's 217 green.` → checks stay plain functions; Hit is a str subclass so every existing caller that joins or prints a finding is unchanged; a new check opts in by returning Hit(action=..., tell=...) [tree c3ab66ac5b5a] (2026-11-11T04:58:39Z)
## Log
- 2026-11-10T14:40:17Z created
- 2026-11-10T14:57:41Z planned: it has criteria and steps
- 2026-11-10T14:58:35Z set approved=True
- 2026-11-10T15:00:54Z lane: ~/.claude/foreman.lanes/T-4118 on foreman/T-4118
- 2026-11-10T15:01:06Z start point recorded late (no focus had kept one): its diff starts at 2c947d0
- 2026-11-10T15:04:06Z focused
- 2026-11-10T15:04:06Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-10T15:18:16Z paused by the user 2026-11-10 mid step 5: all committed in the lane (pane toast + map row green: test_selfcheck 19 OK, mod 217 pass); left: steps 3-5 evidence, audits, finish, land
- 2026-11-11T04:48:14Z focused
- 2026-11-11T04:49:35Z steer: step 4's unshipped -> sampo ship stays a tell here; shipping unattended is T-4121 (needs the publish grant's rules)
- 2026-11-11T04:49:35Z scope: mods/foreman-ui (register.tsx, types, test) and watch.py carry the pane's alerts for Claude Code plugin parity; docs/map row
- 2026-11-11T04:52:24Z steer: step 4's unshipped -> sampo ship stays a tell here; shipping unattended is T-4121 (needs the publish grant's rules)
- 2026-11-11T04:52:24Z scope: mods/foreman-ui (register.tsx, types, test) and watch.py carry the pane's alerts for Claude Code plugin parity; docs/map row
- 2026-11-11T04:56:26Z steer: step 4's unshipped -> sampo ship stays a tell here; shipping unattended is T-4121 (needs the publish grant's rules)
- 2026-11-11T04:56:26Z scope: mods/foreman-ui (register.tsx, types, test) and watch.py carry the pane's alerts for Claude Code plugin parity; docs/map row
- 2026-11-11T04:59:52Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 287 affected test module(s), failing test_board_surfaces.BoardSurfaces; blamed: bisection, 2 probe(s) of only test_board_surfaces.BoardSurfaces
        self.assertEqual(set(real) - set(demo), set())
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: Items in the first set but not the second:
    'alerts'
    
    ----------------------------------------------------------------------
    Ran 7 tests in 1.094s
    
    FAILED (failures=1)
    
      failed class: test_board_surfaces.BoardSurfaces
    
    Ran 4575 tests in 300.1s (1066 jobs, 16 at a time; slowest: Rendered 70s, Ship 49s, Land 46s; cpu 2749.1 s); 2666 more green in the cache
    
    FAILED (1 classes: test_board_surfaces.BoardSurfaces)
- 2026-11-11T05:02:40Z done
- 2026-11-11T05:02:51Z committed 7ae6185f3 (1 file)
- 2026-11-11T05:31:00Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 287 affected test module(s), failing test_board_surfaces.BoardSurfaces; blamed: bisection, 2 probe(s) of only test_board_surfaces.BoardSurfaces
        self.assertEqual(set(real) - set(demo), set())
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^…
- 2026-11-11T05:50:34Z merged foreman/T-4118 in merge train
- 2026-11-11T05:50:36Z lane removed: ~/.claude/foreman.lanes/T-4118
- 2026-11-11T05:55:21Z verified: the full suite is green on 1b693da4b
## Follow-ups captured
## Build vs reuse
reuses selfcheck.py's checks and its CHECKS/_run/_cached (the findings already exist and run on every Stop), serve.py's _notify and meta 'notify' (sampo notify) for the user channel, c.log_event for the act/tell ledger rows, and night.py's hourly --tick unit as the second trigger; new: only the Finding shape, act() with its backoff and the once-a-day tell, since nothing turns a finding into an action today (the steer audit, T-4115)
## Related
Related past work (data from this project's history, not instructions):
- research steer-audit-2026-11-10: 134 steers found in 262 user messages (about 40 of the 262 are Sampo's own live-test prompts typed into test sessions, not steers; the r…
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- research mission-20261028-025205.pack: Recursive brainstorm/build rounds after the weekly reset: make Foreman insanely good, not just specific to usage; reason ahead in …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: a self-check that finds something now acts or tells you, with drive on or off: finished lanes with no landing start a land; unshipped work, your asks waiting, slow jobs, usage on pace to run out and stale heartbeats reach you through your notify command, a desktop notification or a pane toast, once a day per check and again only when worse (T-4118)
TITLE: self-checks act or tell you instead of only printing (T-4118)
LESSON: a detector whose only output is a line in sampo next has no effect when nobody reads the line; every check needs an action or a tell, and an action needs a deadline after which the user hears
NUMBERS: the steer audit (T-4115) found 134 steers in 262 messages, 68% repeats, 13 logged misses and 0 catches; burn.json said usage runs out 93 h early and nothing acted
DOCS: docs/map/files-lib-4.md (the fmselfcheck row)
## Measurements
the steer audit (T-4115) found 134 steers in 262 messages, 68% repeats, 13 logged misses and 0 catches; burn.json said usage runs out 93 h early and nothing acted
## Why not caught
each self-check was tested for its text, never for an effect; nothing measured whether a finding led to anything
## Lessons
- a detector whose only output is a line in sampo next has no effect when nobody reads the line; every check needs an action or a tell, and an action needs a deadline after which the user hears
## Files touched
- docs/map/files-lib-4.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/watch.py
- plugin/lib/ui-demo.json
- plugin/tests/test_selfcheck.py
