# Brainstorm 2026-11-27: why landing is slow, and self-capture for the runner, pilot and land

The request (user, 2026-11-27): "why is landing taking so long? and how can we make it so the runner/pilot can capture
tasks on their own and such? literally everything possible, etc."

Raw ideas: research/brainstorm-20261127-121017/ideas.md (266 ideas, 6 lenses, 4 rounds, super mode).

## Measured (2026-11-27)
Builder-done → on trunk median 39.97 h, p90 136 h; 53 returned and not landed; 16 parked past 2 h; 100 at the pilot
stage; the runner kept 7 of 16 slots empty because 138 queued tasks wait on files held by unlanded lanes.

## Causes → tasks
| Cause | What it is | Task(s) |
|---|---|---|
| A | pilot refused lanes whose task was already closed (27 lanes) | T-7414 (in review) |
| B | take-back gaps: dirty tree, "changes needed … after N fix round", blocked, recovery cap | T-7386 (in review), T-7420 |
| C | ~52 hand closes (fields, stale audits, smoke, empty verify, leftovers, refused closes never retried) | T-7329, T-6137, T-7044, T-7411, T-7422, T-7424, T-7425 |
| D | EXCEPTION_TRIES dead-ends with no follow-up | T-7421 |
| E | lens reviewers denied reads of audits files outside --add-dir, fail closed | T-7418 (urgent) |
| F | empty NUMBERS on hot-path lanes, no prompt back | T-7423 |
| — | runner starved by unlanded lanes' files | T-7428 |

## Clusters (build = filed in the slate; existing = promoted; inbox = kept, not built now)
1. Stuck-lane classifier + action table — build T-7419
2. Recovery ladder past the cap / blocked lanes — build T-7420
3. Exception dead-end exit — build T-7421
4. Close preflight in the builder's lane — build T-7422
5. NUMBERS back to the builder / auto-measure — build T-7423
6. Delta re-audit on tip move — build T-7424
7. Zero-test verify caught at return — build T-7425
8. Stable hold codes + threshold self-capture (eco.capture_once) — build T-7426
9. Runner self-capture + roll back to last good trunk — build T-7427
10. Land/pilot order by unblock count — build T-7428
11. Missed-alarm replay test over today's logs — build T-7429
12. Close-field auto-fill, refused-close retry, smoke, minute alarms that act — existing T-7329, T-6137, T-7044, T-7161 (promoted)
13. Lens reviewer sandbox (paths, denials read from permission_denials) — existing T-7418 / T-6836
14. Inbox: dashboards of hold codes on the live page; per-cause cost accounting; predictive "this lane will park" scoring
    from its diff; builder-side self-review against the land's lenses; cross-repo replay corpus; nightly chaos runs
    that inject each cause A–F and assert the capture fires.

## Skipped
- More review rounds or a bigger reviewer model (cost, and the causes are mechanical, not judgement).
- Lead-side polling of logs (the point is that no lead turn is needed).
