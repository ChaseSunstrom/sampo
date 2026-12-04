---
id: T-10332
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:29:42Z
updated: 2026-12-03T15:39:52Z
asked: derived
---
# Calling card test-digest: pass/fail counts and every failing test with its message, project frames and source slice
## Raw request
> Calling card test-digest: pass/fail counts and every failing test with its message, project frames and source slice
## Interpretation
Reading 1 (chosen): a new py calling card plugin/cards/test-digest/ modelled on failing-frame, with a run mode (target test module or class plus optional -k, run in the card jail through Sampo's plugin/tests/run.py) and a log mode (path to a saved output file, parsed without running) that returns pass/fail counts, then every failing test with its id, message, project frames with numbered source and the last 15 captured lines; card.json carries hand regexes so sampo backtest counts the by-hand tail/grep runs it replaces. Reading 2 (ruled out): extend failing-frame to return all failures, because failing-frame is a pytest/unittest/script card with a first-failure contract and its tests and check.py pin that; widening it would break its receipt and it cannot cover cargo logs.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/cards/test-digest/ has card.json with hand regexes, gen.py, check.py and tests.json; the TestDigest tests cover a failing run.py module, two failures at once, a green run (counts only), a Rust panic log, a truncated log and a missing target — verify with `python3 plugin/tests/run.py test_callcards -k TestDigest && python3 plugin/tests/run.py test_card_kinds`
- [ ] sampo backtest --card test-digest counts at least 10000 hand runs, and fm-builder.md and fm-fixer.md point at the card next to failing-frame — verify with `sampo backtest --card test-digest`
## Non-goals
## Approach (options → choice → why)
Option 1: new card test-digest with run and log modes, own gen.py and check.py, tests.json, TestDigest tests; likely outcome: covers run.py output, unittest tracebacks and Rust panics in one place, clean backtest of the hand patterns. Option 2: use-what-exists: add a mode to failing-frame; likely outcome: reuses its jail and frame code but changes a pinned first-failure contract and muddles its hand patterns. Option 3: do-less: log mode only, no run mode; fails if: the builder still has to run the test by hand first and the filter-only reruns (1.6k) are not removed, so the main saving is lost. Option 4: a hook that digests every test run output automatically; fails if: it sits on the Bash hook path, adds latency to every command and cannot be backtested as a card. Choice 1 (80%): a separate card keeps failing-frame stable, follows the existing card kinds and backtest machinery, and delivers both run and log paths.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/cards/test-digest/ (card.json with hand regexes, gen.py run and log modes, check.py comparing counts to the runner summary line and frame lines to source, tests.json) modelled on failing-frame  <- CURRENT
2. [ ] Add TestDigest tests: failing run.py module, two failures at once, green run, Rust panic log, truncated log, missing target; keep test_card_kinds green
3. [ ] Point fm-builder.md and fm-fixer.md at the card next to failing-frame; run sampo backtest --card test-digest and confirm at least 10000 hand runs
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k TestDigest && python3 plugin/tests/run.py test_card_kinds` → ✗ exit 1 · run.py: no test matches test_callcards with -k TestDigest [ran] [world c30dcdb9a4] (2026-12-03T15:39:52Z)
- (ac 2) `sampo backtest --card test-digest` → ✗ exit 1 · sampo: no card named 'test-digest' (fm lib list, or sampo card list for calling cards) / e.g.: sampo backtest [ran] [world c30dcdb9a4] (2026-12-03T15:39:52Z)
## Log
- 2026-12-03T08:29:42Z created
## Follow-ups captured
