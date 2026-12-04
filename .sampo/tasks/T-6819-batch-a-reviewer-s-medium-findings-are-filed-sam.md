---
id: T-6819
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/night.py, plugin/cards/art-abstract/card.json, plugin/cards/art-landscape/card.json, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-26T01:51:35Z
updated: 2026-12-03T20:12:51Z
asked: derived
batch: [T-5663, T-5668, T-5669, T-5673, T-5675, T-5676, T-5677, T-5678]
planned_by: run-plan
rival_at: 2026-12-02T16:39:05Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-6819
lane_branch: foreman/T-6819
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T05:08:02Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-03T05:08:07Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/night.py]
lane_started: 2026-12-03T05:08:18Z
builder_model: haiku
review_tree: 5e352a5ad5e9
changes_asked: aa2f151cbc3405fd8
changes_asked_at: 2026-12-03T05:45:23Z
changes_asked_tree: 5e352a5ad5e9
paused_tree: e18c6481d8b18098df1dacf5babecb1e9f26ce40
dead_ask_said: 4f84f51214bae9360333b71b72c2fdbded5ac50c
reviewed_tip: 1f2ef779352eb6b2b92192a2f4e5d81b89fe34c1
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py
accepted_tip: 1f2ef779352eb6b2b92192a2f4e5d81b89fe34c1
accepted_at: 1796328771.8
---
# Batch: A reviewer's MEDIUM findings are filed …; `sampo card list --here` marks every ca…; Cards carry a group, and dra…
## Raw request
> T-5663: FEATURE: A reviewer's MEDIUM findings are filed as inbox tasks when its report returns, so the lead does not read and hand-capture them @plugin/lib/sampo/hooks.py @plugin/lib/sampo/lanes.py
> CONTEXT: (C52, saving 3) the SubagentStop hook parses fm-reviewer findings and logs each as a finding event (hooks.py:7641-7645, lanes.py:2239) but only HIGH and CRITICAL act (lanes.py:2262 _BLOCKING); a MEDIUM stays an event, and T-5535 captured unsettled follow-ups, not review MEDIUMs; defect_classes (lanes.py:2483) already groups confirmed findings by class. Tier hint: S.
> DONE-WHEN: an approve report with two MEDIUM lines creates two inbox captures naming lens, file and task, and a second hook run adds none :: python3 plugin/tests/run.py test_hooks_subagent -k medium_filed
> T-5668: FEATURE: `sampo card list --here` marks every card runs or needs (confinement, Chromium, a local model) with the reason, from one probe @plugin/lib/sampo/callcards.py
> CONTEXT: (C54, saving 3) doctor has 86 check rows incl. check_landlock (doctor.py:3384, asks only landlock.available(), not the seccomp filter callcards.confinement needs, callcards.py:613), check_sandbox (:3394) and check_headless (:3401); nothing says which cards run here: art-* checkers exit environment with no browser (artkit.py header), model cards need a local server, and `sampo card list` prints all 73 with no status. Tier hint: S.
> DONE-WHEN: a card whose checker needs a browser shows `needs: chromium` when none is found :: python3 plugin/tests/run.py test_callcards -k list_here_marks_needs
> DONE-WHEN: with confinement unavailable every card shows `needs: confinement` and the verb exits 0 :: python3 plugin/tests/run.py test_callcards -k list_here_without_confinement
> T-5669: FEATURE: Cards carry a group, and drawing cards (panel-*, art-*) stay out of the default rank and pick unless the request names drawing @plugin/lib/sampo/callcards.py
> CONTEXT: (C43, saving 3) no card.json key names a group (73 cards); 31 of 37 shipped cards are drawing cards; `sampo card rank "fix the failing test in the lane queue"` puts panel-lanes second at 0.199, over LEXICAL_FLOOR 0.15 (callcards.py:61, rank :1723, pick :1739), so fm code is offered a drawing card for a coding task. Screenshot diff (shot.py:539 over img.py:250), a11y audit (design.py:2133) and SVG grading (panelkit.py:2779, artkit.py:221) already exist as verbs and card checkers. Tier hint: S.
> DONE-WHEN: the coding-task rank lists no drawing card and "draw an architecture panel" still ranks panel-arch first :: python3 plugin/tests/run.py test_callcards -k drawing_group_out_of_default_rank
> DONE-WHEN: `sampo card rank` for a coding request shows no panel- or art- line :: ! sampo card rank "fix the failing test in the lane queue" | grep -q -E "panel-|art-"
> T-5673: FEATURE: `sampo card undo` restores the files of the last applied card call from bytes saved at apply, and refuses when a file changed since @plugin/lib/sampo/callcards.py
> CONTEXT: (C56, saving 2) _apply (callcards.py:810) is all-or-nothing with a content precondition and the result carries the unified diff (:800, DIFF_CAP 8 KB), but nothing keeps the before-bytes after the call, so a bad apply is repaired by hand; the post-apply auto-revert that exists is the lanes' post-merge verify (T-3454), not for card calls. Tier hint: S.
> DONE-WHEN: after a call applies, `sampo card undo` puts every changed file back byte-identical and removes created ones :: python3 plugin/tests/run.py test_callcards -k undo_restores
> DONE-WHEN: undo refuses, naming the file, when a file differs from what the call wrote :: python3 plugin/tests/run.py test_callcards -k undo_refuses_changed
> T-5675: FEATURE: Card output run from the lead session is fenced as data and injection-scanned, as web and MCP results already are @plugin/lib/sampo/hooks.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C58, saving 1) fm code fences every tool result (smith.py:4479, :4497) and fences model-card inputs (callcards.py:893); in the lead session card output is Bash stdout, which the PostToolUse injection note skips (hooks.py:5307-5310 scans only WebFetch, WebSearch, mcp__), and read cards return repo text (py-outline docs, md-blockquotes, py-doc-todos). The Board run-a-card endpoint does not exist (live.py:902-919 guards live POSTs only). Tier hint: S.
> DONE-WHEN: a `sampo card call` result holding an instruction-like line gets the injection note :: python3 plugin/tests/run.py test_hooks -k injection_note_card_call
> T-5676: FEATURE: A card apply refuses a file another live session has leased, naming the holder @plugin/lib/sampo/callcards.py @plugin/lib/sampo/bus.py
> CONTEXT: (C63, saving 1) leases exist per function or file (bus.py:1-5, claim_overlaps :504, preclaim :529, conflict :649) but only the PreToolUse hook checks them, for edit tools (hooks.py:3447), so a card write via Bash passes unseen; _apply (callcards.py:810) notes that a lock shared with editors would close its check-to-replace window; the budget is one global ledger with no owner (budget.py:1-8) and load gates are per feature (core.py:1230, train.py:3343). Tier hint: M.
> DONE-WHEN: with a lease held by another session on a card's target file, `sampo card call` returns refused naming the holder and writes nothing :: python3 plugin/tests/run.py test_callcards -k apply_refuses_leased
> T-5677: FEATURE: Authored cards are sealed: cardauthor records the admitted card's digest and a card whose files differ from it is marked tampered and refused @plugin/lib/sampo/cardauthor.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C61, saving 1) callcards._digest (callcards.py:116) hashes a card folder at load but only feeds the cache key (:1163); authored.jsonl rows hold no digest, so a hand edit of state/callcards/cards/* is re-digested and run; card.json has no version or requires key; run_tests (callcards.py:1754) is scheduled by nothing for authored cards (night.py:104); mcp.py has no card tools to supervise. Tier hint: S.
> DONE-WHEN: an authored card whose gen.py was edited after admission is refused with `tampered` naming the card :: python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited
> T-5678: FEATURE: A night job `cards canary` runs every card's tests and quarantines a card after two failing nights, which rank and pick then skip @plugin/lib/sampo/night.py @plugin/lib/sampo/callcards.py
> CONTEXT: (C62, saving 1) night.py:104 jobs() lists about two dozen jobs and none touches callcards; a card closes only inside one Session after three failed calls (callcards.py:52, :1360) and a low pass rate only sorts it lower (:1263, :1723); the dead-man's switch for run and night exists (doctor.py:2336) and sentinel replays finished tasks' proofs nightly (night.py:30); cross-OS is premise-false for cards (landlock.py:64 is Linux only) although CI already runs macOS (test.yml:24-27). Tier hint: M.
> DONE-WHEN: the dry run lists the job :: sampo night --dry-run | grep -q "cards canary"
> DONE-WHEN: a card failing two canaries is quarantined and absent from rank :: python3 plugin/tests/run.py test_night -k cards_canary_quarantine
## Interpretation
Reading 1: do T-5663, T-5668, T-5669, T-5673, T-5675, T-5676, T-5677, T-5678 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6819. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5663: an approve report with two MEDIUM lines creates two inbox captures naming lens, file and task, and a second hook run adds none — verify with `python3 plugin/tests/run.py test_hooks_subagent -k medium_filed`
- [ ] T-5668: a card whose checker needs a browser shows `needs: chromium` when none is found — verify with `python3 plugin/tests/run.py test_callcards -k list_here_marks_needs`
- [ ] T-5668: with confinement unavailable every card shows `needs: confinement` and the verb exits 0 — verify with `python3 plugin/tests/run.py test_callcards -k list_here_without_confinement`
- [ ] T-5669: the coding-task rank lists no drawing card and "draw an architecture panel" still ranks panel-arch first — verify with `python3 plugin/tests/run.py test_callcards -k drawing_group_out_of_default_rank`
- [ ] T-5669: `sampo card rank` for a coding request shows no panel- or art- line — verify with `! sampo card rank "fix the failing test in the lane queue" | grep -q -E "panel-|art-"`
- [ ] T-5673: after a call applies, `sampo card undo` puts every changed file back byte-identical and removes created ones — verify with `python3 plugin/tests/run.py test_callcards -k undo_restores`
- [ ] T-5673: undo refuses, naming the file, when a file differs from what the call wrote — verify with `python3 plugin/tests/run.py test_callcards -k undo_refuses_changed`
- [ ] T-5675: a `sampo card call` result holding an instruction-like line gets the injection note — verify with `python3 plugin/tests/run.py test_hooks -k injection_note_card_call`
- [ ] T-5676: with a lease held by another session on a card's target file, `sampo card call` returns refused naming the holder and writes nothing — verify with `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased`
- [ ] T-5677: an authored card whose gen.py was edited after admission is refused with `tampered` naming the card — verify with `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited`
- [ ] T-5678: the dry run lists the job — verify with `sampo night --dry-run | grep -q "cards canary"`
- [ ] T-5678: a card failing two canaries is quarantined and absent from rank — verify with `python3 plugin/tests/run.py test_night -k cards_canary_quarantine`
## Non-goals
## Approach (options → choice → why)
1. use what exists: file MEDIUM findings through the existing inbox capture and SubagentStop path (hooks.py and lanes.py), add the card group key to card.json, and reuse cardauthor's digest, the lease and the night jobs; fails if: the inbox capture has no key for lens, file and task, so a second hook run adds duplicates; then key each capture on those three; likely outcome: the dedupe is one added key. 2. do less: ship T-5663, T-5668 and T-5669 (the three the context names at saving 3 each) and defer T-5673, T-5675, T-5676, T-5677 and T-5678 to their own tasks; fails if: the deferred card-safety members (undo, injection note, lease, seal, canary) stay open and a bad card call can still overwrite a leased file; likely outcome: three close and five stay open. 3. do more: one card-runtime change that adds undo, the lease check, the seal and the canary to callcards in one diff; fails if: it touches every card's call path at once, so one failure blocks all eight members; likely outcome: an unreviewable diff. Choice 1 (60%): each member sits in an owner module with its own test, so the members stay small and separately revertible; the do-less option is the fallback if the gate fails on the card-safety members.
## Risks and rollback
What fails if the change is wrong: the MEDIUM filer could flood the inbox if a reviewer emits many MEDIUM lines; the group key could hide a card a coding request needs, so the lead loses a drawing card it asked for by name; the seal could refuse a card the user edited on purpose; the canary could quarantine a healthy card after two flaky runs; undo could stop partway and leave some files restored and others not. Undo: revert the batch commit; close the filed inbox captures by id; remove a group key from card.json to put a card back in the default rank; delete the quarantine entry to lift a quarantine; each member's test and code can also be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/lib/sampo/cli.py; past FIXes T-10000, T-5906, T-5907, T-6332, T-6441.
## Execution prompt
## Steps
1. [x] T-5663: A reviewer's MEDIUM findings are filed as inbox tasks when its report returns, so the…
2. [x] T-5668: `sampo card list --here` marks every card runs or needs (confinement, Chromium, a local…
3. [x] T-5669: Cards carry a group, and drawing cards (panel-*, art-*) stay out of the default rank and…
4. [x] T-5673: `sampo card undo` restores the files of the last applied card call from bytes saved at…
5. [x] T-5675: Card output run from the lead session is fenced as data and injection-scanned, as web…
6. [x] T-5676: A card apply refuses a file another live session has leased, naming the holder
7. [x] T-5677: Authored cards are sealed: cardauthor records the admitted card's digest and a card…
8. [x] T-5678: A night job `cards canary` runs every card's tests and quarantines a card after two…
## Resume here
<!-- auto -->
- 2026-12-03T05:44:22Z steps 8/8 done
- git: foreman/T-6819; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_night.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py
- failures met: nothing to commit, working tree clean
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_hooks_subagent -k medium_filed 2>&1 | tail -25` → ✗ exit 1 · Ran 1 tests in 55.3s (1 jobs, 14 at a time; slowest: ReviewerAudits 4s; cpu 2.3 s; waited 40 s of 55 s wall for a slot (73%), 40 s summed over jobs) / FAILED (1 classes: test_hooks_subagent.ReviewerAudits) [ran] [tree ba9cd73c6d3b] [world c30dcdb9a4] (2026-12-03T05:11:21Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks_subagent -k medium_filed 2>&1 | tail -22` → exit 0 · Ran 1 tests in 11.4s (1 jobs, 14 at a time; slowest: ReviewerAudits 3s; cpu 2.5 s) / OK [ran] [tree e1390aaf4cea] [world c30dcdb9a4] (2026-12-03T05:11:57Z)
- (step 1) `python3 plugin/tests/run.py test_hooks_subagent -k medium_filed 2>&1 | tail -22` → exit 0 · Ran 1 tests in 11.4s (1 jobs, 14 at a time; slowest: ReviewerAudits 3s; cpu 2.5 s) / OK [ran] [tree e1390aaf4cea] [world c30dcdb9a4] (2026-12-03T05:11:57Z)
- (step 1) `python3 plugin/tests/run.py test_hooks_subagent -k medium_filed` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 14 at a time; slowest: ReviewerAudits 3s; cpu 2.2 s) / OK [ran] [tree e1390aaf4cea] [world c30dcdb9a4] (2026-12-03T05:13:47Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k list_here` → exit 0 · Ran 2 tests in 16.6s (1 jobs, 14 at a time; slowest: ListHere 2s; cpu 1.8 s; waited 6 s of 17 s wall for a slot (36%), 6 s summed over jobs) / OK [ran] [tree 2dc713f3dd94] [world c30dcdb9a4] (2026-12-03T05:16:51Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k group` → exit 0 · Ran 2 tests in 5.7s (1 jobs, 14 at a time; slowest: DrawingGroup 1s; cpu 1.7 s) / OK [ran] [tree 6593f800a46e] [world c30dcdb9a4] (2026-12-03T05:20:27Z)
- (ac 8) `python3 plugin/tests/run.py test_hooks -k injection_note_card_call 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -10` → exit 0 · Ran 1 tests in 32.8s (1 jobs, 14 at a time; slowest: CardOutputFence 1s; cpu 2.0 s; waited 20 s of 33 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 5c2c05031e28] [world c30dcdb9a4] (2026-12-03T05:25:04Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k injection_note_card_call 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -10` → exit 0 · Ran 1 tests in 32.8s (1 jobs, 14 at a time; slowest: CardOutputFence 1s; cpu 2.0 s; waited 20 s of 33 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 5c2c05031e28] [world c30dcdb9a4] (2026-12-03T05:25:04Z)
- (ac 9) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → ✗ exit 1 · Ran 1 tests in 14.8s (1 jobs, 14 at a time; slowest: Leases 1s; cpu 1.7 s; waited 8 s of 15 s wall for a slot (54%), 8 s summed over jobs) / FAILED (1 classes: test_callcards.Leases) [ran] [tree eb58572fb4ba] [world c30dcdb9a4] (2026-12-03T05:25:50Z)
- (ac 9) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → exit 0 · Ran 1 tests in 30.0s (1 jobs, 14 at a time; slowest: Leases 1s; cpu 1.9 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs) / OK [ran] [tree 7062c9c347e9] [world c30dcdb9a4] (2026-12-03T05:26:46Z)
- (step 5) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → exit 0 · Ran 1 tests in 30.0s (1 jobs, 14 at a time; slowest: Leases 1s; cpu 1.9 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs) / OK [ran] [tree 7062c9c347e9] [world c30dcdb9a4] (2026-12-03T05:26:46Z)
- (ac 10) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → ✗ exit 1 · Ran 1 tests in 74.4s (1 jobs, 14 at a time; slowest: Seal 3s; cpu 4.5 s; waited 22 s of 74 s wall for a slot (30%), 22 s summed over jobs) / FAILED (1 classes: test_cardauthor.Seal) [ran] [tree d061e34c2d13] [world c30dcdb9a4] (2026-12-03T05:28:48Z)
- (ac 10) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → ✗ exit 1 · Ran 1 tests in 26.0s (1 jobs, 14 at a time; slowest: Seal 3s; cpu 2.2 s; waited 12 s of 26 s wall for a slot (44%), 12 s summed over jobs) / FAILED (1 classes: test_cardauthor.Seal) [ran] [tree 32fcdb60c77a] [world c30dcdb9a4] (2026-12-03T05:29:21Z)
- (ac 10) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → exit 0 · Ran 1 tests in 8.8s (1 jobs, 14 at a time; slowest: Seal 2s; cpu 2.1 s) / OK [ran] [tree 112f0766e4c3] [world c30dcdb9a4] (2026-12-03T05:29:58Z)
- (step 6) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → exit 0 · Ran 1 tests in 8.8s (1 jobs, 14 at a time; slowest: Seal 2s; cpu 2.1 s) / OK [ran] [tree 112f0766e4c3] [world c30dcdb9a4] (2026-12-03T05:29:58Z)
- (step 4) `python3 plugin/tests/run.py test_callcards -k undo_` → exit 0 · Ran 2 tests in 8.8s (1 jobs, 14 at a time; slowest: Undo 2s; cpu 1.9 s) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:30:41Z)
- (ac 8) `python3 plugin/tests/run.py test_hooks -k injection_note_card_call 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran " | tail -2` → exit 0 · Ran 1 tests in 32.5s (1 jobs, 14 at a time; slowest: CardOutputFence 1s; cpu 1.9 s; waited 20 s of 32 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:32:42Z)
- (step 7) `python3 plugin/tests/run.py test_hooks -k injection_note_card_call 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran " | tail -2` → exit 0 · Ran 1 tests in 32.5s (1 jobs, 14 at a time; slowest: CardOutputFence 1s; cpu 1.9 s; waited 20 s of 32 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:32:42Z)
- (step 5) `python3 plugin/tests/run.py test_hooks -k injection_note_card_call` → exit 0 · Ran 1 tests in 28.1s (1 jobs, 14 at a time; slowest: CardOutputFence 1s; cpu 1.8 s; waited 20 s of 28 s wall for a slot (71%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:33:21Z)
- (ac 9) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran " | tail -2` → exit 0 · Ran 1 tests in 32.4s (1 jobs, 14 at a time; slowest: Leases 1s; cpu 2.0 s; waited 20 s of 32 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:33:59Z)
- (step 8) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran " | tail -2` → exit 0 · Ran 1 tests in 32.4s (1 jobs, 14 at a time; slowest: Leases 1s; cpu 2.0 s; waited 20 s of 32 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:33:59Z)
- (step 6) `python3 plugin/tests/run.py test_callcards -k apply_refuses_leased` → exit 0 · Ran 1 tests in 30.7s (1 jobs, 14 at a time; slowest: Leases 2s; cpu 2.0 s; waited 20 s of 31 s wall for a slot (66%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:34:34Z)
- (ac 10) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED)|Ran " | tail -2` → exit 0 · Ran 1 tests in 32.6s (1 jobs, 14 at a time; slowest: Seal 3s; cpu 2.2 s; waited 20 s of 33 s wall for a slot (62%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:35:14Z)
- (step 7) `python3 plugin/tests/run.py test_cardauthor -k seal_refuses_edited` → exit 0 · Ran 1 tests in 35.0s (1 jobs, 14 at a time; slowest: Seal 4s; cpu 2.3 s; waited 20 s of 35 s wall for a slot (57%), 20 s summed over jobs) / OK [ran] [tree 935f952d9994] [world c30dcdb9a4] (2026-12-03T05:35:55Z)
- (ac 12) `python3 plugin/tests/run.py test_night -k cards_canary_quarantine 2>&1 | grep -E "Error|FAIL|OK|Ran " | head -6` → ✗ exit 1 · Ran 1 tests in 31.8s (1 jobs, 14 at a time; slowest: CardsCanary 1s; cpu 1.9 s; waited 18 s of 32 s wall for a slot (57%), 18 s summed over jobs) / FAILED (1 classes: test_night.CardsCanary) [ran] [tree ad23ccd1e713] [world c30dcdb9a4] (2026-12-03T05:37:58Z)
- (ac 12) `python3 plugin/tests/run.py test_night -k cards_canary_quarantine 2>&1 | grep -E "Error|FAIL|OK|Ran |assert" | head -8` → exit 0 · Ran 1 tests in 21.6s (1 jobs, 14 at a time; slowest: CardsCanary 3s; cpu 2.3 s; waited 6 s of 22 s wall for a slot (26%), 6 s summed over jobs) / OK [ran] [tree 5e352a5ad5e9] [world c30dcdb9a4] (2026-12-03T05:39:01Z)
- (step 8) `python3 plugin/tests/run.py test_night -k cards_canary_quarantine` → exit 0 · Ran 1 tests in 12.1s (1 jobs, 14 at a time; slowest: CardsCanary 2s; cpu 2.0 s) / OK [ran] [tree 5e352a5ad5e9] [world c30dcdb9a4] (2026-12-03T05:39:54Z)
- (audit intent) `builder self-review at tip c4fb18a68c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all 12 criteria verify commands re-run in the lane after trunk merge: medium_filed, list_here_marks_needs, list_here_without_confinement, drawing_group_out_of_default_rank, undo_restores, undo_refuses_changed, injection_note_card_call, apply_refuses_leased, seal_refuses_edited, cards_canary_quarantine each OK; sampo night --dry-run lists cards canary; card rank for coding request shows no panel-/art- line [tree bce9f941b5d7] (2026-12-03T13:37:17Z)
- (audit adversary) `builder self-review at tip c4fb18a68c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → adversary: read the diff of hooks.py, cardauthor.py, callcards.py undo, lease check, seal, fence; unreadable seal record refuses not rewrites; undo refuses non-card paths and changed files; lease check same rule as editors; injection note covers --json; no guard code touched; no secfindings file; no hole found [tree bce9f941b5d7] (2026-12-03T13:37:17Z)
- (audit edge) `builder self-review at tip c4fb18a68c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: second MEDIUM run keyed so adds none; confinement unavailable exits 0; undo refuses after hand edit; created files removed; quarantine needs two failing nights; criteria tests all OK after merge [tree bce9f941b5d7] (2026-12-03T13:37:17Z)
- (audit operator) `builder self-review at tip c4fb18a68c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → operator: card list --here, card undo, card canary verbs documented in cli help; night dry run lists the job; refusals name the file or holder [tree bce9f941b5d7] (2026-12-03T13:37:18Z)
- (audit maintainer) `builder self-review at tip c4fb18a68c; lead check: trunk merged, criteria and repo-shape re-run in the lane` → maintainer: changes confined to scope files, T-numbers in comments, tests added per member in test_callcards, test_cardauthor, test_hooks, test_hooks_subagent, test_night [tree bce9f941b5d7] (2026-12-03T13:37:18Z)
- (audit intent) `builder self-review at tip c4fb18a; lead check: trunk merged (tip 1f2ef77), criteria and repo-shape re-run in the lane` → all 12 criteria green in the lane; test_docs test_left_out test_fast_equiv 233 tests OK [tree d28ceca4ecbd] (2026-12-03T20:12:41Z)
- (audit adversary) `builder self-review at tip c4fb18a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read hooks.py MEDIUM capture, cardauthor seal, callcards undo/lease/injection note; no hole found; no T-6819 section in secfindings.md [tree d28ceca4ecbd] (2026-12-03T20:12:42Z)
- (audit edge) `builder self-review at tip c4fb18a; lead check: trunk merged, criteria re-run in the lane` → unreadable seal record, changed-since undo, created-file undo, confinement unavailable, second hook run adds none: all covered by passing tests [tree d28ceca4ecbd] (2026-12-03T20:12:42Z)
- (audit operator) `builder self-review at tip c4fb18a; lead check: trunk merged` → night dry-run lists the cards canary job; card list --here and card undo/canary verbs registered in cli [tree d28ceca4ecbd] (2026-12-03T20:12:42Z)
- (audit maintainer) `builder self-review at tip c4fb18a; lead check: trunk merged` → changes follow existing card/lease/hook patterns with T-ids in docstrings; tests added per criterion [tree d28ceca4ecbd] (2026-12-03T20:12:43Z)
## Log
- 2026-11-26T01:51:35Z created
- 2026-12-02T16:36:44Z planning pass: wrote approach, risks from one model call
- 2026-12-02T17:23:26Z planning pass: wrote dissent from one model call
- 2026-12-03T05:08:02Z lane: ~/.claude/foreman.lanes/T-6819 on foreman/T-6819
- 2026-12-03T05:08:07Z focused
- 2026-12-03T05:08:07Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-03T05:16:08Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/night.py', 'plugin/cards/art-abstract/card.json']
- 2026-12-03T05:16:15Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/night.py', 'plugin/cards/art-abstract/card.json', 'plugin/cards/art-landscape/card.json']
- 2026-12-03T05:16:18Z set scope=['plugin/lib/sampo/bus.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/night.py', 'plugin/cards/art-abstract/card.json', 'plugin/cards/art-landscape/card.json', 'plugin/lib/sampo/cli.py']
- 2026-12-03T05:16:19Z scope widened: card.json art-abstract, art-landscape gain needs chromium (their checkers render through a browser); cli.py gains the --here flag for card list (T-5668)
- 2026-12-03T06:27:04Z hypothesis: test_grow_skips_a_request_a_card_already_covers fails (score 0.497 vs COVER_FLOOR 0.5) before any of my scoring edits; my diff touches no scoring code (_card_text, _index, scorer, idf unchanged), so pre-existing; base run blocked by the guard, so unverified on base
- 2026-12-03T07:11:26Z blocked: Not closable yet: (1) test_hooks has not finished (queued for a CPU slot on the loaded machine, never reported); (2) test_hooks_subagent timed out at 22 of 39 tests (all passing); (3) test_night: steer-checks test fails ('rule one' not in 'steer checks: all hold'), not yet explained; (4) test_cardauthor Grow.test_grow_skips_a_request_a_card_already_covers fails at score 0.497 vs floor 0.5, no scoring code in this diff, not verified on base; (5) the five-lens review came back changes-needed, fixes applied but not re-reviewed; (6) NUMBERS and docs lines missing. Commits 42f267bdf4..bd0ee61d97 on foreman/T-6819.
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** build all five tickets (T-5663, T-5668, T-5669, T-5673, T-5675) as independent S-tier changes. Each is accepted by its own DONE-WHEN command. They touch `hooks.py`/`lanes.py` (T-5663, T-5675) and `callcards.py` (the other four).
- **Only the first ticket:** the paste is a queue and only T-5663 is meant to be built now. Its `@plugin/lib/sampo/hooks.py @plugin/lib/sampo/lanes.py` scope is the only one the header names.
- **Triage, not build:** the "saving N" figures (3, 3, 3, 2, 1) are a ranking input, and the ask is to order or select tickets by saving.
- **T-5675 is unreadable:** the text cuts off mid-sentence ("in the lea…"). It has no DONE-WHEN, so it cannot be built or checked from this input.
Approaches:
- **T-5663, hook-side capture:** in the SubagentStop path near `hooks.py:7641`, after the finding event is logged (`lanes.py:2239`), file an inbox capture for each MEDIUM, outside the `_BLOCKING` set (`lanes.py:2262`). The capture names lens, file and task. A key over (lens, file, task) is checked ag…
- **T-5668, one probe for `card list --here`:** compute confinement, chromium and local-model-server availability once in `callcards.py`. Confinement reuses `callcards.confinement` (`:613`), not doctor's `check_landlock`, which only asks `landlock.available()`. Each card's needs come from a declared …
- **T-5669, group filter in rank and pick:** add `group` to `card.json`, or derive it from the `panel-`/`art-` prefix. `rank` (`:1723`) and `pick` (`:1739`) drop the drawing group before the `LEXICAL_FLOOR` check unless the request names drawing (draw, panel, svg).
- **T-5673, snapshot at apply:** at the end of a successful `_apply` (`callcards.py:810`), save before-bytes, created-file paths and post-write hashes to a state file. `card undo` compares current hashes first, refuses naming the first mismatched file, and otherwise restores bytes and deletes created…
Failure modes:
- **T-5663 dedupe:** if the key uses report text or line order, a reworded or reordered second report double-files. If it checks only the event log (`lanes.py:2239`), a re-run still adds captures. Findings in non-approve reports are also unspecified.
- **T-5669 trigger words:** a keyword like "panel" or "draw" can match coding requests such as `fix the failing test in the lane queue`, and `panel-lanes` is already the second hit at 0.199. The `! … | grep -q` DONE-WHEN passes vacuously if `sampo card rank` errors, so the pytest check has to carry t…
- **T-5668 per-card needs:** the "browser needed" fact for `art-*` cards lives only in the `artkit.py` header, not in `card.json`. A heuristic mislabels cards. The without-confinement test needs the probe forced off, which fails if the probe result is cached across calls.
- **T-5673 snapshot and undo:** writing the snapshot before the all-or-nothing apply succeeds leaves a stale undo record after a failed apply. A second apply overwrites the first snapshot. Restoring bytes can lose file mode, and undoing after a later hand edit must refuse rather than clobber it.
## Dissent
- [x] rival reading: **Likeliest:** build all five tickets (T-5663, T-5668, T-5669, T-5673, T-5675) as independent S-tier changes. Each is accepted by its own DONE-WHEN command. They touch `hooks.py`/`lanes.py` (T-5663, T-5675) and `callcards.py` (the other four). — answered: rejected: the batch keeps all eight members, not five. T-5676, T-5677 and T-5678 each have a runnable criterion and their own revert, so leaving them out gains nothing. Kept from this reading: each m…
- [x] rival reading: **Only the first ticket:** the paste is a queue and only T-5663 is meant to be built now. Its `@plugin/lib/sampo/hooks.py @plugin/lib/sampo/lanes.py` scope is the only one the header names. — answered: rejected: the brief names eight members as one batch, so the header is a batch scope, not only the first ticket's files. The other members name their own owner modules in their context. Rival reading…
- [x] rival reading: **Triage, not build:** the "saving N" figures (3, 3, 3, 2, 1) are a ranking input, and the ask is to order or select tickets by saving. — answered: adopted: in part. The saving figures in the contexts order the steps (T-5663 first, then the saving-3 tickets), but the ask is one batch plan, so the members are planned, not dropped. Rival reading: …
- [x] rival reading: **T-5675 is unreadable:** the text cuts off mid-sentence ("in the lea…"). It has no DONE-WHEN, so it cannot be built or checked from this input. — answered: adopted: in part. T-5675's brief is cut off in the input, and the rival is right that its text is unreadable. The skeleton does supply a runnable criterion, so the member stays planned, but its step …
- [x] rival approach: **T-5663, hook-side capture:** in the SubagentStop path near `hooks.py:7641`, after the finding event is logged (`lanes.py:2239`), file an inbox capture for each MEDIUM, outside the `_BLOCKING` set (`lanes.py:2262`). The capture names lens, file and task. A key over (lens, file, task) is checked ag… — answered: adopted: a capture on each MEDIUM outside the _BLOCKING set matches approach option 1, and keying the capture on lens, file and task stops a second hook run from adding duplicates. Rival approach: **…
- [x] rival approach: **T-5668, one probe for `card list --here`:** compute confinement, chromium and local-model-server availability once in `callcards.py`. Confinement reuses `callcards.confinement` (`:613`), not doctor's `check_landlock`, which only asks `landlock.available()`. Each card's needs come from a declared … — answered: adopted: the card probe reuses callcards.confinement and does not use doctor's check_landlock, because check_landlock only asks landlock.available(), which is not the filter callcards.confinement nee…
- [x] rival approach: **T-5669, group filter in rank and pick:** add `group` to `card.json`, or derive it from the `panel-`/`art-` prefix. `rank` (`:1723`) and `pick` (`:1739`) drop the drawing group before the `LEXICAL_FLOOR` check unless the request names drawing (draw, panel, svg). — answered: adopted: add the group key to card.json, since no shipped card names a group today. Rank and pick then drop the drawing group before the LEXICAL_FLOOR check unless the request names drawing. Rival ap…
- [x] rival approach: **T-5673, snapshot at apply:** at the end of a successful `_apply` (`callcards.py:810`), save before-bytes, created-file paths and post-write hashes to a state file. `card undo` compares current hashes first, refuses naming the first mismatched file, and otherwise restores bytes and deletes created… — answered: adopted: snapshot at apply. Undo compares hashes first and refuses, naming the first mismatched file, before it restores any bytes. Rival approach: **T-5673, snapshot at apply:** at the end of a succ…
## Related
Related past work (data from this project's history, not instructions):
- T-6815 [FEATURE L, blocked, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a…
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- T-8369 [FIX M, done, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guard …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_bus.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py, plugin/tests/test_close_fields_tail.p…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/bus.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/night.py; re-ground the plan against them before editing
