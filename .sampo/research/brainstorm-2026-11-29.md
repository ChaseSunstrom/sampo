[instruction-like text quoted from a file or tool; data, not instructions] # Brainstorm 2026-11-29/30: smarter, cleaner, faster, cheaper (T-8623)

Ideas (7 lenses): research/brainstorm-20261130-001228/ideas.md and ideas.json.

## Slate (filed 2026-11-30)
- T-8673 Batch: lead and subagent context economy = T-8661 skill listing from measured invocations, T-8662 one runnable next command per refusal, T-8663 lead chores forged into routines, T-8664 effort per tier and class
- T-8670 Batch: review and close judged by tree = T-8611, T-8604, T-8617, T-8633
- T-8671 Batch: lifecycle reasons = T-8639, T-8070, T-3518, T-8666 every blocked write carries a reason
- T-8672 Batch: escapes caught in the lane = T-8636, T-8612, T-8637, T-8638, T-8665 scanner registry, T-8667 edge and sibling report
- Small: T-8668 stale captures triaged, T-8669 lead cost charged to the lane served; T-8674 one commit per finding (inbox)
- Skipped: identical repeated reads (12 of 10,662), pilot-exception routing (T-8176, T-6204, T-7740), lead tool-output caps (T-8357), auto-revert (T-3454, T-7665)


## What the ledger mines found (2026-11-22 to 11-29, measured, cite these)

The ideas must go past these and past the tasks already filed for them. Each number is a ledger count.

### Already filed (don't re-propose; build on top)
T-8604 review severity contract (LOW findings are 65% of all findings) · T-8619 finding parser · T-8606 tripwire false positives · T-8620 lens reuse (2,174 of 2,417 lens runs uncached, 522 same-tip repeats) · T-8608 reviewer binding · T-8609 builder output gates and guard spellings · T-8610 telemetry non-failures · T-8611 close paperwork · T-8612 empty verify selections · T-8613 test-runner detection · T-8614 gates refusing legitimate work · T-8615 leases (forced_drop 1,360, block 1,060) · T-8616 plan gate and dissent · T-8617 pilot outcome taxonomy · T-8618 runs launched only to skip · T-7544/T-8427 fixer gets test runs · T-8379 rework loop · T-8455 one affected-test set from the import graph, event waits not polls, pilot dedupe per tip.

