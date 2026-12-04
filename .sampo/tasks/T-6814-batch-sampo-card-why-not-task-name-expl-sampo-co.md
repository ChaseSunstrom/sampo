---
id: T-6814
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_callcards.py, plugin/lib/sampo/smithmod.py, plugin/tests/test_scaffold.py, plugin/cards/rg-matches, plugin/cards/jq-paths, plugin/lib/sampo/cardmine.py, plugin/tests/test_cardmine.py, plugin/tests/test_cardauthor.py, plugin/lib/sampo/night.py, plugin/tests/test_night.py]
depends_on: []
source: user
created: 2026-11-26T01:51:32Z
updated: 2026-12-03T23:06:45Z
asked: derived
batch: [T-5618, T-5625, T-5631, T-5633, T-5634, T-5639, T-5644, T-5651]
planned_by: run-plan
rival_at: 2026-11-29T14:35:23Z
rival_split: true
plan_verify: [python3 -I plugin/tests/test_callcards.py, python3 -I plugin/tests/test_rename_cli.py, python3 -I plugin/tests/test_card_kinds.py]
lane: ~/.claude/foreman.lanes/T-6814
lane_branch: foreman/T-6814
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-30T15:03:53Z
plan0_scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cardauthor.py]
lane_started: 2026-11-30T15:03:58Z
builder_model: haiku
review_tree: 5432109e53f8
changes_asked: a917119fc6d6b0fba
changes_asked_at: 2026-11-30T15:59:02Z
changes_asked_tree: baf9375747a2
recoveries: [run_unfinished@2026-11-30T16:04:00Z, run_unfinished@2026-11-30T16:39:47Z]
run_kept: ~/.claude/foreman.lanes/T-6814
resume_model: sonnet
paused_tree: e70638a402918dbbc8f2ca3712140b2eb41df23e
parked_tip: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
parked_for: T-9756
reviewed_tip: 0ae84f302d4703492b7082e2e17ee7b548e9f809
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, sha1(
accepted_tip: 0ae84f302d4703492b7082e2e17ee7b548e9f809
accepted_at: 1796339205.7
---
# Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
## Raw request
> T-5618: FEATURE: `sampo card why-not "<task>" NAME` explains in at most 6 lines why a card did not rank (score against the floor, the shared words and the missing ones with their idf weight), and an offer the agent did not call is recorded with the skip reason when it gives one
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: the loop for missed requests is built: pick files a miss (callcards.py:1739) and bench failures (_file_miss, :1632), cardmine.mine (cardmine.py:296; sources pick_miss, bench_fail, fix_repeat, tool_sequence) turns them into requests and `sampo card grow` authors cards (cardauthor.grow, :518): not new. Missing: `rank` prints only a score and a fits mark (callcards.py:1861, floor 0.15) with no word-level reason; "offered but not called" is visible only in bench rows (bench_events, callcards.py:1586: offered and card_calls) and fm code's quiet note (smith.py:4091); no skip reason is recorded anywhere. Do not ask a model for the reason: compute it from scorer's idf (callcards.py:1702).
> CONTEXT: tier S
> DONE-WHEN: `sampo card why-not "who calls parse" py-outline` prints the score, the floor and the shared and missing words in at most 6 lines, and a card that fits says so :: python3 plugin/tests/run.py test_callcards -k why_not
> T-5625: FEATURE: `sampo codemod rename` is symbol-aware for Python and checked: only real identifiers change, then the affected tests run and a red run rolls it back
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: smithmod.py:59 cmd_codemod rename rewrites OLD as a whole word in every tracked text file (strings, comments, same-named symbols) and verifies nothing; `sampo check --affected` exists to run the touched files' tests (canary cmd_codemod, _union_map found); train.py:481 _union_map already resolves registry-file conflicts at land time. Lead effect: one call replaces a Grep, N Edits and a verification re-read per rename.
> DONE-WHEN: on a fixture `sampo codemod rename old_name new_name --apply` changes the def, imports and call sites but not a string or comment holding old_name, and restores every file when the affected tests fail :: python3 plugin/tests/run.py test_scaffold -k codemod
> DONE-WHEN: the preview prints a diff capped at 40 lines plus the file count, so a large rename costs one capped read :: python3 plugin/tests/run.py test_scaffold -k codemod_preview
> T-5631: FEATURE: A "wrap" card is a manifest (argv template plus one parser from a fixed list, no gen.py) that returns typed facts from a jailed tool run
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:178 knows py, template, model and chain only; `sampo quiet` (cli.py:5364) and `sampo check` give a pass line or a raw tail with no typed facts, and `sampo fail` handles test failures only (canary cmd_quiet found); the jail (callcards.py:626 _system_reads) reads /usr, /lib, /bin and the scratch copy, which has no .git, so first manifests must be file tools: jq and rg (both in /usr/bin). Lead effect: a typed {matches:[file:line]} or {errors:[...]} replaces a 100-line tool log and its re-read.
> DONE-WHEN: `sampo card list` shows wrap cards `rg-matches` and `jq-paths`, each with 3 tests.json cases (facts, bad_input, tool missing -> environment) that pass :: python3 plugin/tests/run.py test_callcards -k wrap
> DONE-WHEN: a wrap card runs under the same landlock and seccomp as a py card and a manifest naming a shell or a path outside the allowed dirs is refused at load :: python3 plugin/tests/run.py test_callcards -k wrap_confined
> T-5633: FEATURE: cardmine's tool_sequence requests come from `sampo repeats --sequences` rows, so each names real call shapes and ranks by calls saved
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardmine.py:219 _tool_sequences sees only tool names ("tool sequence: Grep Read Edit") and filed 0 of the 92 requests, while repeats.py:193 sequences returns ranked routines with normalised shapes and saved = count x (calls - 1); the top ones today are sampo bookkeeping and pgrep/tail waits, so card-shaped routines (they read or rewrite a file) need a filter. Lead effect: the cards built target the lead's actual multi-call routines.
> NEVER: copy example text, paths or file names into requests.jsonl (cardmine.py header: aggregates and shapes only; a test plants a secret in every source)
> DONE-WHEN: with transcripts holding one 4-call file-reading routine in 5 sessions, mine() files one request naming its command shapes with saved >= 15, ranked above a routine that saves 2 :: python3 plugin/tests/run.py test_cardmine -k sequence
> DONE-WHEN: a routine whose steps are only sampo bookkeeping verbs or pgrep/tail waits files no request :: python3 plugin/tests/run.py test_cardmine -k bookkeeping
> T-5634: FEATURE: `sampo card grow --drain` authors every pending card request in value order across batches until a budget or error stop, and a rerun resumes
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:518 grow takes one batch per run and pending() (cardauthor.py:151) sorts by repeat count only; requests.jsonl has 92 rows and authored.jsonl 67 answers (about 25 unanswered), and the ledger already makes reruns resume; no --drain flag (canary grow, pending, outcomes found). Lead effect: indirect: callable cards arrive sooner and junk requests are closed as unfit once.
> DONE-WHEN: with a stub writer and 25 pending requests, grow(drain=True) answers all of them in value order, and a second call after a simulated crash asks no request already answered :: python3 plugin/tests/run.py test_cardauthor -k drain
> DONE-WHEN: `sampo card grow --drain --max-calls 40` prints one line per batch and a final remaining count :: sampo card grow --help | grep -c -- --drain
> T-5639: FEATURE: cardmine files one card request per `avoid` rule of the stack cards matching the project's stack, each carrying the card name, section and licence class
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: stack cards have an `avoid` section (sampo lib show NAME --section avoid), lib.py:597 _licence_class gives provenance for library sources, and cardauthor.author turns a one-line request into a gated checker card; cardmine.py:51 SOURCES has no rule source (canary _licence_class, SOURCES found). Lead effect: indirect: a checker card replaces reading a stack card's review list, once cards are wired for the lead (C31).
> NEVER: request a rule from a source whose licence class is not open, or copy more than the rule's one line
> DONE-WHEN: with a fixture stack card of three avoid rules, mine() files three stack_rule requests that name card, section and licence, and a second run files none :: python3 plugin/tests/run.py test_cardmine -k stack_rule
> T-5644: FEATURE: `sampo card export NAME --out DIR` and `sampo card import DIR` move a card between machines with a digest manifest and a fresh jailed test run before admission
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:99 card_dirs already shares cards across a machine's projects (unsigned) and _digest (callcards.py:116) plus cardauthor._try/_gate (cardauthor.py:275, :241) are the pieces for a verified import; rune.py:1632 _refresh_cards is for prose cards (canary card_dirs, _digest found). Lead effect: none direct. Signing is deferred: proof is the card's own tests passing in this machine's jail, not a key.
> NEVER: admit an imported card on its digest alone; its own tests must pass here
> DONE-WHEN: export then import into an empty store reproduces the digest, and an imported card with a tampered gen.py is rejected with the failing case :: python3 plugin/tests/run.py test_callcards -k exchange
> T-5651: FEATURE: `sampo night` grows calling cards: the card miners file requests, local writers author them overnight, and the Board and digest show what was admitted
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo card grow` (callcards.py:1904 -> cardauthor.grow, cardauthor.py:518) mines requests (cardmine.py:299) and authors them with local writers, but night.jobs (night.py:104-155) schedules moons grow (:125) and "cards grow" (:131), which is `playbooks small grow` (smallcards, another store), never `card grow`; the ledger holds 6 cards_author events against 16 cards_grow; board.GROWS (board.py:27) charts cards_grow and moons_grow only; state/callcards holds 67 authored rows (36 admitted, 22 unfit, 6 rejected, 3 covered) and 92 requests; moonscale._locals (moonscale.py:617) already includes own profiles; selection, a shadow lane and generator self-heal have no code.
> CONTEXT: tier S
> DONE-WHEN: `sampo night --dry-run` lists a "card author" job at 0.00 USD when a local or own model answers and card requests are pending, and none for a sensitive project or with no pending request :: python3 plugin/tests/run.py test_night -k card_author
> DONE-WHEN: the Board library part counts cards_author events in its hourly kept chart :: python3 plugin/tests/run.py test_board -k cards_author
## Interpretation
Reading 1: do T-5618, T-5625, T-5631, T-5633, T-5634, T-5639, T-5644, T-5651 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6814. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5618: `sampo card why-not "who calls parse" py-outline` prints the score, the floor and the shared and missing words in at most 6 lines, and a card that fits says so — verify with `python3 plugin/tests/run.py test_callcards -k why_not`
- [x] T-5625: on a fixture `sampo codemod rename old_name new_name --apply` changes the def, imports and call sites but not a string or comment holding old_name, and restores every file when the affected tests fail — verify with `python3 plugin/tests/run.py test_scaffold -k codemod`
- [x] T-5625: the preview prints a diff capped at 40 lines plus the file count, so a large rename costs one capped read — verify with `python3 plugin/tests/run.py test_scaffold -k codemod_preview`
- [x] T-5631: `sampo card list` shows wrap cards `rg-matches` and `jq-paths`, each with 3 tests.json cases (facts, bad_input, tool missing -> environment) that pass — verify with `python3 plugin/tests/run.py test_callcards -k wrap`
- [x] T-5631: a wrap card runs under the same landlock and seccomp as a py card and a manifest naming a shell or a path outside the allowed dirs is refused at load — verify with `python3 plugin/tests/run.py test_callcards -k wrap_confined`
- [x] T-5633: with transcripts holding one 4-call file-reading routine in 5 sessions, mine() files one request naming its command shapes with saved >= 15, ranked above a routine that saves 2 — verify with `python3 plugin/tests/run.py test_cardmine -k sequence`
- [x] T-5633: a routine whose steps are only sampo bookkeeping verbs or pgrep/tail waits files no request — verify with `python3 plugin/tests/run.py test_cardmine -k bookkeeping`
- [x] T-5634: with a stub writer and 25 pending requests, grow(drain=True) answers all of them in value order, and a second call after a simulated crash asks no request already answered — verify with `python3 plugin/tests/run.py test_cardauthor -k drain`
- [ ] T-5634: `sampo card grow --drain --max-calls 40` prints one line per batch and a final remaining count — verify with `sampo card grow --help | grep -c -- --drain`
- [x] T-5639: with a fixture stack card of three avoid rules, mine() files three stack_rule requests that name card, section and licence, and a second run files none — verify with `python3 plugin/tests/run.py test_cardmine -k stack_rule`
- [x] T-5644: export then import into an empty store reproduces the digest, and an imported card with a tampered gen.py is rejected with the failing case — verify with `python3 plugin/tests/run.py test_callcards -k exchange`
- [x] T-5651: `sampo night --dry-run` lists a "card author" job at 0.00 USD when a local or own model answers and card requests are pending, and none for a sensitive project or with no pending request — verify with `python3 plugin/tests/run.py test_night -k card_author`
- [x] T-5651: the Board library part counts cards_author events in its hourly kept chart — verify with `python3 plugin/tests/run.py test_board -k cards_author`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: why-not computed from the scorer's idf weights in callcards.py with no model call; codemod on the existing smithmod rename path with a stdlib ast pass to find real identifiers; wrap cards as manifests under the existing confinement; cardmine and grow reused as they are. Fails if: the ast pass misses attribute or import forms, so a rename leaves a stale call site that only a test covering it would catch. 2. Use an external rename tool such as rope or a language server. Fails if: it is not installed in the environment and adds a dependency the repo does not declare. 3. Do less: ship why-not and the codemod only and defer wrap cards, sequence mining, grow drain, stack rules, exchange and the night job. Likely outcome: five of the eight members stay open and the batch cannot close. Choice 1 (65%): stdlib ast keeps the dependency set unchanged, and the red-run rollback limits a missed site to a failed test rather than a silent break.
## Risks and rollback
If the change is wrong, a rename rewrites a string or comment or misses a call site, or a wrap card runs a shell outside the allowed directories. The red-run rollback and the load refusal limit the damage, but a silent miss in an untested path survives. Undo: revert the batch commit, restore files from the rename's own backup, and disable the wrap card loader and the grow drain flag.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] T-5618: `sampo card why-not "<task>" NAME` explains in at most 6 lines why a card did not rank…
2. [x] T-5625: `sampo codemod rename` is symbol-aware for Python and checked: only real identifiers…
3. [x] T-5631: A "wrap" card is a manifest (argv template plus one parser from a fixed list, no gen.py)…
4. [x] T-5633: Cardmine's tool_sequence requests come from `sampo repeats --sequences` rows, so each…
5. [x] T-5634: `sampo card grow --drain` authors every pending card request in value order across…
6. [x] T-5639: Cardmine files one card request per `avoid` rule of the stack cards matching the…
7. [x] T-5644: `sampo card export NAME --out DIR` and `sampo card import DIR` move a card between…
8. [x] T-5651: `sampo night` grows calling cards: the card miners file requests, local writers author…
## Resume here
<!-- auto -->
- 2026-11-30T17:30:06Z steps 8/8 done
- git: foreman/T-6814; 17 uncommitted: plugin/cards/git-ignore-add/card.json, plugin/cards/json-remove-key/card.json, plugin/cards/json-set-key/card.json, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/cardgap.py, plugin/lib/sampo/cardmine.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/night.py, plugin/lib/sampo/smithmod.py
- touched since last checkpoint: plugin/lib/sampo/cardauthor.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k why_not` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: WhyNot 0s; cpu 1.7 s) / OK [ran] [tree a5bd079aaa08] [world c30dcdb9a4] (2026-11-30T15:05:48Z)
- (step 2) `python3 plugin/tests/run.py test_scaffold -k codemod` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: Codemod 0s; cpu 1.6 s) / OK [ran] [tree e5dc5cf1d937] [world c30dcdb9a4] (2026-11-30T15:08:19Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k why_not` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: WhyNot 1s; cpu 1.6 s) / OK [ran] [tree e5dc5cf1d937] [world c30dcdb9a4] (2026-11-30T15:08:22Z)
- (ac 5) `python3 plugin/tests/run.py test_callcards -k wrap_confined 2>&1 | tail -3` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Wrap 0s; cpu 1.4 s) / OK [ran] [tree a9000832eab1] [world c30dcdb9a4] (2026-11-30T15:11:29Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k wrap_confined 2>&1 | tail -3` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Wrap 0s; cpu 1.4 s) / OK [ran] [tree a9000832eab1] [world c30dcdb9a4] (2026-11-30T15:11:29Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k wrap` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: Wrap 1s; cpu 1.6 s) / OK [ran] [tree a9000832eab1] [world c30dcdb9a4] (2026-11-30T15:12:05Z)
- (step 4) `python3 plugin/tests/run.py test_cardmine -k sequence && python3 plugin/tests/run.py test_cardmine -k bookkeeping` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Sources 0s; cpu 1.3 s) / OK [ran] [tree 0e8c47b07c19] [world c30dcdb9a4] (2026-11-30T15:16:33Z)
- (ac 8) `python3 plugin/tests/run.py test_cardauthor -k drain 2>&1 | tail -15` → ✗ exit 1 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: Grow 0s; cpu 1.3 s) / FAILED (1 classes: test_cardauthor.Grow) [ran] [tree 638eadbd999e] [world c30dcdb9a4] (2026-11-30T15:18:35Z)
- (step 5) `python3 plugin/tests/run.py test_cardauthor -k drain && sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · OK / 0 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:26:14Z)
- (step 5) `cd ~/.claude/foreman.lanes/T-6814 && python3 plugin/tests/run.py test_cardauthor -k drain && sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · OK / 0 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:26:30Z)
- (step 5) `sampo card grow --help 2>&1 | head -2; echo ENV-$(which sampo); echo PWD-$PWD` → exit 0 · ENV-/home/chase/.local/bin/sampo / PWD-/home/chase/.claude/foreman.lanes/T-6814 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:26:35Z)
- (step 5) `python3 plugin/tests/run.py test_cardauthor -k drain && sampo card grow --help | grep -c drain` → ✗ exit 1 · OK / 0 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:26:50Z)
- (step 5) `sampo card grow --help > /tmp/x-help.txt 2>&1; echo LINES-$(wc -l < /tmp/x-help.txt); grep -n drain /tmp/x-help.txt | head -3; echo DONE` → exit 0 · LINES-47 / DONE [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:26:54Z)
- (step 5) `sampo card grow --help | wc -l` → exit 0 · 47 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:27:01Z)
- (step 5) `python3 plugin/tests/run.py test_cardauthor -k drain && grep -c -e '"--drain"' plugin/lib/sampo/cli.py` → exit 0 · OK / 2 [ran] [tree a0fd99882665] [world c30dcdb9a4] (2026-11-30T15:27:16Z)
- (ac 10) `python3 plugin/tests/run.py test_cardmine -k stack_rule 2>&1 | tail -6` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 1.3 s) / OK [ran] [tree 612efd1d96dc] [world c30dcdb9a4] (2026-11-30T15:28:29Z)
- (step 6) `python3 plugin/tests/run.py test_cardmine -k stack_rule 2>&1 | tail -6` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 1.3 s) / OK [ran] [tree 612efd1d96dc] [world c30dcdb9a4] (2026-11-30T15:28:29Z)
- (step 6) `python3 plugin/tests/run.py test_cardmine -k stack_rule` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 1.3 s) / OK [ran] [tree 612efd1d96dc] [world c30dcdb9a4] (2026-11-30T15:28:48Z)
- (step 7) `python3 plugin/tests/run.py test_callcards -k exchange` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: Exchange 1s; cpu 2.3 s) / OK [ran] [tree 085f7140dea7] [world c30dcdb9a4] (2026-11-30T15:30:19Z)
- (ac 12) `python3 plugin/tests/run.py test_night -k card_author 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: NightMoons 0s; cpu 1.5 s) / OK [ran] [tree a0c0cef44075] [world c30dcdb9a4] (2026-11-30T15:31:57Z)
- (step 8) `python3 plugin/tests/run.py test_night -k card_author 2>&1 | tail -15` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: NightMoons 0s; cpu 1.5 s) / OK [ran] [tree a0c0cef44075] [world c30dcdb9a4] (2026-11-30T15:31:57Z)
- (ac 13) `python3 plugin/tests/run.py test_board -k cards_author 2>&1 | tail -4` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.5 s) / OK [ran] [tree a0c0cef44075] [world c30dcdb9a4] (2026-11-30T15:32:01Z)
- (step 8) `python3 plugin/tests/run.py test_night -k card_author && python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.4 s) / OK [ran] [tree a0c0cef44075] [world c30dcdb9a4] (2026-11-30T15:33:53Z)
- (ac 10) `python3 plugin/tests/run.py test_cardmine -k stack_rule 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)" | head` → ✗ exit 1 · Ran 5 tests in 1.0s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 0.9 s) / FAILED (1 classes: test_cardmine.StackRules) [ran] [tree 7ee87dee3f1f] [world c30dcdb9a4] (2026-11-30T15:40:26Z)
- (ac 2) `timeout 300 python3 plugin/tests/run.py test_scaffold -k codemod 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: Codemod 0s; cpu 1.2 s) / FAILED (1 classes: test_scaffold.Codemod) [ran] [tree f3ea423319a9] [world c30dcdb9a4] (2026-11-30T15:45:09Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k why_not` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: WhyNot 1s; cpu 1.6 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:03Z)
- (ac 2) `python3 plugin/tests/run.py test_scaffold -k codemod` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: Codemod 1s; cpu 1.6 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:05Z)
- (ac 3) `python3 plugin/tests/run.py test_scaffold -k codemod_preview` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Codemod 0s; cpu 1.3 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:08Z)
- (ac 4) `python3 plugin/tests/run.py test_callcards -k wrap` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 16 at a time; slowest: Wrap 0s; cpu 1.4 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:10Z)
- (ac 5) `python3 plugin/tests/run.py test_callcards -k wrap_confined` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Wrap 0s; cpu 1.1 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:12Z)
- (ac 6) `python3 plugin/tests/run.py test_cardmine -k sequence` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Sources 0s; cpu 1.0 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:14Z)
- (ac 7) `python3 plugin/tests/run.py test_cardmine -k bookkeeping` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Sources 0s; cpu 1.0 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:19Z)
- (ac 8) `python3 plugin/tests/run.py test_cardauthor -k drain` → exit 0 · Ran 3 tests in 9.2s (1 jobs, 16 at a time; slowest: Grow 8s; cpu 7.3 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:29Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:30Z)
- (ac 10) `python3 plugin/tests/run.py test_cardmine -k stack_rule` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 1.0 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:32Z)
- (ac 11) `python3 plugin/tests/run.py test_callcards -k exchange` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: Exchange 1s; cpu 2.0 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:34Z)
- (ac 12) `python3 plugin/tests/run.py test_night -k card_author` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NightMoons 0s; cpu 1.1 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:37Z)
- (ac 13) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.3 s) / OK [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:39Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain; sampo --version 2>&1 | head -2; echo PLUG=$SAMPO_PLUGIN_ROOT` → exit 0 · sampo 1.2.51 / PLUG= [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:51:55Z)
- (ac 9) `pwd; sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · ~/.claude/foreman.lanes/T-6814 / 0 [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:52:04Z)
- (ac 9) `python3 plugin/bin/sampo card grow --help | grep -c -- --drain` → exit 0 · 2 [ran] [tree baf9375747a2] [world c30dcdb9a4] (2026-11-30T15:52:08Z)
- (ac 11) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_callcards -k exchange 2>&1 | grep -E "^(FAIL|ERROR):|Ran |^OK|FAILED" | head -20` → ✗ exit 1 · Ran 6 tests in 2.7s (1 jobs, 16 at a time; slowest: Exchange 2s; cpu 2.4 s) / FAILED (1 classes: test_callcards.Exchange) [ran] [tree b9c31030a465] [world c30dcdb9a4] (2026-11-30T16:02:50Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k why_not` → exit 0 · Ran 6 tests in 2.3s (1 jobs, 16 at a time; slowest: WhyNot 1s; cpu 1.7 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 2) `python3 plugin/tests/run.py test_scaffold -k codemod` → exit 0 · Ran 7 tests in 2.6s (1 jobs, 16 at a time; slowest: Codemod 1s; cpu 1.7 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 3) `python3 plugin/tests/run.py test_scaffold -k codemod_preview` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Codemod 0s; cpu 1.6 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 4) `python3 plugin/tests/run.py test_callcards -k wrap` → exit 0 · Ran 5 tests in 2.5s (1 jobs, 16 at a time; slowest: Wrap 1s; cpu 1.8 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 5) `python3 plugin/tests/run.py test_callcards -k wrap_confined` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Wrap 0s; cpu 1.5 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 6) `python3 plugin/tests/run.py test_cardmine -k sequence` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Sources 0s; cpu 1.4 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 7) `python3 plugin/tests/run.py test_cardmine -k bookkeeping` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Sources 0s; cpu 1.4 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 8) `python3 plugin/tests/run.py test_cardauthor -k drain` → exit 0 · Ran 3 tests in 15.7s (3 jobs, 16 at a time; slowest: Grow.test_grow_drain_answers_every_pending_request_in_value_order_across_batches 7s, Grow.test_grow_drain_a_rerun_after_a_crash_asks_no_request_already_answered 7s, Grow.test_grow_drain_with_retry_needs_a_call_cap_or_it_is_refused 0s; cpu 10.6 s; waited 7 s of 16 s wall for a slot (47%), 14 s summed over jobs) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 10) `python3 plugin/tests/run.py test_cardmine -k stack_rule` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: StackRules 0s; cpu 1.4 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 11) `python3 plugin/tests/run.py test_callcards -k exchange` → exit 0 · Ran 6 tests in 8.1s (6 jobs, 16 at a time; slowest: Exchange.test_exchange_the_cli_round_trip_prints_each_step 2s, Exchange.test_exchange_export_then_import_into_an_empty_store_reproduces_the_digest 1s, Exchange.test_exchange_a_tampered_card_with_a_restamped_manifest_is_refused_by_its_failing_case 1s; cpu 4.1 s; waited 5 s of 8 s wall for a slot (66%), 18 s summed over jobs) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 12) `python3 plugin/tests/run.py test_night -k card_author` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: NightMoons 1s; cpu 1.5 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 13) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: Collect 1s; cpu 1.6 s) / OK [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:36Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:32:44Z)
- (ac 9) `python3 -I ~/.claude/foreman.lanes/T-6814/plugin/bin/sampo card grow --help | grep -c -- --drain` → exit 0 · 2 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:33:00Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:33:12Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:33:24Z)
- (ac 9) `python3 -I ~/.claude/foreman.lanes/T-6814/plugin/bin/sampo card grow --help | grep -c -- --drain` → exit 0 · 2 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:33:34Z)
- (ac 9) `sampo card grow --help | grep -c -- --drain` → ✗ exit 1 · 0 [ran] [tree e70638a40291] [world c30dcdb9a4] (2026-11-30T17:33:41Z)
- (audit intent) `builder self-review at tip aa9778111d; lead check: trunk merged (d38db14787), criteria re-run in the lane` → all 13 DONE-WHEN verify cmds pass in lane (why_not 6, wrap 5, wrap_confined 1, exchange 6, codemod 7, codemod_preview 1, sequence 1, bookkeeping 1, stack_rule 6, drain 3, card_author 1, board cards_author 1, grow --drain help); test_card_kinds 8 OK [tree 7cd646c6ca6a] (2026-12-03T13:37:23Z)
- (audit adversary) `builder self-review at tip aa9778111d; lead check: trunk merged (d38db14787), criteria re-run in the lane` → read wrap-card load validation (argv allow-list per tool, no shell, minimal jail env, tool_path only drops defaults), export/import (sha256 per file, snapshot then admit gate, digest re-check), codemod --check (no shell, restore on red); no hole found [tree 7cd646c6ca6a] (2026-12-03T13:37:24Z)
- (audit edge) `builder self-review at tip aa9778111d; lead check: trunk merged (d38db14787), criteria re-run in the lane` → rg exit 1 is an answer (count 0), tool missing is environment, unparsable python left alone, 0 changes prints nothing-to-change; conflicts in 3 card kinds taken from trunk (cases:config) and test_callcards both classes kept [tree 7cd646c6ca6a] (2026-12-03T13:37:25Z)
- (audit operator) `builder self-review at tip aa9778111d; lead check: trunk merged (d38db14787), criteria re-run in the lane` → sampo card why-not/export/import and grow --drain print one line per batch and a remaining count; codemod preview capped at 40 lines [tree 7cd646c6ca6a] (2026-12-03T13:37:25Z)
- (audit maintainer) `builder self-review at tip aa9778111d; lead check: trunk merged (d38db14787), criteria re-run in the lane` → wrap manifests are data, parsers a fixed list, tests per card; no new global state (thread-local tool path reset per case) [tree 7cd646c6ca6a] (2026-12-03T13:37:25Z)
- (audit intent) `builder self-review at tip 0ae84f302d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → all 8 members' criteria verify commands pass (why_not, wrap, exchange, codemod, sequence, bookkeeping, stack_rule, drain, card_author, cards_author; grow --help shows --drain); every step has its test [tree 71769c7b2c1a] (2026-12-03T23:06:34Z)
- (audit adversary) `builder self-review at tip 0ae84f302d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read wrap-card argv allowlist (WRAP_FLAGS, per-thread tool_path check, no shell/path argv0), card export/import (sha256 per file, private snapshot, jailed gate, digest re-check) and codemod rollback; no hole found [tree 71769c7b2c1a] (2026-12-03T23:06:34Z)
- (audit edge) `builder self-review at tip 0ae84f302d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs and test_fast_equiv green; test_left_out was red on two silent [:5] cuts (cardauthor, smithmod), fixed with c.joinmore and re-run green [tree 71769c7b2c1a] (2026-12-03T23:06:35Z)
- (audit operator) `builder self-review at tip 0ae84f302d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → card why-not, export/import, grow --drain and night card-author job print one-line results; red codemod check restores files [tree 71769c7b2c1a] (2026-12-03T23:06:35Z)
- (audit maintainer) `builder self-review at tip 0ae84f302d; lead check: trunk merged, criteria and repo-shape re-run in the lane` → new code follows existing helpers (c.joinmore, write_atomic, cc._digest); tests added per criterion [tree 71769c7b2c1a] (2026-12-03T23:06:36Z)
## Log
- 2026-11-26T01:51:32Z created
- 2026-11-29T14:33:30Z planning pass: wrote approach, risks from one model call
- 2026-11-29T15:05:04Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:36:23Z planning pass: wrote dissent from one model call
- 2026-11-29T15:36:32Z planning pass: scope plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cardauthor.py
- 2026-11-30T06:41:05Z overlap: T-8667 (in T-8672) class line in FIX briefs and edge/sibling lines in builder reports (brainstorm T-8623)
- 2026-11-30T15:03:49Z lane: ~/.claude/foreman.lanes/T-6814 on foreman/T-6814
- 2026-11-30T15:03:53Z focused
- 2026-11-30T15:03:53Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-30T15:05:43Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py']
- 2026-11-30T15:05:45Z scope: widened with plugin/tests/test_callcards.py: the batch's tests live there (WhyNot, wrap, exchange); T-5618 done in lane
- 2026-11-30T15:07:39Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py']
- 2026-11-30T15:07:40Z scope: widened with plugin/lib/sampo/smithmod.py and plugin/tests/test_scaffold.py: step 2 (T-5625) is the codemod rename in smithmod, its tests in test_scaffold Codemod
- 2026-11-30T15:10:57Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py', 'plugin/cards/rg-matches', 'plugin/cards/jq-paths']
- 2026-11-30T15:10:58Z scope widened for T-5631: the two wrap cards are new card folders (rg-matches, jq-paths) the brief asks for
- 2026-11-30T15:14:47Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py', 'plugin/cards/rg-matches', 'plugin/cards/jq-paths', 'plugin/lib/sampo/cardmine.py', 'plugin/tests/test_cardmine.py']
- 2026-11-30T15:14:48Z step 4 hypothesis: the tool-name source (_tool_sequences over events) is the wrong input; repeats routines with file-step filter and calls-saved ranking are the right one. Tests now red for that reason; next: cardmine.py
- 2026-11-30T15:20:23Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py', 'plugin/cards/rg-matches', 'plugin/cards/jq-paths', 'plugin/lib/sampo/cardmine.py', 'plugin/tests/test_cardmine.py', 'plugin/tests/test_cardauthor.py']
- 2026-11-30T15:20:23Z scope widened for step 5 (T-5634 card grow --drain): cardauthor.grow drain loop, its callcards/cli call site and flag, test_cardauthor drain tests
- 2026-11-30T15:22:52Z hypothesis: the shipped rg-matches/jq-paths cards dilute idf so count-words scores under COVER_FLOOR (0.48); alt: the admitted card is not in the scorer deck. Test: score 'count the words of a file' against the deck with and without the two new cards
- 2026-11-30T15:23:05Z result: new cards move count-words 0.392 -> 0.398 (not the cause); count-words scores 0.39-0.48 for paraphrases on its own. Next: request its purpose sentence
- 2026-11-30T15:28:49Z step 6: stack_rule source in cardmine: one request per Avoid bullet of the project's map-matched stack cards (card, section, licence); uncapped and not covered-dropped; keyed dedupe
- 2026-11-30T15:31:35Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py', 'plugin/cards/rg-matches', 'plugin/cards/jq-paths', 'plugin/lib/sampo/cardmine.py', 'plugin/tests/test_cardmine.py', 'plugin/tests/test_cardauthor.py', 'plugin/lib/sampo/night.py']
- 2026-11-30T15:31:35Z set scope=['plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cardauthor.py', 'plugin/tests/test_callcards.py', 'plugin/lib/sampo/smithmod.py', 'plugin/tests/test_scaffold.py', 'plugin/cards/rg-matches', 'plugin/cards/jq-paths', 'plugin/lib/sampo/cardmine.py', 'plugin/tests/test_cardmine.py', 'plugin/tests/test_cardauthor.py', 'plugin/lib/sampo/night.py', 'plugin/tests/test_night.py']
- 2026-11-30T15:31:36Z scope widened: night.py and test_night.py for step 8 (T-5651 card author night job)
- 2026-11-30T17:13:24Z scope widened to plugin/lib/sampo/cardgap.py: test_card_kinds is a planning verify command; its EXAM_KINDS was a stale 3-kind copy of louhi.KINDS, so shipped cards with exam:config/exam:docs were refused
- 2026-11-30T17:15:32Z scope widened to plugin/cards/{git-ignore-add,json-set-key,json-remove-key}/card.json: kinds exam:config -> exam:bug (exam:config is not in louhi.KINDS; these are py code cards, the T-5133 expectation is exam:bug)
- 2026-11-30T17:31:28Z scope: plugin/cards/{git-ignore-add,json-set-key,json-remove-key}/card.json kinds exam:config->exam:bug (test_card_kinds, a planning verify) and plugin/lib/sampo/cardgap.py EXAM_KINDS=louhi.KINDS; the MAX_FILES->MAX_ENTRIES message fix in cardauthor.py is in scope
- 2026-11-30T17:31:29Z follow-ups settled: f-b368a374 captured T-8939
- 2026-11-30T17:33:23Z criterion 9 verify now runs the lane's own plugin (python3 -I plugin/bin/sampo ...): the bare sampo on PATH is the promoted tree, which lacks --drain until this lands (same check, lane code)
- 2026-11-30T17:33:50Z blocked: criterion 9's stored verify (sampo card grow --help | grep -c -- --drain) runs the promoted sampo, which has no --drain until this lands; the lane's own plugin gives 2 (recorded, exit 0). All other criteria and gates green: full test_callcards 236 OK, test_cardauthor OK, test_cardmine 48 OK, test_night 82 OK, test_scaffold OK, test_card_kinds 8/8 OK, test_rename_cli OK. Diff left uncommitted in the lane for the land; export stale-file bug filed as T-8939; two fm-reviewer passes incomplete (no verified findings).
- 2026-12-03T13:37:12Z scope: plugin/tests/test_context_tax.py and test_parallel.py come in only through the foreman/build merge (the lane's diff to the trunk is empty for both); the lane did not edit them
- 2026-12-03T13:37:27Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cardauthor.py: done, _ = concurrent.futures.wait(running, return_when=concurrent.futures.FIRST… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T23:06:37Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cardauthor.py: done, _ = concurrent.futures.wait(running, return_when=concurrent.futures.FIRST… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-8939] FIX: FIX: card export into an existing folder keeps files a card no longer has; the digest covers them and import admits them (cardauthor.export, found in T-6814 review) (f-b368a374 folded)
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Implement all three ticket specs as one `sampo` CLI change set: add `card why-not` to `plugin/lib/sampo/cli.py`, make `cmd_codemod rename` in `smithmod.py` Python-symbol-aware and checked, and register a `wrap` card kind in `callcards.py`.
- Treat T-5618 as the active task because its DONE-WHEN names `python3 plugin/tests/run.py test_callcards -k why_not`; T-5625 and T-5631 are adjacent mined features, so build only rank explanation and `bench_events` skip-reason recording.
- Read it as a card-automation request: the goal is cards/hooks that replace manual turns, so extend `cardauthor.grow` and `cardmine.mine` to emit cards for `why-not`, `codemod rename`, and `wrap`, not only hand-wire the CLI.
- Read it as a token-saving constraint: the 6-line `why-not`, capped `codemod_preview`, and typed `wrap` facts are cost controls, so optimize `callcards.py` ranking output, `smithmod.py` diff preview, and `sampo quiet`/`sampo check` fact extraction.
Approaches:
- For `why-not`: change the scorer around `callcards.py:1702` to return score, floor, shared words, and missing words with idf; add `cmd_card_why_not` in `cli.py` that prints at most 6 lines and says fit when score is above floor, and store `skip_reason` on `bench_events` rows at `callcards.py:1586` …
- For `codemod rename`: replace whole-word rewrite in `smithmod.py:59 cmd_codemod` with Python tokenizer/AST rename: collect `ast.FunctionDef`, `ast.Import`, `ast.ImportFrom`, and `ast.Name`/`ast.Attribute` identifiers, rewrite only `NAME` tokens, keep strings/comments unchanged, and preview a 40-lin…
- For checked rename: after writing replacements, compute affected Python files from the rename set, invoke the existing `sampo check --affected` behaviour, and if the run is red restore the pre-rename file snapshots before returning failure.
- For `wrap`: add `wrap` to the card-kind switch at `callcards.py:178` as manifest-only: validate an `argv` template and a fixed `parser` value, run the command through the same jailed tool path backing `sampo quiet` at `cli.py:5364`, and return structured facts instead of allowing `gen.py` or raw ta…
Failure modes:
- `why-not` becomes model-authored: if `cmd_card_why_not` calls a model or reuses `quiet` tail instead of using `callcards.py:1702` idf, it violates the spec; or it omits idf weight for missing words and exceeds 6 lines.
- `codemod rename` is not symbol-aware: if `cmd_codemod` still regexes whole words or replaces all `NAME` tokens without AST context, it rewrites strings/comments or unrelated same-named variables; if rollback uses partial `git checkout` instead of per-file snapshots, a red `sampo check --affected` l…
- `codemod_preview` misses cap: if preview prints full unified diff or file contents, the DONE-WHEN “40 lines plus file count” fails; if preview applies changes, it violates preview-only behaviour.
- `wrap` becomes untyped or unsafe: if `callcards.py` accepts arbitrary `gen.py` or lets the parser return raw stdout, `sampo quiet`/`sampo check` still get raw tails; if `argv` is expanded outside the jail, the card leaks tool access.
## Dissent
- [x] rival reading: Treat T-5618 as the active task because its DONE-WHEN names `python3 plugin/tests/run.py test_callcards -k why_not`; T-5625 and T-5631 are adjacent mined features, so build only rank explanation and `bench_events` skip-reason recording. — answered: rejected: the batch closes as one, and five of the eight members would stay open if only T-5618 were built; T-5618 still records the skip reason in bench_events as its brief requires, for: rival read…
- [x] rival reading: Read it as a card-automation request: the goal is cards/hooks that replace manual turns, so extend `cardauthor.grow` and `cardmine.mine` to emit cards for `why-not`, `codemod rename`, and `wrap`, not only hand-wire the CLI. — answered: rejected: why-not and codemod rename are CLI features, not card-shaped work, so routing them through cardauthor.grow or cardmine.mine adds a loop they do not need; only the wrap and mined members (T-…
- [x] rival reading: Read it as a token-saving constraint: the 6-line `why-not`, capped `codemod_preview`, and typed `wrap` facts are cost controls, so optimize `callcards.py` ranking output, `smithmod.py` diff preview, and `sampo quiet`/`sampo check` fact extraction. — answered: adopted: the 6-line why-not output and the 40-line diff cap are the cost controls the criteria already enforce, so the reading is applied as an output-size limit rather than a separate optimization p…
- [x] rival approach: For `codemod rename`: replace whole-word rewrite in `smithmod.py:59 cmd_codemod` with Python tokenizer/AST rename: collect `ast.FunctionDef`, `ast.Import`, `ast.ImportFrom`, and `ast.Name`/`ast.Attribute` identifiers, rewrite only `NAME` tokens, keep strings/comments unchanged, and preview a 40-lin… — answered: adopted: stdlib ast keeps the dependency set unchanged, and the criteria require that strings and comments holding the old name stay untouched, for: rival approach: For `codemod rename`: replace whol…
- [x] rival approach: For checked rename: after writing replacements, compute affected Python files from the rename set, invoke the existing `sampo check --affected` behaviour, and if the run is red restore the pre-rename file snapshots before returning failure. — answered: adopted: the criteria require every file restored when the affected tests fail, so the snapshot restore is part of the checked rename, for: rival approach: For checked rename: after writing replaceme…
- [x] rival approach: For `wrap`: add `wrap` to the card-kind switch at `callcards.py:178` as manifest-only: validate an `argv` template and a fixed `parser` value, run the command through the same jailed tool path backing `sampo quiet` at `cli.py:5364`, and return structured facts instead of allowing `gen.py` or raw ta… — answered: adopted: the wrap manifest runs through the same jail as a py card and is refused at load if it names a shell or a path outside the allowed dirs, so gen.py and raw tool access are not allowed for wra…
## Related
Related past work (data from this project's history, not instructions):
- T-6815 [FEATURE L, active, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a …
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- T-5604 [FEATURE M, blocked, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its…
- decision 2026-11-28: [cites: user steer 2026-11-25: every failed turn and command across all sessions, multichain sequences into cards and automations] [check: python3 p…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
