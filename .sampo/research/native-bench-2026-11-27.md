# Benchmark: Sampo (runner + pilot) vs plain Claude Code, 5 landed tasks (2026-11-27)

Five tasks Sampo landed. Sampo arm: the runner's headless builder plus the pilot's reviewer and fixer, as they ran (lane transcripts and the ledger's review_cost), no lead session or subagents. Plain arm: Claude Code (Opus 5.5, high effort, no plugins) given the same pre-work brief in a clean clone at the merge's parent. Both priced at the same per-token list prices; the plain arm's figure is Claude Code's own total_cost_usd. Landed tests: the tests Sampo merged, overlaid on the plain arm's tree; fail-to-pass and pass-to-pass counted against a control run at the merge. Judge: Opus 5.5, blind (arms shown as A/B, order alternating), scores each diff 0-10 against the brief.

| task | Sampo USD (builder/fixer/reviewer) | Sampo active min / elapsed h | plain USD | plain min | ratio | F2P | P2P | judge (plain/Sampo) |
|---|---|---|---|---|---|---|---|---|
| T-6239 | 0.371 (0.282/0.007/0.082) | 26.5 / 0.46 | 1.126 | 10.9 | 3.0x | 8/10 | 229/229 | 8/6 native |
| T-6495 | 0.081 (0.051/0.009/0.021) | 5.7 / 0.18 | 0.968 | 5.9 | 12.0x | 1/2 | 34/34 | 8/5 native |
| T-7148 | 0.139 (0.121/0.006/0.012) | 11.3 / None | 1.334 | 10.4 | 9.6x | 2/4 | 134/134 | 9/3 native |
| T-5042 | 0.866 (0.731/0.024/0.111) | 60.9 / 0.33 | 1.044 | 24.4 | 1.2x | 5/14 | 0/0 | 7/8 sampo |
| T-5241 | 0.104 (0.035/0.011/0.059) | 7.5 / 2.95 | 0.309 | 2.0 | 3.0x | 7/8 | 0/0 | 8/7 native |

Totals: Sampo 1.561 USD, plain 4.782 USD, 3.06x. Judge wins: plain 4, Sampo 1; mean score plain 8.0, Sampo 5.8.

## Judge notes
- T-6239: Both count vanished files/folders as cleared, name the fd limit on EMFILE and add a _Level record. A aligns the cap checks of _walk and _unlink_tree, passes the lane-relative path into _unlink_tree and redacts before cutting to 300 chars. Its tests are broader (real rlimit, nested repos in both orders). Cost: the walk cap moves up by one and the sorted patch is fragile. B: _unlink_tree in _remove_at names the folder from its own start, not the lane; same-name test passes only because the walk starts at chain; cuts before redacting.
- T-6495: A offers child only to models, only when the join target is big. The rule never yields child, so child rows still lower the rule hit rate. placebench.py is untouched (step 3 skipped) and its test runs score() on synthetic rows. B lets the rule yield child (title match plus scope) and stops big tasks being merge/join targets. placebench scores only truths/answers in place.WHERE. Tests cover rule, done/asleep, order, scope and rows. Risks: behaviour change, a new recall keep param, possible missing mock import.
- T-7148: A ranks files named in the brief, then title-word matches, then code, and drops .sampo/.foreman records. _plannable also stops a reply from scoping a record. plan_skips is passed in from cmd_run so skip timers survive across pools. Tests use a real big tree, unit-test _replan and include a full run that replans. B adds a gapped={} dict, but the loop's existing `gapped = bool(...)` overwrites it, so the next pass's _replan_due(.items()) and gapped.setdefault crash. B's tests never run the pool. It also includes an unrelated selfgate /proc change and doesn't keep skips across pools.
- T-5042: Both smoke after build(), before the gate; a fail raises PolicyError naming it, nothing lands, a green smoke adds no gate run. A also re-smokes the landing tip if blame rebuilt it (after reset + clean -fdx), proven by a two-lane test, and tests use real hook scripts end to end. But it adds scope (symlink/trunk-HEAD checks) and names no lanes. B is a lean ~15 lines, names lanes, logs an event, has well-targeted mocked tests, but never smokes the tree that lands after a blame drop, missing the 'merged tree is what lands' intent.
- T-5241: Both add check_unwired next to check_outcomes in run_all, read census.json without scanning, warn on growth naming sampo wired, and pass when the count is equal, lower, missing or has no previous. A's tests are stronger: scan_full is patched to fail in every test, a test runs outcomes.census twice and gets WARN, which proves the writer and reader formats match, and a test checks run_all calls the check. A misses RecursionError on deeply nested JSON. B handles that, but its weak '4'/'7' asserts, Base import from test_outcomes and missing wiring test cost it.

## Caveats
- The landed tests were written for Sampo's code, so they can fail the plain arm on names alone; the blind judge is the fairer quality measure.
- Sampo's active minutes add up transcript spans, so overlapping sessions can count twice; elapsed hours include queue and review waits.
- One task (T-7148) has no accepted outcome in the ledger, so it has no elapsed time.
- Five tasks is a small sample.
