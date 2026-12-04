---
id: T-10242
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T22:31:51Z
updated: 2026-12-03T18:32:29Z
asked: derived
trigger: discovered
group: recurring user feedback, no cause linked
---
# Unattended stability and high volume progress (K-053ACC, said 3x)
## Raw request
> unattended stability and high volume progress (K-053ACC, said 3x)
> CONTEXT: K-053ACC reported again on 2026-11-29T12:36:59Z: said again and again within 7 days with no task linked; the earlier cause was wrong or incomplete
## Interpretation
Reading 1 (chosen): the user's two steers under K-053ACC ('How much longer until we can just go, instead of continuously running into these things' and 'why has not much gotten done? get everything done ASAP') ask for an honest end-state: how long until the queue drains unattended and what stops it. Nothing in Sampo answers that today (sampo status shows the queue length only; sampo away only looks back), so the missed thought was 'give a definitive end-state or timeline'. Build `sampo runway`: done per day and arrivals per day from the ledger over 7 days and 24 hours, the queue and urgent counts, and a drain forecast that says 'never drains at this rate' when arrivals meet or beat closes. Reading 2 (ruled out): a broad stability sweep (flaky tests, lane parks, trunk reds) because those already have their own tasks (T-8258, T-10008, T-10037, T-9943) and this concern has no single cause to fix; a vague umbrella task cannot be proven done.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo runway forecast is correct on seeded ledger rows: closes per day over 7 days, arrivals per day, a days-to-drain figure when closes exceed arrivals, and the words 'does not drain' with the net rate when arrivals meet or beat closes — verify with `python3 plugin/tests/run.py test_runway`
- [ ] sampo runway runs on the live project, prints queue, urgent count, closes/day (7 d and 24 h), arrivals/day and a one-line verdict, and sampo runway --json carries the same fields; sampo help --all lists it under Reports — verify with `python3 plugin/tests/run.py test_runway_cli`
- [ ] The README command table names runway in one line — verify with `grep -n 'sampo runway' README.md`
## Non-goals
## Approach (options → choice → why)
Option 1: a new read-only verb `sampo runway` in a new module sampo/runway.py, a pure function over ledger task_done, task_new and capture events plus the queue counts, registered like `away` in cli.py. likely outcome: gives the user a number and a verdict on demand, small, testable with seeded ledger rows (the test_away pattern). Option 2: use-what-exists: add a line to render_state in core.py using the queue length only. likely outcome: no rate, so no timeline; it repeats what the Queue header already says and does not answer the steer. Option 3: do-less: close the concern as covered by existing throughput checks. fails if: the user asks the same question a fourth time, which the concern fold has already seen three times. Option 4: a full burn-down dashboard page with charts and per-lane ETAs. fails if: it is too large for one builder and the data per lane is not recorded. Choice 1 (80%): smallest change that gives the missing end-state, built on the ledger the way sampo away is, with the status-line hook left as a follow-up capture.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_runway.py first (ForemanTestCase, seed ledger rows with the test_away pattern): four cases (closes beat arrivals gives a days figure; arrivals meet closes gives 'does not drain'; fewer than 3 days of history says 'not enough history' with no number; an empty queue says 'drained'); run it red.  <- CURRENT
2. [ ] Add plugin/lib/sampo/runway.py: pure forecast(done_ts, new_ts, queue_n, urgent_n, now) plus cmd_runway reading c.ledger_events(p, ('task_done','task_new','capture'), since=7 days ago) and the queue from the state data; count an arrival once (check whether a capture also writes task_new and dedupe by task id); report the 7 d and 24 h rates and use the slower rate for the days figure so it is not hopeful.
3. [ ] Register the verb in cli.py next to away (tier Reports, one-line help, --json through cli.out); add test_runway_cli (verb output and --json keys, help --all lists it); README row.
4. [ ] Run the two test files green, sampo runway on the live project, then sampo check --affected; capture (do not build) the follow-up of a Runway line in render_state.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_runway` → ✗ exit 1 · run.py: no test matches test_runway [ran] [world c30dcdb9a4] (2026-12-03T18:32:29Z)
- (ac 2) `python3 plugin/tests/run.py test_runway_cli` → ✗ exit 1 · run.py: no test matches test_runway_cli [ran] [world c30dcdb9a4] (2026-12-03T18:32:29Z)
- (ac 3) `grep -n 'sampo runway' README.md` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T18:32:29Z)
## Log
- 2026-12-02T22:31:51Z created
## Follow-ups captured
