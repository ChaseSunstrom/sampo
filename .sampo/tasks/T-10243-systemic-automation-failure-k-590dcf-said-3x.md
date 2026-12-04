---
id: T-10243
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:31:57Z
updated: 2026-12-03T18:33:43Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Systemic automation failure (K-590DCF, said 3x)
## Raw request
> systemic automation failure (K-590DCF, said 3x)
> CONTEXT: K-590DCF reported again on 2026-11-30T20:16:27Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user (K-590DCF, said 3x, surface 'the task list analysis') was shown the queue tally (107 no scope, 82 deps open, 57 wait on an unlanded lane's files, 51 plan gaps, 10 held this run) and asked 'is all of this stuff automated?'. Nothing in the tally says which hold clears itself and which needs a hand, so the answer was a guess and the same question comes back. Fix: every hold reason the tally (serve._held_back) and the pool fill (serve._batch note(...) reasons) can print carries a declared cure, either the named automation that clears it or an explicit 'hand: nothing clears this', shown in the tally and in sampo status, with an inventory test that fails when a reason has no declared cure. Reading 2 (ruled out): build yet another auto-scoper or auto-planner for the biggest bucket. The runner already scopes (T-6551), plans the backlog (T-7119, _plan_backlog), retries gapped plans (PLAN_RETRY), and T-10254 files trunk-red captures planned; the earlier causes were fixes for single buckets and the concern kept coming back because nobody could see which bucket has no automation. Reading 2 also leaves the next new hold reason undeclared.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every hold reason in serve._held_back and serve._batch's note() calls has a declared cure in HOLD_CURES (an inventory test over the source, red when one is missing) — verify with `python3 plugin/tests/run.py test_serve -k held_cure_inventory`
- [ ] the tally labels each reason with its cure, 'auto: <named automation>' or 'hand: <what it waits on>' — verify with `python3 plugin/tests/run.py test_serve -k held_cure_label`
- [ ] sampo status shows the same tally with cures under Queue, so the user sees it where they look — verify with `python3 plugin/tests/run.py test_serve -k held_cure_status`
- [ ] a hold reason declared hand is captured once as a discovered task by the runner pass, never twice for the same reason — verify with `python3 plugin/tests/run.py test_serve -k held_cure_capture_once`
## Non-goals
## Approach (options → choice → why)
Option 1: add HOLD_CURES in plugin/lib/sampo/serve.py, a dict from each reason string to (cure text, auto bool); _held_back appends '(auto: <cure>)' or '(hand: <what>)' to each label; sampo status prints the same tally under Queue; an inventory test reads every note(b, '<reason>') literal in _batch and every literal why in _held_back via ast and asserts each is a HOLD_CURES key; a reason marked hand is also self-captured once as a discovered task by the runner tick. likely outcome: the question 'is it automated' is answered by the tally itself, the gap list is explicit, and a new hold reason cannot ship undeclared. Option 2: use-what-exists: only print the tally in sampo status and rely on the runner log line. likely outcome: the user sees the counts again with no cure column, so the same question returns (this is today's failure). Option 3: do-less: document the cures in docs only. fails if: a new hold reason is added later, the doc rots and the answer is again a guess. Option 4: build per-bucket auto-resolvers for every reason now. fails if: it duplicates T-6551, T-7119 and T-10254 automation, and it is a GIANT scope for a labelling gap. Choice 1 (80%): it is the smallest change that makes the claim checkable, reuses _held_back and the tally's one call site, and turns the lesson into a rule plus a check.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read serve._held_back, serve._batch note() reasons, _plan_backlog, scope derivation (T-6551) and hand-close paths; list every reason string and the real automation (or none) that clears it, citing the function  <- CURRENT
2. [ ] Tests first (red): held_cure_inventory (ast over serve.py), held_cure_label, held_cure_status, held_cure_capture_once in plugin/tests/test_serve.py
3. [ ] Add HOLD_CURES and the label in serve._held_back; show the tally with cures in sampo status; capture each hand reason once from the runner pass; update docs and CHANGELOG; run the four verifies and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k held_cure_inventory` → ✗ exit 1 · run.py: no test matches test_serve with -k held_cure_inventory [ran] [world c30dcdb9a4] (2026-12-03T18:33:43Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k held_cure_label` → ✗ exit 1 · run.py: no test matches test_serve with -k held_cure_label [ran] [world c30dcdb9a4] (2026-12-03T18:33:43Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k held_cure_status` → ✗ exit 1 · run.py: no test matches test_serve with -k held_cure_status [ran] [world c30dcdb9a4] (2026-12-03T18:33:43Z)
- (ac 4) `python3 plugin/tests/run.py test_serve -k held_cure_capture_once` → ✗ exit 1 · run.py: no test matches test_serve with -k held_cure_capture_once [ran] [world c30dcdb9a4] (2026-12-03T18:33:43Z)
## Log
- 2026-12-02T22:31:57Z created
## Follow-ups captured
