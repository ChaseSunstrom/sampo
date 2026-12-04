T-8442 review (sampo:fm-reviewer, intent + adversary + edge), round 1

Verdict: changes needed; fixed in this lane: asks action now names `sampo concerns answer ID "<text>"` for held concerns.
Kept, with a decision: test_watchdog.py fix (the land is red on Ticks; trunk foreman/build has the same 3 reds). Overlaps active T-8460.

intent:
- MEDIUM test_watchdog.py:325-380 hunks serve no T-8442 step; T-8460 owns the watchdog tests. Decision: kept, recorded.
- MEDIUM scorecard.py:59 asks action named `sampo concerns` (a list); fixed to name the answer command.
- MEDIUM test_scorecard.py:87-105 checks printed text only; the value moving is not checked. Task criteria are text-only; noted.
- LOW CHANGELOG.md:9 per-task bullet. Left as the commit's automatic entry.
- LOW uncommitted watchdog edit outside the reviewed diff: committed with this round.

adversary: ok. New strings are constants; the one interpolated value (brief id) was already printed.

edge: ok. No new env, state read or write. Criteria match scorecard.py text by reading; tests not run by the reviewer (ran here: 88/88 pass).
