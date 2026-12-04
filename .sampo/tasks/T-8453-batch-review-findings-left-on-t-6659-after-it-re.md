---
id: T-8453
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/cards/md-append-bullet/card.json, plugin/data/card-grids.json, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/dataproof.py, plugin/lib/sampo/graph.py, plugin/lib/sampo/instr.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/map.py, plugin/lib/sampo/models.py, plugin/lib/sampo/night.py, plugin/lib/sampo/shadow.py, plugin/lib/sampo/train.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py, plugin/skills, plugin/tests/test_accept_check.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py, plugin/tests/test_cost.py, plugin/tests/test_docs.py, plugin/tests/test_finish_cheap_first.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_graph.py, plugin/tests/test_instruments.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_ledger_focus.py, plugin/tests/test_local_shadow.py, plugin/tests/test_night.py, plugin/tests/test_small_cards.py, site/build.py, site/cards.js, site/cards/, site/pages.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:32Z
updated: 2026-12-03T15:02:58Z
asked: derived
batch: [T-8145, T-8148, T-8153, T-8163, T-8197, T-8198, T-8244, T-8253]
inferred_deps: [T-6659, T-6815]
inferred_why: T-6659: named in its request; T-6815: named in its request
rival_at: 2026-12-02T11:17:39Z
rival_split: true
planned_by: run-plan
lane_branch: foreman/T-8453
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T04:39:50Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:39:52Z
plan0_scope: [plugin/cards/md-append-bullet/card.json, plugin/data/card-grids.json, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/dataproof.py, plugin/lib/sampo/graph.py, plugin/lib/sampo/instr.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/localruns.py, plugin/lib/sampo/map.py, plugin/lib/sampo/models.py, plugin/lib/sampo/night.py, plugin/lib/sampo/shadow.py, plugin/lib/sampo/train.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/works.py, plugin/lib/sampo/worksarm.py, plugin/skills, plugin/tests/test_accept_check.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py, plugin/tests/test_cost.py, plugin/tests/test_docs.py, plugin/tests/test_finish_cheap_first.py, plugin/tests/test_finished_lanes_batch.py, plugin/tests/test_graph.py, plugin/tests/test_instruments.py, plugin/tests/test_lane_land.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_ledger_focus.py, plugin/tests/test_local_shadow.py, plugin/tests/test_night.py, plugin/tests/test_small_cards.py, site/build.py, site/cards.js, site/cards/, site/pages.py]
builder_model: haiku
paused_tree: efc7dfa0d5d48425d9d54607e3dcfca778a3e0b4
run_kept: ~/.claude/foreman.lanes/T-8453
pilot_for: tip:c9a4457479c01d666cc30ae7e32a15d4c83a414d
review_tree: efc7dfa0d5d4
pilot_tip: c9a4457479c01d666cc30ae7e32a15d4c83a414d
pilot_inputs: f4131fc482e7051add0a5c6079374e1a94155dec18a144a6140238b4d3fa1cb7
pilot_code: 689ba8f5e534
pilot_ok: [adversary:c9a4457479c01d666cc30ae7e32a15d4c83a414d, edge:c9a4457479c01d666cc30ae7e32a15d4c83a414d]
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T05:40:18Z
changes_asked_tree: d73806c07ef4
pilot_relayed: 2026-12-03T06:01:14Z
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: tip:c9a4457479c01d666cc30ae7e32a15d4c83a414d
pilot_done_tip: c9a4457479c01d666cc30ae7e32a15d4c83a414d
pilot_done_at: 2026-12-03T06:01:37Z
pilot_exc_tip: c9a4457479c01d666cc30ae7e32a15d4c83a414d
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T06:01:37Z
---
# Batch: Review findings left on T-6659 after it…; Review findings left on T-3100 after it…; Review findings left on T-68…
## Raw request
> T-8145: The lane pilot accepted T-6659 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_close_one_view.py:377 T-6443 and T-6527 are not changed by this diff (no test_close_one_view or test_lanes RedFirst file is in the 14-file list), and the builder marked acceptance criteria 7 and 8 as stale without asking the user; the ALLOWED entries the request says
> - intent: MEDIUM The T-4502 half of the request, to re-measure the brief's 54-test baseline for test_accept_check, test_lane_land and test_lane_train (now 142), is not in the diff: no file that builds the brief is touched, and no acceptance criterion checks it.
> - intent: LOW plugin/lib/sampo/train.py:7494 The T-5341 fix (judging the accept on lane_base, not the task base) was already on the base at these lines (T-7292), so this diff only adds tests, and the close does not say the criterion was met before this change.
> - intent: LOW The T-5362 acceptance command `test_accept_check -k worktree` matches only the refused-accept test (item 2); the item 1 test (a clone outside the worktree list) lives in test_finished_lanes_batch.py, and items 3-5 have no criterion at all, so the criterion does not capture the request.
> - intent: LOW plugin/lib/sampo/train.py:7903 T-5362 item (4), the same-second accepted_at race the builder noticed, has no change in the diff and no criterion, so it is silently left open.
> - intent: LOW plugin/lib/sampo/core.py:6336 T-3528 asks to find what resets the focus of T-3306, but the diff only logs every writer and never reports which writer did it, so the root cause is not stated for the user.
> - edge: MEDIUM plugin/lib/sampo/rollback.py:164 When a rollback snapshot names a brief under a different file than the live one, the live file (active) is removed at line 164 and `_log_focus_drop(p, b, "rollback", dst)` at line 165 then reads `dst`, which does not exist, so `core._log_focus_drop` retu
> - edge: LOW plugin/lib/sampo/train.py:1379 In `_probe_once`, a failing `git merge` of a stacked lane tip returns "" (the same branch as a failing base merge), so a lane that is red alone and conflicts with a green lane ahead in the train is released with no test run, and the re-probe in `_run` then re
> - edge: LOW plugin/lib/sampo/core.py:6346 `_log_focus_drop` catches only (OSError, CorruptState), but `_read_brief` opens the file as UTF-8 and `f.read()` (core.py:6245) raises UnicodeDecodeError on a non-UTF-8 byte, so save_brief now raises where it previously wrote the file.
> - adversary: MEDIUM plugin/lib/sampo/lanes.py:8561 A lane the pilot marked changes_asked with a recorded tree T1 and accepted at tip X is landed anyway once its worktree has an uncommitted tracked edit: _lane_tree returns None (lanes.py:8537-8539), so tree is '' and 'T1' in ('', '') is false, and sinc
> - adversary: LOW plugin/lib/sampo/train.py:1379 When a stacked merge fails (a lane ahead conflicts textually with this lane), _probe_once returns '' before any test runs, so a lane that was red alone is promoted to green by the re-probe (the row[2] = '' path in _run) and its note reads 'red alone, gre
> - adversary: LOW plugin/lib/sampo/core.py:6345 _log_focus_drop catches only OSError and CorruptState, but _read_brief opens with encoding utf-8 (core.py:6242) and a brief whose bytes are not valid UTF-8 raises UnicodeDecodeError, which propagates out of save_brief and blocks the save that would repair
> - maintainer: MEDIUM plugin/lib/sampo/sync.py:490 The focus-drop logging added to sync.import_ (sync.py:490 and :514) and to rollback._restore_project (rollback.py:165) has no test that fails without it: test_ledger_focus.py:31-40 calls c._log_focus_drop directly, test_sync.py calls sync.import_ witho
> - maintainer: LOW plugin/lib/sampo/train.py:5325 The once-per-reason dedupe of the held line (T-5362 5) has no test, so reverting it to print on every sort pass passes the whole suite.
> - maintainer: LOW plugin/tests/test_ledger_focus.py:29 The assertion on the writer is assertTrue(e['data']['by']), which accepts any non-empty name, while the comment says it names the writer, so a wrong writer name still passes.
> - maintainer: LOW plugin/lib/sampo/core.py:9508 The cache-hit path now checks clone-lane tips in two mechanisms: the live-tip filter at line 9507 and a separate loop at 9508-9511 that runs a rev-parse per clone lane on every cache hit, so the two must be kept in step by hand.
> - maintainer: LOW plugin/lib/sampo/cli.py:3294 _audit_gaps removes the adversary line by matching the rendered text prefix "audit missing: --lens 'adversary" that line 3289 builds, so the filter depends on the message format.
> - maintainer: LOW CHANGELOG.md:13 The new CHANGELOG line is tagged only (T-6659) and does not mention the T-5341 accept change or the T-5362 clone-tip change, so the entry does not match its neighbours' per-task style and misses behaviour changes.
> - intent: MEDIUM T-4502 asks to re-measure the brief's baseline of 54 tests for test_accept_check, test_lane_land and test_lane_train (now 142) and find where the brief takes it from; the diff touches no brief generator or count source and adds no check on that number, so the baseline stays at 54.
> - intent: MEDIUM plugin/tests/test_close_one_view.py:382 T-6443 and T-6527 ask for fixes to a failing guard and a failing RedFirst test, but the diff changes neither; the guard already lists affected and _others_merged_in in ALLOWED, so the acceptance criteria pass with or without this change and cann
> - intent: LOW plugin/lib/sampo/train.py:7903 T-5362 item (4), the same-second accepted_at race, is listed as a follow-up but the diff does not touch accepted_at stamping, which still uses round(time.time(), 1) at train.py:7304, 7384 and 7903, so two accepts in one second can still tie.
> - adversary: MEDIUM plugin/lib/sampo/sync.py:513 When a sync moves an active brief to another file name (local tasks/T-0001-x.md is active here, the repo's copy is archived or renamed to a path that does not exist locally), os.remove(local.path) runs at line 513 before _log_focus_drop(p, theirs, 'sync
> - adversary: LOW plugin/lib/sampo/core.py:6344 A brief file holding non-UTF-8 bytes makes _read_brief raise UnicodeDecodeError, which is a ValueError but not a CorruptState; _log_focus_drop catches only OSError and CorruptState (core.py:6345), so save_brief raises before write_atomic and the repair wr
> - adversary: LOW plugin/lib/sampo/train.py:1381 _probe_once treats any failed git merge of a stacked lane as no refusal: a real conflict between this lane's tip and a lane ahead in the train returns '' (lines 1381-1384 with _lost_check then return ''), so the re-probe in _run turns a red-alone lane in
> - edge: MEDIUM plugin/lib/sampo/train.py:1379 When a lane red alone on base is re-probed on a stack of green lanes ahead of it, and a stacked merge fails (two lanes ahead conflict with each other, or the stack conflicts with the tip), `_probe_once` returns "" (green) without running any test, and `_ru
> - edge: MEDIUM plugin/lib/sampo/rollback.py:164 When a rollback snapshot names the brief under a different file name, the live active file is removed at line 164 before `_log_focus_drop` runs at line 165, and `_log_focus_drop` reads only `dst`, which does not exist yet, so it returns without logging t
> - edge: LOW plugin/lib/sampo/core.py:6345 `_log_focus_drop` catches only (OSError, CorruptState), but `_read_brief` opens the file as UTF-8, so a brief with invalid UTF-8 bytes raises UnicodeDecodeError (a ValueError, not CorruptState) out of save_brief at line 6356, where the save used to overwrite t
> - maintainer: MEDIUM plugin/lib/sampo/train.py:2491 A lane that is red alone and turns green when stacked is never added to `ahead`, so a later lane that builds on it is re-probed on the stack without it and stays red: in a train A (green, adds helper.py), B (red alone, its test imports helper and add
> - maintainer: MEDIUM plugin/tests/test_ledger_focus.py:31 The three new focus-drop writers in sync.py (lines 490 and 514) and rollback.py (line 165) have no test that fails without them, because test_ledger_focus calls c._log_focus_drop directly instead of sync.import_ or rollback.
> - maintainer: MEDIUM plugin/lib/sampo/train.py:1379 When a stacked merge of a green lane ahead conflicts with this lane, _probe_once returns '' (green) without running the tests, so the re-probe reports 'red alone, green stacked' for a lane that was never probed on the stack.
> - maintainer: LOW plugin/lib/sampo/lanes.py:8523 The _review_hold docstring says '' when the lane was reviewed at tip, but the code now returns a hold when the pilot recorded changes_asked at a reviewed tip (lanes.py:8541-8544), so the docstring contradicts the gate.
> - maintainer: LOW plugin/lib/sampo/cli.py:3294 _audit_gaps removes the tier's adversary group line by string prefix ('audit missing: --lens 'adversary'), which depends on the format string built a few lines above, so a wording change there silently brings back the duplicate adversary line.
> - maintainer: LOW plugin/tests/test_ledger_focus.py:29 The writer check asserts only that the 'by' field is truthy, so a wrong or garbled writer name still passes, while core.py:6356 names the writer by frame introspection (sys._getframe(1)) that a refactor can break silently.
> T-8148: The lane pilot accepted T-3100 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_small_cards.py:1153 The browser checks that a UI card's example renders and that the Cards page works (permalink, filters, search, counts) are skipped when no headless Chromium is present, so on such a machine AC1 and AC2 pass with no rendering verified; only the JSO
> - intent: LOW plugin/tests/test_small_cards.py:1198 AC3 asks for at least 30,000 kept cards and matching counts on the Cards page and the live page, but the test reads only the committed static site/cards/index.json; it never reads the card store and never reads the built or deployed page, so it passe
> - intent: LOW site/cards/data-ml-1.json:23 Published cards contain no-op verification steps such as `echo review`, and the card's check still reads as a real verification, so a user browsing the site gets 30k cards some of whose steps verify nothing; the admit rule only rejects a bare echoed number, n
> T-8153: The lane pilot accepted T-6815 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/cost.py:2709 The request asked for the digest's cards line to show tokens saved, but nothing in the code writes the `hand` or `tokens` fields that cards_summary reads, so in real use saved_tokens is always None and the printed line is only "cards: N calls, M asks miss
> - intent: LOW plugin/cards/md-append-bullet/card.json:6 The card now declares "idempotent": true and gen.py refuses a bullet already under the heading (gen.py:42), but the logged decision says md-append-bullet declares idempotent false because it appends by design; so a repeated identical bullet, such
> - intent: LOW plugin/lib/sampo/graph.py:287 The NEVER rule (no changelog above a named source file) is only enforced against the first named source file, because the sort key compares each file with best, the top named score; with two named .py files and CHANGELOG.md scoring between them, CHANGELOG.md
> - intent: LOW plugin/lib/sampo/callcards.py:2478 _one_line now calls c.plain (bidi and zero-width stripping), which changes every card's printed help and error text, a change the request did not ask for and the CHANGELOG line does not mention.
> - maintainer: MEDIUM plugin/tests/test_callcards.py:2762 class Fuzz(Steps) runs real card generators through callcards.fuzz but has no @confined decorator, unlike the sibling classes Stamp (:2605), Idempotent (:2634) and Exam (:2673). On a host where callcards.confinement() is not available, call() re
> - maintainer: LOW plugin/lib/sampo/cardmine.py:126 miss_count repeats the miss predicate of _pick_misses (no source, scenario or failure_class, text is a str) in its own inline expression, so the two definitions of 'a miss' can drift apart and make the period count disagree with the rows pick() reads.
> - maintainer: LOW plugin/lib/sampo/callcards.py:2226 run_tests sets the pinned-context variable and then delegates to _run_cases(card, pinned), so the pinned state is passed both through the contextvar and as an argument, which is two mechanisms for one value.
> - maintainer: LOW plugin/lib/sampo/graph.py:281 The sort key in pack ranks candidates by a tuple whose meaning is only implied by position; the NEVER rule (changelog or worktree never above a named source file) is encoded in the key ordering without a comment naming it.
> - maintainer: LOW plugin/lib/sampo/callcards.py:1073 Naming mixes styles across the new constants and helpers in the 1073-1098 block (for example MODEL_ASKS next to a short helper name), which departs from the surrounding module's naming.
> T-8163: The lane pilot accepted T-8120 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/hooks.py:2057 Two hook processes for the same lane that run at once (two parallel tool calls, or two sessions) can both pass the check at 2136 before either writes the mark at 2057, because the memo is an unlocked read-modify-write (_memo_read at 1826, write_atomic at 1
> - edge: MEDIUM plugin/lib/sampo/hooks.py:1831 A detached child that hangs, or a pid reused after a reboot (the state folder persists, and _pid_alive at 2030-2031 only checks that some process holds the pid), keeps the flight entry forever because fresh() returns True for any live pid with no time boun
> - edge: LOW plugin/lib/sampo/hooks.py:2037 The in-flight refusal tells the builder to run 'sampo lane start TID' while the detached child still runs, and the Bash hook lets that command through (hooks.py:5247-5249); lanes._start checks lane_started at lanes.py:1028 and records it only at lanes.py:1098
> - edge: LOW plugin/lib/sampo/hooks.py:2113 lane_started is recorded at lanes.py:1098 but the child prints its words only at lanes.py:1100-1103 and on exit, so a call in that gap while the child is still alive takes the pass path, reads the still-empty output at 2113-2114, returns no words, and _lane_s
> - edge: LOW plugin/lib/sampo/hooks.py:2064 A detached child is never signalled and its stdout and stderr go to uncapped files (_new_start_file at 1997-1998), so a runaway start writes without limit until someone kills it, where the old 10 s pipe-and-kill path bounded it.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:2134 A start that dies with no record is retried once only inside the 60 s refusal window: after the second child ends with no record, the refusal is memoed under the session key for LANE_START_RETRY_S, and once that memo expires the next call finds no flight
> - intent: LOW plugin/tests/test_lanes.py:11187 The acceptance criterion 'a start that outlives the hook's timeout keeps running detached' is checked only through mocks: Popen is stubbed, _pid_alive is patched to True in every timeout test, and the test asserts start_new_session and that kill/killpg/os
> - intent: LOW plugin/lib/sampo/hooks.py:2131 When a retried detached start also ends with no record, _lane_start_drop unlinks its .err file unread and the refusal says only 'ended with no record', so a child that wrote 'sampo: refused: base moved' to its error file gives the builder no reason in the h
> T-8197: Shadow builds run while local models are off: 59 of 59 since 2026-11-27 made no commit, 0 tokens, no model (2,097 s of pilot time); skip them and count dud rows as not run
> T-8198: Builder-parity table says Claude first-pass 1-7% and landed 11/917 (M/FEATURE), 40/979 (S/FIX): cost.builder_parity_rows miscounts landed and first-pass lanes
> T-8244: The lane pilot accepted T-6680 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:13 The fix round only rewords the CHANGELOG line to admit the eight T-6680 steers are not recorded, so the request is still undone: no `fm decide --cites 'user steer' --check CMD` records and no checks are built, and the diff touches nothing in the decisions log that the 
> - intent: LOW CHANGELOG.md:13 An internal task-tracking note sits in the user-facing 'Everything else' changelog section, so a reader sees a process gap rather than a change, which the user would not expect in a release log.
> T-8253: FIX: _git's '' default still reads as an empty answer in the other output-deciding gates (about 870 callers); T-6079 converted only the CI-pass gate, changed() and landed status. Sweep the gate reads that decide from output to git_checked.
## Interpretation
Batch of eight members (T-8145, T-8148, T-8153, T-8163, T-8197, T-8198, T-8244, T-8253), each a set of review findings or a fix that must be checked, fixed test-first where real, and closed in one batch. Reading 1 (chosen): one plan, one failing-test pass for every member, per-step tests only, full gates and one review at close. Reading 2 (ruled out): one task per member; ruled out because the batch is already one task with one gate run and the members share files (lanes.py, core.py, train.py, hooks.py, cost.py).
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8145: findings on core._log_focus_drop, rollback dst read and sync/rollback focus-drop writers are covered by a failing-then-passing test — verify with `python3 plugin/tests/run.py test_ledger_focus`
- [ ] T-8145: the stacked-merge probe no longer returns green without running a test — verify with `python3 plugin/tests/run.py test_train_base_recheck`
- [ ] T-8145: a dirty tracked edit in a changes-asked lane does not pass the accept tree check — verify with `python3 plugin/tests/run.py test_accept_check -k Dirty`
- [ ] T-8148: findings on T-3100 fix rounds are either fixed with a test or captured with a reason — verify with `python3 plugin/tests/run.py test_callcards -k Fuzz`
- [ ] T-8153: findings on T-6815 fix rounds are fixed or captured with a reason — verify with `python3 plugin/tests/run.py test_hooks -k memo`
- [ ] T-8163: concurrent hook memo write and pid reuse are covered by a test — verify with `python3 plugin/tests/run.py test_hooks -k flight`
- [ ] T-8197: shadow.pick runs only on a live own LAN server, skips with no shadow model when none is up — verify with `python3 plugin/tests/run.py test_local_shadow -k Pick`
- [ ] T-8197: fm cost --local-parity counts a dud row as not run — verify with `python3 plugin/tests/run.py test_local_shadow -k Dud`
- [ ] T-8197: a loopback shadow is duty-capped at 50 percent per 10 minutes — verify with `python3 plugin/tests/run.py test_local_shadow -k Duty`
- [ ] T-8198: builder parity counts merged lanes as landed and no-changes finishes as first-pass on a fixture — verify with `python3 plugin/tests/run.py test_cost -k BuilderParity`
- [ ] T-8244: the CHANGELOG line states the steers are not recorded and an internal note is not in the release section — verify with `python3 plugin/tests/run.py test_cost -k Changelog`
- [ ] T-8253: output-deciding gate reads use git_checked, not the empty default — verify with `python3 plugin/tests/run.py test_lanes -k GitChecked`
## Non-goals
## Approach (options → choice → why)
1. Reuse the existing finding triage: for each MEDIUM/LOW finding, prove it red with a focused test in the named test file, then fix only the findings that reproduce (rollback.py:_log_focus_drop dst read, train.py:_probe_once stacked-merge returning green, core.py:_log_focus_drop catching only OSError and CorruptState, lanes.py:_lane_tree empty tree accepting a changed lane, hooks.py memo race and pid reuse, shadow pick and dud-row handling, cost.builder_parity_rows join, git_checked sweep). Fails if: the batch is split into eight tasks, which repeats the full gate run eight times. Likely outcome: slower but one green gate. 2. Fix each finding with a minimal edit in its own file and a test per finding, and capture the rest as follow-ups. Fails if: the adversary and edge items are left as notes and not fixed, which would close the criteria without the behaviour change. 3. Rewrite the whole batch as one refactor across core, train, lanes, hooks and cost. Fails if: it breaks the test surface far beyond the findings and no step can be verified alone. Choice 1 (80%): one batch with per-finding failing tests, because it reuses the existing structure, keeps each change small, and matches the batch rule that all failing tests come first.
## Risks and rollback
Touches core.py, rollback.py, train.py, lanes.py, hooks.py, sync.py, cli.py, cost.py, localruns.py and tests. A wrong fix in the lane landing path (lanes.py _lane_tree, train.py _probe_once) could land a red lane. Rollback: revert the single batch merge commit; each member's change is isolated to its own hunks, so a partial revert is also possible per member.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, CHANGELOG.md, plugin/tests/test_lanepilot.py, plugin/lib/sampo/hooks.py, plugin/tests/test_train.py; past FIXes T-10000, T-5906, T-5907, T-6188, T-6239.
## Execution prompt
## Steps
1. [ ] T-8145: write failing tests for the focus-drop writers in test_ledger_focus.py, the stacked probe in test_train_base_recheck.py and the dirty-tree accept in test_accept_check.py
2. [ ] T-8145: fix core._log_focus_drop (catch UnicodeDecodeError and ValueError), rollback dst read, the stacked _probe_once path and lanes._lane_tree empty-tree accept
3. [ ] T-8148: fix or capture the T-3100 review findings: add @confined to Fuzz in test_callcards.py and the miss_count predicate in cardmine.py
4. [ ] T-8153: fix or capture the T-6815 review findings in hooks.py memo read-modify-write and detached-child bounds
5. [ ] T-8163: failing tests for the memo race and pid reuse in test_hooks.py, then the fix in hooks.py
6. [x] T-8197: failing tests for shadow.pick and the Dud and Duty classes in test_local_shadow.py, then the fix in shadow.pick and the parity rollup
7. [x] T-8198: reproduce on a fixture ledger in test_cost.py, then fix the join in cost.builder_parity_rows and localruns.builder_parity
8. [x] T-8244: reword the CHANGELOG line and move the internal note out of the release section
9. [ ] T-8253: sweep the output-deciding gate reads in lanes.py and train.py to git_checked, with a failing test first in test_lanes.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (step 8) `python3 plugin/tests/run.py test_cost -k Changelog` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 14 at a time; slowest: Changelog 0s; cpu 1.3 s) / OK [ran] [tree efc7dfa0d5d4] [world c30dcdb9a4] (2026-12-03T04:45:59Z)
- (step 7) `python3 plugin/tests/run.py test_cost -k BuilderParity` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 14 at a time; slowest: BuilderParity 0s; cpu 1.4 s) / OK [ran] [tree efc7dfa0d5d4] [world c30dcdb9a4] (2026-12-03T04:46:03Z)
- (step 6) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 17 tests in 2.6s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.4 s) / OK [ran] [tree efc7dfa0d5d4] [world c30dcdb9a4] (2026-12-03T04:46:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree efc7dfa0d5d4] (2026-12-03T05:41:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree efc7dfa0d5d4] (2026-12-03T05:41:06Z)
## Log
- 2026-11-29T23:28:32Z created
- 2026-12-02T16:32:49Z planning pass: wrote dissent from one model call
- 2026-12-03T04:39:50Z lane: ~/.claude/foreman.lanes/T-8453 on foreman/T-8453
- 2026-12-03T04:39:52Z focused
- 2026-12-03T04:39:52Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T04:40:05Z focused
- 2026-12-03T04:46:31Z blocked: Partly done, not finishable here. Done and committed on foreman/T-8453 (c9a4457479): T-8198 (cost._built_first + builder_parity_rows: landed counts merged lanes; no-run finishes are no first pass; BuilderParity tests green) and T-8244 (CHANGELOG internal steer line removed; Changelog tests green). Green on trunk with no change: T-8197 (test_local_shadow -k Pick/Dud/Duty). Not done, each blocked on code that is not on trunk: T-8145 (steps 1-2: focus-drop writers, rollback/sync, stacked probe, dirty accept live on unlanded foreman/T-6659, 2 commits; a trial merge conflicted in 6 hunks and was aborted; test_ledger_focus and test_accept_check -k Dirty do not exist on trunk); T-8148 (test_callcards has no Fuzz class; the fix is on unlanded foreman/T-3100); T-8153 and T-8163 (unlanded foreman/T-6815, 22 commits; test_hooks -k flight does not exist; the memo read-modify-write in hooks._lane_start_memo is unlocked on trunk and is the next fix); T-8253 (git_checked does not exist; a sweep of ~870 _git callers to fail=None with a GitChecked test is its own task). Next: land the unlanded branches via their own tasks (T-6659, T-3100, T-6815), then re-run this batch's remaining members.
- 2026-12-03T06:01:37Z lane pilot: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T15:02:57Z lane removed: ~/.claude/foreman.lanes/T-8453 (branch foreman/T-8453 kept: not merged)
- 2026-12-03T15:02:58Z unblocked
## Follow-ups captured
- [ ] FIX: FIX: map.py stamps the building worktree's HEAD, not each worktree's: a lane ahead of the map's HEAD reads no map links until a rebuild (T-7602 follow-up) (f-81c72c39 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Triage-then-fix (likeliest):** For each quoted reviewer finding, verify it against HEAD cf9abf89 and classify it as real, already fixed, or not-a-bug. Fix only the real ones, writing a failing test first. Findings that only concern the process (the builder marking criteria 7 and 8 stale, the T-45…
- **Code defects only:** Fix only the edge and adversary findings that name a line and a behaviour: `rollback.py:164-165` reading `dst` after removing the live file, `_probe_once` at `train.py:1379` returning "" on a stacked merge failure, `_log_focus_drop` at `core.py:6345` not catching `UnicodeDeco…
- **Close-out honesty:** The intent findings are about T-6659's close record: a missing note that T-5341 was already fixed by T-7292, T-5362 items 3-5 left open, and no root cause stated for T-3306. The fix is to amend the task records and open follow-up tasks, not to change code.
- **Unknown tail:** The list is truncated at the maintainer entry ("…"), so there may be further findings I have not seen. The request could also mean that all of them must be handled, which cannot be done without the full text.
Approaches:
- **Per-finding verification table, then red-first fixes:** Read each cited symbol (`rollback._restore_project`, `train._probe_once`, `core._log_focus_drop`, `lanes._lane_tree` and its caller) at the stated line. Reproduce each claim in a test in the matching file (`test_ledger_focus.py`, `test_sync.…
- **Fix `_log_focus_drop` once, at the source:** Broaden the except in `core.py:6345` to include `UnicodeDecodeError` (or `ValueError`), or make `_read_brief` raise `CorruptState` on a decode error. That one change closes both the edge and adversary findings, so the test should be a non-UTF-8 brief g…
- **Make `_probe_once` distinguish a merge conflict from a base failure:** Return a distinct sentinel or status for a failed stacked-lane merge, so `_run` does not treat it as a green re-probe via `row[2] = ''`. The note text ("red alone, gre…") should then say the lane conflicted. The test goes in t…
- **Handle the `_lane_tree` None case in the `lanes.py:8561` land gate:** When the tree is unknown because of an uncommitted tracked edit, treat it as "changed since the pilot asked" and refuse to land, rather than comparing `'T1' in ('', '')`. Write the test as a dirty worktree on a `changes_asked` …
Failure modes:
- **Stale line numbers:** `train.py:7494`, `core.py:6336` and `lanes.py:8561` may point at moved code. Fixing the wrong site, or "fixing" something T-7292 already fixed (the T-5341 lane_base judgement), adds duplicate logic. Check with `git log -S` before editing.
- **Fail-closed regression in `lanes.py`:** Refusing to land whenever `_lane_tree` is None can block legitimate lands where the tree is None for other reasons (a missing worktree, or a clone outside the worktree list as in `test_finished_lanes_batch.py`). Tests in `test_lane_land` and `test_accept_ch…
- **Changing `_probe_once` semantics alters the train's verdicts:** Callers of the "" return (the `_run` re-probe, and the held/dedupe line at `train.py:5325`) may depend on it meaning "no failure". A new sentinel that is not handled in every branch could hold lanes forever, or change the 142-test ba…
- **Swallowing the decode error hides corruption:** If `_log_focus_drop` just catches the error, a corrupt brief is silently ignored for logging while `save_brief` overwrites it. The test must pin which behaviour is intended, since the adversary finding says the raise blocks the repairing save, while…
## Dissent
- [x] rival reading: **Triage-then-fix (likeliest):** For each quoted reviewer finding, verify it against HEAD cf9abf89 and classify it as real, already fixed, or not-a-bug. Fix only the real ones, writing a failing test first. Findings that only concern the process (the builder marking criteria 7 and 8 stale, the T-45… — answered: adopted: this is the approach's step 1. Each quoted finding is checked against HEAD and classed as real, already fixed, or not a bug. Only real ones get a failing test and a fix. (Rival #1: triage th…
- [x] rival reading: **Close-out honesty:** The intent findings are about T-6659's close record: a missing note that T-5341 was already fixed by T-7292, T-5362 items 3-5 left open, and no root cause stated for T-3306. The fix is to amend the task records and open follow-up tasks, not to change code. — answered: adopted: the intent findings concern the close record, not code. The record is amended: T-5341 was already fixed by T-7292, T-5362 items 3 to 5 are reopened as follow-ups, and the root cause for T-33…
- [x] rival reading: **Unknown tail:** The list is truncated at the maintainer entry ("…"), so there may be further findings I have not seen. The request could also mean that all of them must be handled, which cannot be done without the full text. — answered: adopted: the reviewer list is truncated at the maintainer entry, so only the visible findings are acted on. The close says the unseen tail was not checked. (Rival #3: the unknown tail may hold more f…
- [x] rival approach: **Per-finding verification table, then red-first fixes:** Read each cited symbol (`rollback._restore_project`, `train._probe_once`, `core._log_focus_drop`, `lanes._lane_tree` and its caller) at the stated line. Reproduce each claim in a test in the matching file (`test_ledger_focus.py`, `test_sync.… — answered: adopted: a per-finding verification table comes first. Each cited symbol is read at its line, and each claim gets a test in its matching file before any fix. (Rival #4: verification table, then red-f…
- [x] rival approach: **Fix `_log_focus_drop` once, at the source:** Broaden the except in `core.py:6345` to include `UnicodeDecodeError` (or `ValueError`), or make `_read_brief` raise `CorruptState` on a decode error. That one change closes both the edge and adversary findings, so the test should be a non-UTF-8 brief g… — answered: adopted: the except in core._log_focus_drop is broadened to UnicodeDecodeError and ValueError. That one change covers the edge and adversary findings, and the test is a non-UTF-8 brief. Having _read_…
- [x] rival approach: **Make `_probe_once` distinguish a merge conflict from a base failure:** Return a distinct sentinel or status for a failed stacked-lane merge, so `_run` does not treat it as a green re-probe via `row[2] = ''`. The note text ("red alone, gre…") should then say the lane conflicted. The test goes in t… — answered: adopted: _probe_once returns a distinct sentinel for a failed stacked-lane merge, so _run cannot read it as a green re-probe. (Rival #6: distinguish a merge conflict from a base failure in _probe_onc…
- [x] rival approach: **Handle the `_lane_tree` None case in the `lanes.py:8561` land gate:** When the tree is unknown because of an uncommitted tracked edit, treat it as "changed since the pilot asked" and refuse to land, rather than comparing `'T1' in ('', '')`. Write the test as a dirty worktree on a `changes_asked` … — answered: adopted: an unknown tree from a dirty tracked edit must not compare equal to the empty tree. The land gate refuses in that case, and a test covers a dirty worktree in a changes-asked lane. (Rival #7:…
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, done, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guard …
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-6815 [FEATURE L, blocked, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/cards/md-append-bullet/card.json, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/la…; re-ground the plan against them before editing