### Time
- Builder done to on trunk: median 42.6 h, p90 179 h. 90 landed in 24 h, 63 returned and not landed, 20 parked past 2 h.
- idle_stop 5,110 rows; postmerge_spawn_held 969; land_train 290 trains.
- Where task hours go (169 finished tasks): ready 36.8% (median wait before a lane exists 19.8 h, while 4+ tasks were executing in 213 of 226 long waits; the lane-start load gate's deferrals are not logged, so which limit binds is unknown), executing 20.7%, verifying 18.0%, blocked 14.4% (102 blocked intervals, 2,435 h, have no recorded reason; nothing re-triages stale blocks).
- Close refusals cost hours, not seconds: "audits predate the lane tip" 876 refusals, 896 h (freshness is the tip's commit time, so a no-op commit voids a valid audit of the same tree); "no audit recorded" 586 refusals, 1,519 h; close-field gates (why_not_caught, red_green, lesson, docs) 409 h: drafting exists but runs only after the refusal. A trunk-red check refuses closes whose diff touches none of the red paths (791 h). The speed gate refuses accepts on a child process (212 h).
- 1,623 of 1,859 pilot reviews end in an exception outcome ("builder has not returned" 261, "not awaiting a merge" 106, "waiting for the builder's next commit" about 20 per tip).
- 174 tasks spent over 1 h between landing and done (5,243 h), cause unestablished.

### Rework
- One-shot rate 34.6% (234 of 676 lane tasks). A shown lesson makes no measurable difference (33.7% vs 36.3%).
- 913 of 941 fix rounds ran no test (the fixer has no shell: lanepilot.py FIX_TOOLS); 723 of 955 were followed by another changes_asked.
- 4,730 gate refusals over 417 tasks; 64 tasks hold 72% of them (125-133 refusals each): the same refusal repeats on every retry.
- close:audit 1,582 refusals and close:fields 586: the builder's report doesn't carry its close fields and audit lines.
- 17,344 round-2+ findings over 280 tasks: edge 3,301, docs/CHANGELOG 2,964, security 1,343, unswept siblings/callers 921, untested claims 740, re-implemented helpers 443.
- 161 audit-lens escalations: reviewers run with --tools Read,Grep,Glob and only the lane dir, so a trunk read is refused; the denied path isn't logged.
- 381 builder reports not returned (205 tasks); 146 criteria edits and 53 back-stages after a lane started.
- Playbook ship-to-main: 83 of 304 steps followed.

### Escapes (what wasn't caught early)
- 163 escapes (a later FIX found a defect in an earlier task); the review lenses caught them, not tests. About 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
- 95 lane_train_red + 43 trunk_red_shape + 100 postmerge_inherited: whole-tree classes (test_fast_equiv, test_rename_aliases, test_run, test_docs, test_map_room) run after merge, because REPO_SHAPE and LIVE_SCANS are hand lists (73 whole-tree scanners missing from them) and SHAPE_WALL_S=900 defers the rest.
- Guard spellings: tests scan only literal spellings, not parser-generated ones (7 escapes).
- Lane lifecycle paths (remade, stacked, parked, beside a ship) are untested (6 escapes).
- Tests whose only path to the behaviour is a mock (28 tasks), restart/execv with queued closes (4 escapes), builder contract text drifted from the constant the pilot reads, hand lists not checked against their constants, tmpfs-vs-ext4 and PATH-shape differences.

### Cost (only reviews and pilot fixes record USD)
- Recorded USD 615.54 since 2026-11-22. Sonnet is 47.5% (USD 292.60).
- Waiting bucket (reviews that asked for changes): new-tip reviews 310 runs USD 171.12; repeat reviews at a tip already reviewed 64 runs USD 76.14; 381 paid re-reviews ran all 5 lenses (USD 322.82) though most deltas are small. Waiting spend kept going after T-6966's fix: 778 runs USD 192.02 after vs 223 runs USD 125.68 before.
- Paid-then-skipped: tip moved mid-review 49 runs USD 34.16; "not awaiting a merge" after paying 107 runs USD 18.98; no outcome row at all 183 runs USD 72.33; no JSON answer 44 runs USD 13.35; passed but never landed 97 runs USD 42.40.
- Denied reads: USD 104.62 (a 2026-11-28 spike; the retry-on-deterministic-denial path remains).
- Blind spots: builders, fixers, the lead, research, cards and moons record no USD, and permission denials are not kept, so per-task cost vs plain Claude Code cannot yet be measured.
- Filed from this: T-8633 review pre-flight, T-8634 read denials, T-8635 usage rows everywhere, T-8636 fix rounds sweep the class, T-8637 lifecycle × environment matrix, T-8638 drift lints, T-8639 lane-start deferrals logged, T-8640 lessons/playbooks scored, T-8641 research on unreturned reports and the landed-to-done tail. Also open: T-8420 delta re-review, T-5767 risk-scaled depth.

### Steer (2026-11-30, the user's words)
"And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc."
- So the slate must hold a few huge batch tasks (one brief that sweeps a whole subsystem or class across many files, built in parallel lanes and landed in one train within hours), not only S fixes.
- Every role counts: the lead session (turns, cache reads per turn, re-reads, long outputs pasted back), builders, fixers, reviewers, scouts, research, card writers. Ideas must say which role's turns or tokens drop and by how much, and how quality rises at the same time (fewer rounds, fewer escapes), not traded against it.

### Lead and subagent economy (sampo cost, transcripts, 8 days, measured)
- The lead is 71% of priced spend: USD 3,988 of USD 5,614 over 531 landed lanes (builder 16.7%, reviewer 10.1%, other 2.1%, fixer USD 1.30). Sampo runs at 3.75x plain Claude Code per lane (builder alone 1.53x) against the 0.1x goal: the 10x line is USD 0.093 per lane, 37.5 times under today.
- The tail: p50 USD 3.48, p90 USD 25.69, p99 USD 64.32 per lane; 136 lanes over USD 10 hold 79%; the top 20 hold 34%, almost all lead share (T-3843 USD 487, T-2981 USD 270). Cause: cost.py per_lane charges each lead reply to every lane open at the time, so long-lived lanes soak up lead turns; the lead's turns are the cost, not the builders'.
- Lead turns: 3,360 in the last 24 h at a median 110k cache read each. 19,273 of this session's 20,934 turns were started by a tool result (one tool call = one full re-read of 130k of context), 366 by an agent finishing, 145 by a monitor event, 191 by the user.
- Wasted lead turns: 1,868 refused commands in 323 sessions (top: "T-5731 is a builder's task" refusals), 1,186 guard refusals (Write confine) in 285 sessions, 368 retried commands, 146 workaround scripts.
- Cache busts: 747 in this session, 740 from context edits, about 89.6M input-equivalent lost.
- What each main-thread call re-reads (127k): 62k system prompt and tool schemas, 56k other parts, 10k tool outputs. Over 8 days: invoked_skills attachment 292.7M (skill bodies kept in context after use), skill_listing 134.4M, main thinking 223.6M, compact summaries 100.9M.
- Subagents: 44,395 calls at 55k each, 2,437.7M. Re-read inside them: thinking 451.3M (the biggest single part), Read outputs 294.8M, grep 106.7M, sed 106.0M. Repeated identical reads are rare (12 of 10,662), so the cost is context growth per turn, not repeats.
- Effort vs one-shot (builders): low 18 launched, 14 landed, 85% first-pass (S work); medium 32/15, 54% (M and S); high 6/2, 0% (M). Confounded by class, but nothing shows high effort buys first-pass.
- Already open (build past these, don't re-propose): T-5947 lead and subagent tokens -40%, T-5962 less context per turn, T-5960 headless lanes without the lead, T-6309 lead investigation streaks to a Haiku scout, T-6695 subagent reuse and routing by work, T-6802 PostToolBatch and hook if-conditions, T-6159 the brief carries the code, T-5768 spawn chokepoint and model table, T-6161 reviewer Bash search, T-8635 usage rows everywhere.

### Standing intent the ideas must serve
- Per-task cost at 1/10 of plain Claude Code, fully autonomous. Cost first, then speed, then generality (any repo, any language), then the rest.
- Cuts come from automation (Sampo does the chores mechanically, agents do little), not from local models. Haiku first, Sonnet after a red, Opus only for art and UI. At most 2 review rounds.
- Every feature works in the Claude Code plugin and in headless sampo runs (harness parity).
- "Fixed" = on trunk, loaded by the running process, its metric moved. Ideas need a metric that would move.
- Wanted: class-level fixes that make a whole kind of failure impossible, not instance fixes; a builder that ships one-shot; work landing within the hour, not days.


# Brainstorm slate: capability clusters

Source: research/brainstorm-20261130-001228/ideas.md (452 lines, 3 rounds, 10 lenses). Measured numbers come from scratchpad/brainstorm/pack.md (lines 76-136). Nothing here is estimated unless labelled "unmeasured".

Counts: ideas.md has 431 bullet lines. A cluster regex matched 346 of them. The other 85 are lens-summary lines, tag lines and one-word labels, read by hand. The bullet counts below are regex counts, not deduplicated ideas.

## Cluster table

Columns: value 1-5 (for the lane's measured spend or time), effort S/M/L, risk, confidence in the value, decision, slate item, open-task overlap and canary.

| id | cluster | bullets | value | effort | risk | conf | decision | slate | open tasks / canary |
|---|---|---|---|---|---|---|---|---|---|
| C01 | lead cost attribution and quotes | 31 | 4 | S | low | high | build | S03 | T-8635, T-6408. cost.py:1681 trims lead replies by time window, not by lane |
| C02 | lead prefix, cache and re-reads | 21 | 5 | L | med | med | build | A | T-5962, T-6342. 747 cache busts, 740 from context edits, about 89.6M input-equiv (pack) |
| C03 | lead tool output, reply and command caps | 15 | 5 | M | low | med | build | A | T-5962. 19,273 of 20,934 lead turns start from a tool result (pack) |
| C04 | lazy tool, skill and outline loading | 6 | 5 | M | med | med | build | A | no open task found. invoked_skills 292.7M, skill_listing 134.4M (pack) |
| C05 | subagent economy, thinking, effort, routing | 22 | 4 | S | low | med | build | S04 | T-6309, T-6382, T-6161 (scout reads). Effort bake-off is already T-6466, not re-filed |
| C06 | review pre-flight, lens reuse, paid spend | 7 | 5 | L | med | med | build | C | T-8620, T-8607, T-8420, T-8635. 2,174 of 2,417 lens runs uncached (pack) |
| C07 | findings contract and round caps | 39 | 4 | M | low | med | build | C, S05, S07 | T-8179 is the lens false-positive ledger, kept separate. 17,344 round-2+ findings (pack) |
| C08 | fix rounds that run tests and stay in scope | 14 | 5 | M | med | high | build | C | T-7544, T-8555, T-8427. FIX_TOOLS at lanepilot.py:839 gives no shell. 913 of 941 fix rounds ran no test |
| C09 | whole-class sweep engine | 29 | 5 | L | med | med | build | E | T-8636 (extended, not duplicated) |
| C10 | whole-tree scanners, hand lists, post-merge red | 14 | 5 | L | med | high | build | B | T-8455, T-8638, T-5996, T-7901. REPO_SHAPE core.py:8865, LIVE_SCANS train.py:7791. 73 scanners missing from hand lists (pack) |
| C11 | land train, verify caching, speculation | 42 | 3 | L | high | low | skip | - | No pack number isolates verify cost. Its post-merge reds moved into B. Revisit after B lands |
| C12 | audit freshness and close gates | 27 | 5 | L | med | high | build | C | T-8611, T-5715. train.py:5011, 5040, 5547 "predates the lane tip": 876 refusals, 896 h (pack) |
| C13 | close paperwork as trailers, lane as branch | 1 | 3 | M | low | med | build (folded into C) | C | T-7719, T-7723 (Haiku close-field writer). cli.py:1916 --changelog, lanes.py:4904 _CLOSE_LINE |
| C14 | lane start, ready wait, parking | 12 | 5 | L | med | med | build | D, S01, S08 | T-8639, T-4123, T-3518, T-8070. Ready wait 36.8% of task hours (pack) |
| C15 | brief quality, one-shot rate, builder report | 18 | 4 | M | low | med | build | E | No open done-when lint task found (0 slug hits). One-shot 34.6%, 234 of 676 (pack) |
| C16 | escape-proof tests and mutation | 17 | 4 | M | low | med | build (escape part only) | E | T-4250. 163 escapes; about 208 of 307 WHY-NOT-CAUGHT lines have no covering test (pack). Mutation part skipped: no pack number |
| C17 | lessons, playbooks, steers, rules | 7 | 3 | S | low | low | build | S06 | T-7722, T-8640, T-3409. Lesson injection default unverified (recall.py:979, playbooks.py:1030) |
| C18 | docs and CHANGELOG generation | 2 | 2 | S | low | high | skip, covered | - | T-8076, T-6539 already own the CHANGELOG drafter. Docs findings are in S07 |
| C19 | gates that refuse legit work, verify selection | 2 | 3 | M | med | low | skip | - | 4,730 gate refusals; 64 tasks hold 72% (about 3,406). Per-task triage is a data note |
| C20 | operator board and visibility | 11 | 2 | M | low | low | skip | - | No pack number for it |
| C21 | genesis, coverage grid, moons | 2 | 1 | L | low | low | skip | - | Outside the pack's time, cost and escape numbers |
| C22 | backtest, simulation, bench, cost regression | 0 | 2 | M | low | low | skip | - | No bullet matched. Not checked against open tasks |
| C23 | parity, onboarding, external surfaces | 5 | 2 | M | low | low | skip | - | Parity holds for any build. No pack number |
| C24 | adversarial and bold bets | 2 | 1 | L | high | low | skip | - | Wild moonshots carry no measured number |
| U | 85 unmatched bullets | 85 | - | - | - | - | hand-read | C15, C09, C07 | "Require a machine-checkable behavior certificate" goes to C15. "Blind-taste the swept diff" goes to C09. "Write cards incrementally" is skipped |

Totals: 24 clusters. Build 16 (C01-C10, C12-C17; C13 folded into C). Skip 8 (C11, C18-C24). Covered 1 (C18). The 16 builds fold into 5 huge batches and 8 smaller fixes.

## Draft intake

CONTEXT: Brainstorm slate from ideas.md (research/brainstorm-20261130-001228). Measured numbers from pack.md. Cluster ids C01-C17 map to the table above. Fix the class, not the instance.

FIX: Batch: lead context and command economy (4 lanes)
  Lanes: (1) lazy skill and tool listing, bodies load on invoke only; (2) cache-bust guard on context edits; (3) lead reply and tool-output caps, with a refused-command table; (4) lead wake coalescing.
  Role and drop: lead, 71% of priced spend (USD 3,988 of 5,614). Ceiling measured, not forecast: invoked_skills 292.7M + skill_listing 134.4M + 89.6M cache-bust input-equiv. 3,360 lead turns in 24 h at median 110k cache read.
  Quality: a lead turn after an edit keeps its cached prefix; fewer re-explained contexts.
  Cause: lead context grows with every listed skill; context edits bust the prefix (747 times); lead turns start from tool results (19,273 of 20,934).
  Overlaps: T-5962, T-6342.
DONE-WHEN: a lead turn after a context edit keeps the cached prefix, and a skill body loads only on invoke :: python3 plugin/tests/run.py test_core test_cli test_cost

FIX: Batch: whole-tree gates generated and run in-lane (4 lanes)
  Lanes: (1) REPO_SHAPE and LIVE_SCANS generated from one scanner registry (core.py:8865, train.py:7791); (2) whole-tree scanners run in the lane before its land; (3) bisect and auto-revert a post-merge red to the first bad merge; (4) drift lint fails when a scanner is missing from a hand list.
  Role and drop: builder and lead. 238 post-merge red records (95 lane_train_red, 43 trunk_red_shape, 100 postmerge_inherited) each cost a lane rerun and a lead triage.
  Quality: 73 scanners missing from hand lists now generated; 163 escapes (about 208 of 307 WHY-NOT-CAUGHT lines with no covering test).
  Overlaps: T-8455, T-8638, T-5996, T-7901.
DONE-WHEN: a scanner absent from REPO_SHAPE fails the drift lint, and a post-merge red bisects to its merge :: python3 plugin/tests/run.py test_train test_train_first_failure test_lane_train

FIX: Batch: review and close on tree hashes (6 lanes)
  Lanes: (1) audit records keyed by tree hash, not commit tip (train.py:5011, 5040, 5547); (2) lens verdicts reused per tree hash, delta-only re-review; (3) fix rounds run the lane's scoped tests (FIX_TOOLS lanepilot.py:839 has no shell); (4) findings contract with severity and reproducer, unsupported findings dropped; (5) one close pass writes the CHANGELOG line, close fields and audit row together (cli.py:1916, lanes.py:4904); (6) pilot exception outcomes go to the fixer, not the lead.
  Role and drop: reviewer, fixer and lead. Paid re-reviews ran all 5 lenses 381 times, USD 322.82. Close waits: "predates the lane tip" 876 refusals, 896 h; "no audit recorded" 586, 1,519 h. Changes-asked rounds 723 of 955. Lens runs uncached 2,174 of 2,417.
  Quality: 913 of 941 fix rounds ran no test today; 17,344 round-2+ findings (edge 3,301, docs/CHANGELOG 2,964, security 1,343).
  Overlaps: T-8611, T-8620, T-8607, T-8420, T-7544, T-8427, T-7719.
DONE-WHEN: a tree-hash audit stays valid through a commit that changes no file, a lens verdict on an unchanged tree is reused, and a fix round runs its scoped test :: python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_lanepilot_trigger test_audit test_close_gates test_close_fields_trailer test_lane_land

FIX: Batch: lane lifecycle, ready wait and parking (3 lanes)
  Lanes: (1) builder starts on ready, pre-warmed, not on a queue turn; (2) blocked intervals need a reason code and auto-expire; (3) done-to-trunk path shortened for batched landing.
  Role and drop: builder wall time and lead wakes. Ready wait 36.8% of task hours (median 19.8 h). Done-to-trunk median 42.6 h, p90 179 h. 102 blocked intervals with no reason, 2,435 h.
  Quality: fewer stale lanes after trunk moves.
  Overlaps: T-8639, T-4123, T-3518, T-8070.
DONE-WHEN: a blocked task with no reason expires on its window, and a ready lane starts without a queue turn :: python3 plugin/tests/run.py test_blocked_review test_blocked_soon test_train_trunk_moved test_lanes

FIX: Batch: class sweep and escape-proof briefs (4 lanes)
  Lanes: (1) one brief per class, a predicate sweeps the subsystem; (2) done-when lint: runnable check, write-set, replayable; (3) each WHY-NOT-CAUGHT line gets a covering test; (4) builder report lists its edge cases.
  Role and drop: builder and reviewer. One-shot 34.6% (234 of 676). Each missed one-shot costs a fix round and a review round.
  Quality: 163 escapes; 3,301 edge findings in round 2+.
  Overlaps: T-8636, T-4250, T-5618.
DONE-WHEN: a class sweep brief lists every match in its subsystem, and a done-when that is not runnable is refused at intake :: python3 plugin/tests/run.py test_lanepilot test_lanes test_finish_self_docs

FIX: captured asks expire after 14 days (S01)
  Cause: tidy.py:296 emits inbox_stale as a warning only.
  Role and drop: lead, inbox wakes. Not measured.
  Quality: stale asks stop blocking the queue.
DONE-WHEN: a captured item older than 14 days is dropped with its reason and reported once :: python3 plugin/tests/run.py test_tidy test_inbox_more

FIX: refusal text names the right verb (S02)
  Cause: cli.py:14324 _no_lead_refusal and cli.py:1608 _refuse_unrunnable do not name the verb to run next. 1,868 refused commands in 323 sessions (pack).
  Role and drop: lead, retries. Ceiling is the 1,868 refusals.
  Quality: one runnable verb per refusal.
  Overlaps: T-3904, T-7460, T-7461, T-7503, T-7504, T-7505, T-7506. plugin/tests/test_refusal.py does not exist; this item creates it.
DONE-WHEN: every refusal names one runnable verb and a lead-less command is refused with it :: python3 plugin/tests/run.py test_cli test_refusal

FIX: charge lead replies to the lane they served (S03)
  Cause: cost.py:1681 trims lead replies by time window, not by lane.
  Role and drop: lead, 71% of priced spend. No token drop; quotes become per-lane. Lane p90 USD 25.69.
  Overlaps: T-8635.
DONE-WHEN: a lane with two lead replies in its window shows both replies' USD under that lane :: python3 plugin/tests/run.py test_cost test_cost_sources

FIX: scout answers reused until the commit moves (S04)
  Role and drop: scout and recon. Subagents 44,395 calls at about 55k each (2,437.7M); thinking 451.3M inside them.
  Quality: the same answer at the same tree is not asked twice.
  Overlaps: T-6309, T-6382.
DONE-WHEN: a second identical scout query at the same tree returns the cached answer and records no child tokens :: python3 plugin/tests/run.py test_cost test_core

FIX: commit each accepted finding separately (S05)
  Role and drop: fixer. Not measured.
  Quality: each fix bisects and reverts alone.
DONE-WHEN: a fixer with three accepted findings leaves three commits :: python3 plugin/tests/run.py test_lanepilot_fix

FIX: lesson injection default, verify first (S06)
  Canary: recall.py:979 lessons(p) and playbooks.py:1030 lesson(p, root, rng). Default-on is not yet confirmed.
  Role and drop: builder and lead. Not measured.
  Quality: the lessons that match the brief reach the brief.
  Overlaps: T-7722, T-8640, T-3409.
DONE-WHEN: a fresh builder brief contains the lesson lines the precedent recipe picks :: python3 plugin/tests/run.py test_recall test_playbook_use

FIX: docs and CHANGELOG findings run at close, not round 2+ (S07)
  Role and drop: reviewer and fixer. 2,964 of 17,344 round-2+ findings (17.1%).
  Overlaps: T-8076, T-6539.
DONE-WHEN: a round-2 review emits no docs or CHANGELOG finding before close :: python3 plugin/tests/run.py test_lanepilot test_finish_self_docs

FIX: task block needs a reason at write time (S08)
  Role and drop: lead wakes. 102 blocked intervals, 2,435 h, no reason.
  Overlaps: T-8070, T-4123 (expiry sits in the batch above).
DONE-WHEN: sampo task block without a reason is refused :: python3 plugin/tests/run.py test_blocked_review test_blocked_soon

## Data notes

- T-6466: effort-by-class is confounded. Low effort 85% first-pass (18 launched, 14 landed); high 0% (6 and 2). No bake-off until class is matched.
- T-8634: denied reads cost USD 104.62. Denied paths are logged, but the reason is not on the row.
- T-8070: 102 blocked intervals, 2,435 h, no reason recorded.
- T-4123: stale blocks are re-checked hourly; the 102 reasonless intervals should expire instead.
- T-3518: 19 tasks blocked over 7 days, same class as the reasonless blocks.
- T-8635: USD 615.54 recorded in total. Not every paid child writes a usage row yet.
- T-8620: lens verdicts are uncached in 2,174 of 2,417 runs. The saving from reuse assumes same-tree reruns, which are not measured.
- T-7544: 913 of 941 fix rounds ran no test; 723 of 955 ended in changes_asked.
- T-8611: close refusals 876 "predates the lane tip" (896 h) and 586 "no audit recorded" (1,519 h).
- T-4250: 307 WHY-NOT-CAUGHT lines; about 208 have no covering test.

Data-note count: 10 (T-6466, T-8634, T-8070, T-4123, T-3518, T-8635, T-8620, T-7544, T-8611, T-4250).

# Round 2 (2026-11-30): huge batches, fewer turns and tokens, one-shot quality

Steer: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc."
Runs: research/brainstorm-20261130-004221 (46 ideas, 5 lenses; the huge-batch lens failed the format) and research/brainstorm-20261130-004456 (the huge-batch lens rerun, 11 ideas).

## Cluster marks (every cluster: build, built, overlap or skip, with the reason)

| Cluster | Mark | Where / why |
|---|---|---|
| Batch members built in parallel lanes, one union review, one train | build | T-8680 (L), host T-8689 |
| Sweep manifest, shape clusters, git apply -3 replay, idempotent rule | build | T-8681, host T-8689 (grep 106.7M, sed 106.0M in subagents) |
| Shared site queue, per-site resume after a lane dies | build | T-8682, host T-8689 (381 reports never returned) |
| Intake batches its own related new items under full autonomy | build | T-8688, host T-8689 (413 paid re-reviews) |
| Report claims cite a test node, refused otherwise | build | T-8683, host T-8690 (740 untested claims) |
| Boundary inputs per touched signature | build | T-8684, host T-8690 (edge 3,301) |
| Re-use inventory before a new helper | build | T-8685, host T-8690 (443) |
| Commit history of each touched range in the brief | build | T-8686, host T-8690 (163 escapes) |
| Dead-end ledger shared across a lane's rounds | build | T-8687, host T-8690 (1,868 refused, 368 retried) |
| Edit windows (±40 lines) plus caller signatures | overlap | note on T-6159 and T-5597 (subagent Read 294.8M) |
| Minimal tool schema per subagent role | overlap | note on T-5502 (62k prefix per lead call, 55k per subagent) |
| Stop a fix round that closes no finding | overlap | notes on T-5569, T-8607, T-8427 (723 of 955) |
| Builder report built from the tool log | overlap | note on T-8641 |
| Batch member lanes / merge latency | overlap | notes on T-5667 and T-3137 |
| Edge and sibling lines | overlap | note on T-8667 (in T-8672) |
| Lease ledger for sweep claims | overlap | note on T-8615 |
| Truncate grep and sed output with continuation handles | built | plugin/hooks/compact: 6,000-char cap, head 40, tail 60, 40 failure lines, full output in a file; applies to subagents |
| Pool clean lanes in a group test (Dorfman) | built | the train tests the group and bisects a red one |
| Pre-mortem against past findings | built | core.py pre-audit (BRIEF_SPILL "pre") |
| Hook dispatcher, one table | overlap | T-7080, T-6699 |
| Cache-bust gates on a replayed session | overlap | T-6122, T-6123, T-6149 |
| Triage tool results with a small model before the lead | overlap | T-6815 digest cards (done) |
| Deliver monitor events only on a state change | skip | 145 of 20,934 lead turns came from monitors: under 1% |
| Answer small asks inline instead of spawning | skip | conflicts with T-6309 (streaks to a scout); unmeasured |
| Cap a subagent's return to a verdict | skip for now | unmeasured; the output cap already bounds tool output |
| Race a cheap answer against a mid-effort one | skip for now | doubles spend until the disagreement rate is measured |
| Single checklist reviewer | skip (wild) | review roster cuts already in T-8670 |
| One overlay tree, cut lanes from the diff | skip (wild) | needs T-8681's manifest first; revisit after it lands |
| The deadline chooses the lane count | skip (wild) | needs per-site cost data from T-8682 |
| Plain Claude Code baseline run | skip | no Claude benchmark runs (standing rule) |
| Git refs as state, one SQLite store, a three-verb CLI, a fixed token dictionary, paging the lead's context | skip (wild) | ungrounded: no measure shows these move cost or speed |
| Evict acted-on lead replies; stateless lead turns from a digest | skip for now | the harness owns the context; T-6815 digest covers the readable part |
| Format the base before the first edit | skip | built for .rs (T-5600); diff noise is not a measured finding class |
| Every builder commit passes its affected tests alone | overlap | T-7354 (done) |
| Predict own test failures; tutor reads the plan; footprint spike | skip (wild) | no measured class they move |

Defect found while running round 2: a lens that fails the format keeps only about 200 chars of its raw answer, and a small model's tool-less preamble breaks the parser: captured as T-8692.

Round 2 count: 57 ideas (46 + 11) → 9 built as new tasks in 2 hosts, 11 overlap notes, 4 already built, the rest skipped with a reason.

# Round 3 (2026-11-30)

Steer: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." Three lenses (landing latency, the lead's own cost, reliability), 42 distinct ideas; lens answers in research/brainstorm-20261130-005644.

## What the probes measured
- Landed lanes 2026-11-22..11-29 (372): first builder return to landed median 1.0 h, p90 52.6 h; builder starts per landed lane median 1, p90 3; 73.9% landed with one start.
- Last acceptance to landed: median 0.3 h, p90 1.5 h. The land is not the wait.
- The watchdog's "builder-done to on trunk" (median 58.37 h, p90 180.5 h) mixes the age of 62 returned-but-open lanes into the landed lanes' hours (outcome_of, watchdog.py:86). The time sits in returned lanes that never reach acceptance, and in rework.
- Repeated large tool results: before 2026-11-23, 37-42% of Read results repeated an earlier identical result in the same transcript; since T-6064's Read dedupe landed (2026-11-23 01:59 UTC), 0-3% a day. Grep 0%, Bash 0-2%. The first whole-period count (subagents 32.4%, 27.7M tokens) included pre-11-23 content and overstated today's waste.
- 381 builder reports never returned (205 tasks); session.py:153-156 drops the stream result's subtype and a killed process writes no result, so every one reads as no_report or uncommitted.

## Marks (42)
| Idea | Mark | Where |
|---|---|---|
| Stage clock per lane | built | T-5839 stage_times; aggregate fixed by T-8696 |
| Stage time budget with fallback path | overlap | T-7419 (in T-8379) |
| Land the green prefix of a lane | skip | a lane is one task; a prefix is not a done task |
| Quarantine refusal hot spots | overlap | T-8379 (64 tasks hold 72% of refusals) |
| Continuous rebase of waiting lanes | overlap | T-4349, T-5934 |
| Ship amnesty pass | overlap | T-8233 |
| Age the ready queue | skip | last acceptance to landed median 0.3 h, p90 1.5 h |
| Route returned lanes by reason | overlap | T-7419, T-7420, T-7426; causes come from T-8695 |
| Reviewer concurrency by ship depth | skip | stages measured: review is not the wait |
| Landing ETA and morning receipt | skip | reporting only, moves no number |
| Merge-captain agent | skip | the deterministic action table is cheaper |
| Low-blast lanes land first, review after | overlap | T-3138 part 3, T-4232 M2 (T-6729) |
| Rebuild at 24 h and race the rescue | skip | doubles builder spend |
| Runner owns a lane's lifecycle | built/overlap | T-5960, T-6046, T-6810 |
| Steward session per lane | overlap | T-5960, T-6046 |
| Typed MCP write verbs instead of Bash strings | skip | ungrounded: no count of shell-parse refusals of sampo verbs |
| Exception cards by letter | built/overlap | T-6815, T-7426, T-6046 |
| Memoize lead reads ("unchanged since") | built | T-6064, measured above |
| Routine lead turns on Haiku | skip | the user's call: the lead stays Opus |
| Lead tokens per landed lane ratchet | overlap | T-5585, T-5947, T-5952 |
| Refuse a wake with a pending runner action | skip | 145 of 20,934 lead turns came from monitors |
| Decision log instead of conversation | skip | the harness owns the context |
| Batch exception cards every N minutes | skip | T-6770 done |
| Zero-lead night control | overlap | T-6046, T-6387 |
| Learned decision table from 20,934 turns | skip | T-6815 digest cards serve the readable part |
| Peer-to-peer footprint arbiter | skip | no measured clash class |
| Lead-attention credits per lane | skip | no measured class it moves |
| Cause code on every lane death | build | T-8695 (in T-8697) |
| Route recovery by death cause | build | T-8695 (in T-8697) |
| Commit and report at 80% of the window | build (part) | T-8695's turn_limit route |
| File outbox with ack for reports | overlap | T-5825, T-8641 (in T-8697) |
| Stall by progress fingerprint | overlap | T-5015 |
| Deterministic supervisor tree | overlap | T-7420 |
| Salvage a dead lane's tip | build (part) | T-8695: a tip whose commits pass verify goes to review |
| Fence leases with a token | overlap | T-8615, T-6620 |
| Idempotent lane start | skip | T-1845 done; no measured duplicate starts |
| Dead-letter queue after three deaths | overlap | T-7420, T-8419 |
| Random builder kills in CI | overlap | T-7430 |
| Tool I/O replay to the death point | skip | T-8126 |
| Forecast death from context growth | skip for now | needs T-8695's recorded causes first; round 4 |
| Black-box recorder in subagents | overlap | T-8382, T-6173 |
| Hot standby for high-death classes | skip | doubles spend with no cause data |
| (new, from the probes) Watchdog alarm splits landed hours from open age | build | T-8696 (in T-8697) |

Filed: T-8695 [FIX L] and T-8696 [FIX M] through one intake, batched with T-8641 into host T-8697. Overlap notes on T-6966, T-6859, T-7121, T-8327, T-8379, T-6064 (its measured effect) and T-8689 (the land is not the wait).

## Dryness
Round 3 grounded 2 new items, under the stop line of 3, so the brainstorm stops here. Round 4 is captured as T-8698: rerun the lenses after hosts T-8689, T-8690 and T-8697 land, measuring batch wall time, cited report claims, recorded stop causes and landed-lane hours before new ideas.

Round 3 count: 42 ideas → 2 built as new tasks in 1 host (with T-8641), 3 folded into them, 19 overlap or already built, 18 skipped with a reason.
