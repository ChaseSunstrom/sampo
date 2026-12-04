---
id: T-8914
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:23Z
updated: 2026-12-03T06:40:04Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Drive stops on a completion promise or a max-iterations cap
## Raw request
> FEATURE: Drive stops on a completion promise or a max-iterations cap
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: the Ralph loop plugin. Drive continues via hooks.py:249 with no promise string or cap; a stuck drive loops. A task may name a completion phrase and a cap; drive stops at either and says which.
> DONE-WHEN: drive stops when the completion phrase appears or the cap is reached, and the story says which :: python3 plugin/tests/run.py test_drive_side -k completion_promise
## Interpretation
Reading 1 (chosen): a task can carry two optional meta fields set with `sampo task set ID drive_promise="PHRASE" drive_cap=N`; the Stop-hook drive (hooks._drive_push) stops pushing that task when the session's last reply contains the phrase, or after N drive pushes naming that task, and writes one task-log line and one drive_stop event saying which (promise or cap). Reading 2 (ruled out): replace the global DRIVE_MAX=50 per-session cap or parse the phrase out of the captured request text, because the task only asks for per-task opt-in fields and the global cap already guards runaway sessions.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task with drive_promise stops getting drive pushes once the last reply contains the phrase, and its log and the drive_stop event say 'completion promise' — verify with `python3 plugin/tests/run.py test_drive_side -k completion_promise`
- [ ] a task with drive_cap=N stops getting drive pushes after N pushes and says 'iteration cap', while a task with neither field keeps today's pushes — verify with `python3 plugin/tests/run.py test_drive_side -k completion_promise_cap`
## Non-goals
## Approach (options → choice → why)
Option 1: two EDITABLE/CLEARABLE meta fields (drive_promise, drive_cap) validated in cli.py task set; _drive_push reads the work task's meta, counts pushes per task in the gate's drive dict (d['by_task']), returns None on a hit and logs once via find_brief/append_log/save_brief plus _event; likely outcome: small, ~40 lines, one test class. Option 2: use-what-exists: reuse cost_cap/cap_hit (T-1083) which already parks a task out of the drive; likely outcome: wrong unit (tokens, not iterations) and no promise text, so it cannot say which. Option 3: do-less: only a promise phrase, no cap; fails if a stuck drive never says the phrase, which is the Ralph loop's main reason for the cap. Option 4: put the phrase and cap in the task body and parse them each Stop; fails if parsing a brief on a hot hook path adds reads and edits drift from meta. Choice 1 (80%): meta fields are the established pattern (cost_cap), cheap to read from briefs already loaded in _drive_push, and visible in task show.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_drive_side.py: class CompletionPromise(HookCase) with test_completion_promise_stops_the_drive (full autonomy, active task with drive_promise=ALL-GREEN; a Stop whose message lacks it pushes 'Sampo drive:', one containing it returns no block and the brief log names the promise), test_completion_promise_cap_stops_the_drive (drive_cap=2: two pushes, the third Stop is silent, the log says the cap), and a no-fields control; run red.  <- CURRENT
2. [ ] cli.py: add drive_promise and drive_cap to EDITABLE and CLEARABLE; in task set validate drive_cap as a whole number 1-1000 and drive_promise as a non-empty line under 120 chars (UsageError text names the field).
3. [ ] hooks.py _drive_push: after `work` is chosen and before the DRIVE_MAX check, read by_id[work['id']].meta; on a promise found in pl['last_assistant_message'] or d['by_task'][tid] >= cap return None after logging once (find_brief, append_log 'drive stopped: completion promise ...' or 'drive stopped: iteration cap N reached', save_brief, _event kind drive_stop with reason); on the push path increment d['by_task'][tid]. Run the new tests green, then python3 plugin/tests/run.py test_drive_side test_drive_wait test_drive_queued_finish for regressions; add one line to the task-set docs/verb help.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_drive_side -k completion_promise` → ✗ exit 1 · run.py: no test matches test_drive_side with -k completion_promise [ran] [world c30dcdb9a4] (2026-12-03T06:40:04Z)
- (ac 2) `python3 plugin/tests/run.py test_drive_side -k completion_promise_cap` → ✗ exit 1 · run.py: no test matches test_drive_side with -k completion_promise_cap [ran] [world c30dcdb9a4] (2026-12-03T06:40:04Z)
## Log
- 2026-11-30T16:44:23Z created
## Follow-ups captured
