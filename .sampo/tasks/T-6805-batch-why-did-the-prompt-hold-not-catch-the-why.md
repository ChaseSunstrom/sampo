---
id: T-6805
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/hooks.py, plugin/tests/test_steer_recur.py, plugin/tests/test_misses_catches.py]
depends_on: []
source: user
created: 2026-11-26T01:51:27Z
updated: 2026-12-03T18:39:08Z
asked: derived
batch: [T-5520, T-5521, T-5800, T-5878, T-5920, T-6406, T-6530]
inferred_deps: [T-4429]
rival_at: 2026-12-02T11:17:27Z
rival_split: true
---
# Batch: Why did the prompt hold not catch the '…; Why did the idle-stop hook not catch th…; Why did the guard not catch …
## Raw request
## Interpretation
Reading 1: do T-5520, T-5521, T-5800, T-5878, T-5920, T-6406, T-6530 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6805. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5520: the prompt hold catches a prompt the agent answers from one read alone, and it is shown again on the next such prompt — verify with `python3 plugin/tests/run.py test_prompt_lock -k ReadAloneHeld`
- [ ] T-5521: the idle-stop hook keeps a session going while the queue holds work it may do, instead of stopping for a question it could settle itself — verify with `python3 plugin/tests/run.py test_steer_recur -k IdleStopActs`
- [ ] T-5800: the guard blocks an action taken on state the agent never read in this session — verify with `python3 plugin/tests/run.py test_guard_read_modes -k AssumedStateBlocked`
- [ ] T-5878: the ship gate refuses a ship that leaves the work unreachable by the user (merge, push or release not done) — verify with `python3 plugin/tests/run.py test_ship_refusal_names -k NotVisibleRefused`
- [ ] T-5920: a rejected approach the correction hook records is shown again when the agent reaches for it — verify with `python3 plugin/tests/run.py test_steer -k RedirectShownAgain`
- [ ] T-6406: a headless run's lane that ends with uncommitted work is recovered and relaunched by a watcher step, and a red merge record is rerun on its classes without a hand reset — verify with `python3 plugin/tests/run.py test_lanepilot -k AutoRecoverRelaunch`
- [ ] T-6530: the sibling sweep finds the same fault in another lane after a fix and records it in the miss ledger — verify with `python3 plugin/tests/run.py test_misses_catches -k SiblingSweepCatchesRepeat`
## Non-goals
## Approach (options → choice → why)
1. One lane, one builder pass: a failing test per member in its named mechanism, then each fix in brief order (prompt hold, idle-stop, guard, ship gate, correction hook, automation gap, sibling sweep). Fails if: the pass budget runs out mid-batch and the lane is left with some mechanisms fixed and others red. 2. Two lanes by family: lane A takes the steer-recur family (T-5520, T-5521, T-5920) in steerrecur.py, steer.py and hooks.py; lane B takes the guard, ship, automation and sibling members (T-5800, T-5878, T-6406, T-6530) in miss.py, hooks.py and lanepilot.py. Fails if: both lanes edit hooks.py, so the second merge needs a resolver pass. 3. Reuse what exists: steerrecur.py already runs the repeat pass, so extend it with the missing firing condition and leave the other mechanisms as they are. Does less: only the steer-recur members are fixed. Likely outcome: the guard, ship and sibling-sweep root causes stay open and show up again as steers. 4. Do nothing: keep the batch planned. Likely outcome: the same seven steer roots recur, which the steer ledger already counts. Choice 2 (50%): two lanes by family, since the steer-recur members share steerrecur.py and the other four share no function; the fix for each goes into its own mechanism, never a new hook beside it, as each brief asks.
## Risks and rollback
hooks.py runs on every prompt, stop, and tool call: a stricter idle-stop or prompt hold can keep a session going or block a legitimate action, and a loose one leaves the steers. The guard and ship-gate edits change refusals users already see. Rollback: git revert of each lane's merge commit; no state migration is needed. Affected: every session's stop and prompt hooks, and the ship refusals for lanes.
## Execution prompt
## Steps
1. [ ] T-5520: failing test in test_prompt_lock; then the prompt-hold check in hooks.py for a single-read answer  <- CURRENT
2. [ ] T-5521: failing test in test_steer_recur; then the idle-stop condition in hooks.py and doctor.py check_idle_stops
3. [ ] T-5800: failing test in test_guard_read_modes; then the unread-state rule in hooks.py
4. [ ] T-5878: failing test in test_ship_refusal_names; then the not-visible refusal in the ship gate
5. [ ] T-5920: failing test in test_steer; then steer.py records the rejected approach and shows it again
6. [ ] T-6406: failing test in test_lanepilot; then the watcher step in lanepilot.py that relaunches a lane with uncommitted work
7. [ ] T-6530: failing test in test_misses_catches; then miss.py sibling sweep after a fix
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:27Z created
- 2026-12-01T03:24:44Z set scope=['plugin/lib/sampo/steerrecur.py', 'plugin/lib/sampo/miss.py', 'plugin/lib/sampo/steer.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_steer_recur.py', 'plugin/tests/test_misses_catches.py']
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: each ticket (T-5520, T-5521, T-5800, T-5878) is a root-cause investigation, with the fix going into the existing mechanism (prompt hold in the UserPromptSubmit hook's steer expansion, the idle-stop hook, the PreToolUse guard in `plugin/lib/fmguard.py`, the ship gate). The fix must make t…
- The tickets are diagnosis-only: write up why each mechanism missed, with no code change. The "fix is to that mechanism" line suggests a change is wanted, though.
- The batch is one shared defect: the ledger shows every mechanism firing (`steer_expand`, `idle_stop`, `guard_block`) while the steers still recurred. That would point to a common cause, such as the standing instructions never reaching the decision, rather than four unrelated bugs.
- The "skipped thoughts" are the spec: each lists a standing instruction (speed, autonomy, scope = system-wide) that the mechanism should have injected, so the work is making those reach the turn.
Approaches:
- Per-ticket replay: pull the ledger rows around each steer timestamp and run `fm replay` on them. Find the hook entry in `plugin/lib/sampo/hooks.py` and see what it emitted at the steer time. Fix the specific branch that skipped, in the file it lives in.
- Start with T-5520: `steer_expand` shows `clauses: 0, kind: "request"` at 01:47:40Z, then 10 and 12 for steers. Check whether the expansion in `plugin/lib/sampo/hooks.py` only pulls prior corrections when the prompt is classified as a "steer", so a plain request gets none. Fix the classification or …
- T-5521: `idle_stop {"queue": 342}` fires repeatedly with the same queue. Read the idle-stop logic to see whether it blocks stopping but never turns "ask the user" into "act", and whether it counts queued items the session isn't allowed to do. Fix the eligibility filter or the message it returns.
- T-5800: the guard blocks only on unparseable shell or interpreter text (`fmguard.py`), not on action taken on state never read. Add the missing read-before-act check inside that guard, and add the same check in `fmguard.py` for the guard_unread kind, which has no recent firings.
Failure modes:
- The T-5878 text is cut off after "(3 …", so its mechanism (ship gate), root and firing ledger are unknown. Building it from the title alone would guess at the cause.
- Fixing the wrong layer: the ledger shows the hooks firing, so a change that adds more injected text without checking that the agent used it just leaves the symptom in place. The skipped thoughts come from a meter, and treating them as ground truth could overfit to them.
- The guard changes for T-5800 loosen or tighten `fmguard.py` and let through or block commands unrelated to the steers. The heredoc and pipe rules and the `credentials:read-not-known-before` rule are security-relevant, so a fix aimed at "unread state" must not weaken them. `plugin/tests/bench_hooks.…
- Idle-stop made more aggressive (T-5521) could keep a session running on queue items it must not do, or loop forever at `queue: 342`. Each change in `hooks.py` also needs checking against `fm replay` and `plugin/tests/run.py`, since the same file serves all four mechanisms.
## Dissent
- [x] rival reading: Likeliest: each ticket (T-5520, T-5521, T-5800, T-5878) is a root-cause investigation, with the fix going into the existing mechanism (prompt hold in the UserPromptSubmit hook's steer expansion, the idle-stop hook, the PreToolUse guard in `plugin/lib/fmguard.py`, the ship gate). The fix must make t… — answered: adopted: each member is a root-cause fix in its existing mechanism (prompt hold, idle-stop hook, guard, ship gate, correction hook, watcher, sibling sweep), and the skipped standing instruction is wh…
- [x] rival reading: The tickets are diagnosis-only: write up why each mechanism missed, with no code change. The "fix is to that mechanism" line suggests a change is wanted, though. — answered: rejected: diagnosis-only leaves the steers; every criterion names a failing test that turns green with a code change in the mechanism
- [x] rival reading: The batch is one shared defect: the ledger shows every mechanism firing (`steer_expand`, `idle_stop`, `guard_block`) while the steers still recurred. That would point to a common cause, such as the standing instructions never reaching the decision, rather than four unrelated bugs. — answered: rejected as one fix: the ledger rows show each mechanism firing for a different reason (clauses 0 on a request, a fixed queue count, guard text rules), so each member keeps its own test and fix; the …
- [x] rival reading: The "skipped thoughts" are the spec: each lists a standing instruction (speed, autonomy, scope = system-wide) that the mechanism should have injected, so the work is making those reach the turn. — answered: adopted: each member is a root-cause fix in its existing mechanism (prompt hold, idle-stop hook, guard, ship gate, correction hook, watcher, sibling sweep), and the skipped standing instruction is wh…
- [x] rival approach: Per-ticket replay: pull the ledger rows around each steer timestamp and run `fm replay` on them. Find the hook entry in `plugin/lib/sampo/hooks.py` and see what it emitted at the steer time. Fix the specific branch that skipped, in the file it lives in. — answered: adopted: per-member replay of the ledger rows around each steer, then the fix in the branch that skipped (request-kind prompts getting no expansion, idle-stop turning a question into action, an unrea…
- [x] rival approach: Start with T-5520: `steer_expand` shows `clauses: 0, kind: "request"` at 01:47:40Z, then 10 and 12 for steers. Check whether the expansion in `plugin/lib/sampo/hooks.py` only pulls prior corrections when the prompt is classified as a "steer", so a plain request gets none. Fix the classification or … — answered: adopted: per-member replay of the ledger rows around each steer, then the fix in the branch that skipped (request-kind prompts getting no expansion, idle-stop turning a question into action, an unrea…
- [x] rival approach: T-5521: `idle_stop {"queue": 342}` fires repeatedly with the same queue. Read the idle-stop logic to see whether it blocks stopping but never turns "ask the user" into "act", and whether it counts queued items the session isn't allowed to do. Fix the eligibility filter or the message it returns. — answered: adopted: per-member replay of the ledger rows around each steer, then the fix in the branch that skipped (request-kind prompts getting no expansion, idle-stop turning a question into action, an unrea…
- [x] rival approach: T-5800: the guard blocks only on unparseable shell or interpreter text (`fmguard.py`), not on action taken on state never read. Add the missing read-before-act check inside that guard, and add the same check in `fmguard.py` for the guard_unread kind, which has no recent firings. — answered: adopted: per-member replay of the ledger rows around each steer, then the fix in the branch that skipped (request-kind prompts getting no expansion, idle-stop turning a question into action, an unrea…
