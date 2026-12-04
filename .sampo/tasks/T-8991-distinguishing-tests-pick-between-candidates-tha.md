---
id: T-8991
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T18:41:18Z
updated: 2026-12-04T00:56:17Z
asked: verbatim
inferred_deps: [T-6721]
inferred_why: T-6721: named in its request
builder: 2026-12-04T00:56:17Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Distinguishing tests pick between candidates that disagree; shadow parity by a…
## Raw request
> FEATURE: Distinguishing tests pick between candidates that disagree; shadow parity by a sequential test; sampling stops when candidates collapse; one select verb
> CONTEXT: The user, 2026-11-30: "super research/brainstorm how we can super improve the intelligence/quality of sampo, without increasing cost or reducing efficiency/performance, etc. to be way smarter than frontier models like opus and fable, with local models like [a 27B model on the LAN box], for example". Brainstorm T-8878 (research note brainstorm-20261130-intelligence): 444 ideas in 26 clusters, every cluster grounded in the code. A 27B model beats a frontier model only on narrow, checkable work, through verifiers, selection among samples, test-time compute spent where candidates disagree, and learning from the ledger; these tasks build those levers. Every task holds cost flat or lower and adds nothing to a train's or lane's critical path. Local models stay on shadow lanes and idle work under T-8197's duty cap until shadow parity and speed match.
> CONTEXT: Grounding: lanes.py _cross (about line 3848), _rank (3926) and pick (4111) cross-check candidates; vsearch.py; shadow.py judges parity with fixed MATCH_MIN and MATCH_RATE counts. Missing: (1) two candidates that both pass the criteria but behave differently get inputs written by a cheap model on which they disagree; both run, and the pick follows the output that matches the brief (a reviewer settles a tie); (2) shadow parity is decided by a sequential probability ratio test that stops as soon as the evidence decides, either way, instead of fixed counts; (3) sampling stops early when the candidates collapse to one behaviour (same diff, or same test outcomes); (4) `sampo select` ranks candidates for any harness (Claude Code, sampo code, headless). Build on T-6721 (local best-of-N with a hard verifier, planned) and T-4192; do not duplicate them.
> MUST: no extra model call when the candidates agree; the distinguishing step runs only on disagreement and has its own USD cap.
> DONE-WHEN: two passing candidates that differ get distinguishing inputs and the pick follows them :: python3 plugin/tests/run.py test_lanes -k distinguishing
> DONE-WHEN: shadow parity stops early on clear evidence either way :: python3 plugin/tests/run.py test_local_shadow -k sequential
> DONE-WHEN: candidates with the same behaviour stop further sampling :: python3 plugin/tests/run.py test_lanes -k collapse
> DONE-WHEN: sampo select ranks given candidates from the command line :: python3 plugin/tests/run.py test_cli -k select_verb
## Interpretation
Reading 1 (chosen): four selection levers on existing code. (1) in lanes.py, when two race sides both pass the frozen criteria but their diffs differ, a cheap model writes inputs, both sides run them, and the pick follows the output that matches the brief (a reviewer settles a tie), with its own USD cap and no model call when sides agree; (2) shadow.py decides parity by a sequential probability ratio test that stops once the evidence decides either way, beside the fixed MATCH_MIN and MATCH_RATE counts; (3) sampling in vsearch.search and the race stops early when candidates collapse to one behaviour (same diff or same test outcomes); (4) a new `sampo select` verb ranks candidates given on the command line, usable from any harness. Reading 2 (ruled out): also building local best-of-N and the hard verifier, which T-6721 and T-4192 own and which the request says not to duplicate; and wiring the lever into the lane pilot's critical path, ruled out because local models stay off it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] two passing candidates that differ get distinguishing inputs, both run, and the pick follows the output matching the brief; identical candidates cause no model call — verify with `python3 plugin/tests/run.py test_lanes -k distinguishing`
- [ ] shadow parity stops early on clear evidence either way and keeps going on unclear evidence — verify with `python3 plugin/tests/run.py test_local_shadow -k sequential`
- [ ] candidates with the same diff or the same test outcomes stop further sampling — verify with `python3 plugin/tests/run.py test_lanes -k collapse_same_behaviour`
- [ ] one select verb: sampo select ranks given candidates from the command line and prints the leader — verify with `python3 plugin/tests/run.py test_cli -k select_verb`
- [ ] the distinguishing step has its own USD cap and makes no model call when candidates agree — verify with `python3 plugin/tests/run.py test_lanes -k distinguishing_cap`
## Non-goals
## Approach (options → choice → why)
Option 1: one new module plugin/lib/sampo/distinguish.py holding the pure logic (agreement test, collapse test, distinguishing run, ranking) that lanes.py _rank, vsearch.search and the new verb all call; sprt() stays in shadow.py beside _matched; likely outcome: small diffs in each caller, one tested unit, all four DONE-WHENs reachable. Option 2: use-what-exists: extend _cross and _rank in place with a new row field, no new module and no new verb body beyond a thin cli entry; likely outcome: lanes.py grows again (it is already very large) and the verb cannot be reused outside a race. Option 3: do-less: ship only the SPRT and the collapse stop (pure counting, no model call); fails if: the request's central lever, distinguishing inputs on disagreement, and the select verb stay missing. Option 4: let a model judge each pair of diffs directly instead of running inputs; fails if: it adds a model call even when candidates agree, breaks the MUST, and is not checkable. Choice 1 (70%): isolated pure logic is testable without a model, reuses _cross's sandboxed tree extraction, and keeps the cost rule (no call on agreement, own USD cap) in one place.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: add tests named distinguishing and collapse_same_behaviour in plugin/tests/test_lanes.py, sequential in plugin/tests/test_local_shadow.py and select_verb in plugin/tests/test_cli.py (a stubbed cheap model for the inputs, a counter proving zero calls when candidates agree); run only those names and confirm they fail.  <- CURRENT
2. [ ] Create plugin/lib/sampo/distinguish.py: same_behaviour(rows) (equal diff or equal test outcomes), distinguish(cands, brief, writer, cap_usd) that calls the writer only on disagreement and stops at its USD cap, and rank(cands) reusing _rank's key; add sprt(matched, n, p0, p1, alpha, beta) in plugin/lib/sampo/shadow.py with the decision accept, reject or continue, used beside _matched.
3. [ ] Wire it: lanes.py _rank/pick call distinguish when the top sides both pass and differ (a reviewer settles a tie), vsearch.search stops sampling when same_behaviour holds, and register `select` in plugin/lib/sampo/cli.py via lazy("sampo.distinguish", "cmd"); run the four criteria, then python3 plugin/tests/run.py test_lanes test_local_shadow test_cli and sampo check --affected.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k distinguishing` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing [ran] [world c30dcdb9a4] (2026-12-03T19:10:03Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k sequential` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k sequential [ran] [world c30dcdb9a4] (2026-12-03T19:10:03Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k select_verb` → ✗ exit 1 · run.py: no test matches test_cli with -k select_verb [ran] [world c30dcdb9a4] (2026-12-03T19:10:03Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k distinguishing_cap` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing_cap [ran] [world c30dcdb9a4] (2026-12-03T19:10:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k distinguishing` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing [ran] [world c30dcdb9a4] (2026-12-03T19:10:36Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k sequential` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k sequential [ran] [world c30dcdb9a4] (2026-12-03T19:10:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k collapse_same_behaviour` → ✗ exit 1 · run.py: no test matches test_lanes with -k collapse_same_behaviour [ran] [world c30dcdb9a4] (2026-12-03T19:10:36Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k select_verb` → ✗ exit 1 · run.py: no test matches test_cli with -k select_verb [ran] [world c30dcdb9a4] (2026-12-03T19:10:36Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k distinguishing_cap` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing_cap [ran] [world c30dcdb9a4] (2026-12-03T19:10:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k distinguishing` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing [ran] [world c30dcdb9a4] (2026-12-04T00:55:58Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k sequential` → ✗ exit 1 · run.py: no test matches test_local_shadow with -k sequential [ran] [world c30dcdb9a4] (2026-12-04T00:55:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k collapse_same_behaviour` → ✗ exit 1 · run.py: no test matches test_lanes with -k collapse_same_behaviour [ran] [world c30dcdb9a4] (2026-12-04T00:55:58Z)
- (ac 4) `python3 plugin/tests/run.py test_cli -k select_verb` → ✗ exit 1 · run.py: no test matches test_cli with -k select_verb [ran] [world c30dcdb9a4] (2026-12-04T00:55:58Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k distinguishing_cap` → ✗ exit 1 · run.py: no test matches test_lanes with -k distinguishing_cap [ran] [world c30dcdb9a4] (2026-12-04T00:55:58Z)
## Log
- 2026-11-30T18:41:18Z created
- 2026-12-04T00:56:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8991.builder.md
## Follow-ups captured
