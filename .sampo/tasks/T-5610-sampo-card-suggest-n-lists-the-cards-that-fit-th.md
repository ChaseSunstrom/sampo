---
id: T-5610
type: FEATURE
tier: M
status: done
priority: urgent
scope: [.sampo/README.md]
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-27T02:07:49Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:47Z
plan0_scope: []
recoveries: [merge_conflict@2026-11-22T08:50:10Z, red_after_merge@2026-11-22T18:57:59Z]
pilot_for: 2026-11-22T15:13:13Z
review_tree: b18a0873cf47
resolves: [merge_conflict@2026-11-22T15:12:13Z]
ptier: normal
ptier_why: claimed M; 4 files; 158 changed lines; no linked test for plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py
lane_stop_tip: 5a03afdcf8f4e7598428f7dc0b4d8df8ceba0ceb
plan_verify: [sampo card suggest 5]
base: 2837a5f97e5ace8b9be416183c0b2d861226906c
base_tree: 3c18a47afd4936d8f1a6fdd6800a3903196a30ba
run_kept: ~/.claude/foreman.lanes/T-5610
reviewed_tip: f3cc5deec210afb3bcef2ac810992013c41805dd
accepted_tip: f3cc5deec210afb3bcef2ac810992013c41805dd
accepted_at: 1795744492.7
pilot_outcome: accepted
lane_stop: merged 2026-11-27T02:06:39Z
verified: strong
unproven: [docs]
---
# `sampo card suggest [N]` lists the cards that fit this repo (their `files` globs match…
## Raw request
> FEATURE: `sampo card suggest [N]` lists the cards that fit this repo (their `files` globs match tracked files), best first, one line each with the match count, at most 10 lines, so a session or a stranger repo gets a shortlist instead of the 74-card list
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: lib.suggest (lib.py:521) does this for stack cards and `sampo which` for a repo shortlist finds only that one; calling cards have list|show|call|test|rank|bench|author|grow (cmd_card, callcards.py:1845) and no suggest, try or tour. callcards.repo_files (callcards.py:532) gives the file list and each card.json has `files` globs. The shipped deck is plugin/cards: 37 cards, 31 of them art or panel drawing cards and 6 code cards (failing-frame, locate-function, pick-function, py-callers, py-none-guard, py-outline); the 36 file-fact cards (md-, css-, json-, py-, svg-) are machine-local in state/callcards/cards, so a stranger repo is offered few read cards: shipping the proven ones is the starter deck. The "empty panel" premise is mostly false: card list's "no cards yet" (callcards.py:1859) cannot show with 37 shipped, and the Board counts all 74 (board.py:153).
> CONTEXT: tier S; the same matcher feeds the session-start hand and the compact card list
> DONE-WHEN: in a repo holding only .go files `sampo card suggest` lists no py-, md- or css- card, in this repo it lists at least one py- card, both in at most 10 lines :: python3 plugin/tests/run.py test_callcards -k suggest
> DONE-WHEN: `sampo card suggest --json` for this repo is under 2 KB :: python3 plugin/tests/run.py test_callcards -k suggest_json
## Interpretation
Reading 1 (chosen): callcards.suggest(root, n=10, per_family=3) returns [(match count, card)] best first, and 'sampo card suggest [N]' prints one 'COUNT name: purpose[:60]' line per card, at most 10 lines, '--json' under 2 KB. 'Fits' is NOT only the files globs the request names: grounded today, 38 of 73 cards (every py-/md-/css-/json-/svg- file-fact card) carry files ['$path'], a placeholder, so the matcher must read the placeholder's input property pattern (py-outline path pattern '.*\.pyi?', callcards.py:_load keeps it in inputs.properties) and re.fullmatch it over callcards.repo_files(root) (callcards.py:532); literal globs (py-callers '**/*.py', failing-frame) go through _match (callcards.py:579); the 32 art cards with no files can never fit and are skipped. Second grounded fact: here 11 md- cards match 8,016 tracked files against py- cards' 1,230, so raw best-first fills 10 lines with md- cards and the 'at least one py- card' criterion fails; cap each name family (text before the first '-') at per_family=3. Reading 2 (ruled out): a literal-globs-only matcher (finds 3 cards in this repo and none of the file-fact cards).
## Assumptions (confidence)
## Acceptance criteria
- [x] in a repo holding only .go files 'sampo card suggest' lists no py-, md- or css- card, and in this repo it lists at least one py- card, both in at most 10 lines — verify with `python3 plugin/tests/run.py test_callcards -k suggest`
- [x] 'sampo card suggest --json' for this repo is under 2 KB — verify with `python3 plugin/tests/run.py test_callcards -k suggest_json`
## Non-goals
No card try or tour, no starter-deck install, no change to what ships in plugin/cards. The compact 'card list' default is T-5606's and the session Cards: line is T-5611's; both call this suggest(), so land this first. No ranker or ledger change.
## Approach (options → choice → why)
Options. 1) suggest() in callcards.py after repo_files (:547): expand each card's files entries (literal glob via _match; '$name' via that input's pattern with re.fullmatch), count matches, sort by (-count, name), cap per family, take n; cmd_card (callcards.py:1845) gets an act 'suggest' and cli.py:9833 gets it in the action choices. Fails if: a repo holding only .go files lists any py-, md- or css- card, or this repo lists no py- card in 10 lines (both are the DONE-WHEN tests, built with a temp git repo). 2) a stack detector by file extension tables (lib.suggest style, lib.py:521). Fails if: cards authored later with their own patterns never fit, and a second table drifts from the cards. 3) use what exists: rank() with the repo's languages as text (callcards.py:1723). Fails if: it is a lexical guess over card words, not a file match, and ranks a CSS card for a Go repo that says 'style'. 4) do less: count only literal globs. Fails if: only py-callers and failing-frame ever show, so the 36 file-fact cards stay invisible. Choice 1 (83%): meets both DONE-WHEN lines and gives T-5606 and T-5611 one shared matcher; the cost of 73 patterns over 9,733 files is measured by the builder (run it once with time and put the seconds in the evidence), and a cheap early cut keeps it under a second.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/callcards.py, plugin/tests/test_smith_cards.py, docs/map/files-1.md, plugin/lib/sampo/smith.py, plugin/tests/test_left_out.py; past FIXes T-4993.
## Execution prompt
## Steps
1. [x] RED first in plugin/tests/test_callcards.py: suggest tests (a Go-only temp git repo, a repo with .py and many .md files so the per-family cap decides, the json size)
2. [x] callcards.suggest(root, n=10, per_family=3) after repo_files (callcards.py:547): literal globs through _match, $name entries through that input's pattern with re.fullmatch; cmd_card act suggest; cli.py:9833 action choices; update the card verb help text
## Resume here
<!-- auto -->
- 2026-11-22T06:40:20Z step 1/2: RED first in plugin/tests/test_callcards.py: suggest tests (a Go-only temp git repo, a repo with .py and many .md files so the per-family cap decides, the json size)
- git: worktree-agent-a9c6d7a0867c22643; 3 uncommitted: plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/tests/test_callcards.py
## Docs impact
docs/map/files-lib-4.md (new fmcallcards suggest entry)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → ✗ exit 1 · Ran 5 tests in 23.9s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 4.9 s; waited 16 s of 24 s wall for a slot (67%), 16 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree 0cd3dd8a6875] [world c30dcdb9a4] (2026-11-22T06:34:03Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k suggest` → ✗ exit 1 · Ran 5 tests in 16.2s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.3 s; waited 14 s of 16 s wall for a slot (85%), 14 s summed over jobs) / FAILED (1 classes: test_callcards.Suggest) [ran] [tree 0cd3dd8a6875] [world c30dcdb9a4] (2026-11-22T06:34:23Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 5 tests in 9.5s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s; waited 6 s of 10 s wall for a slot (61%), 6 s summed over jobs) / OK [ran] [tree e5bb80de91ab] [world c30dcdb9a4] (2026-11-22T06:35:14Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 5 tests in 9.5s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s; waited 6 s of 10 s wall for a slot (61%), 6 s summed over jobs) / OK [ran] [tree e5bb80de91ab] [world c30dcdb9a4] (2026-11-22T06:35:14Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 8.8s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s) / OK [ran] [tree 92de4062eb0f] [world c30dcdb9a4] (2026-11-22T06:36:04Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 24.3s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree 92de4062eb0f] [world c30dcdb9a4] (2026-11-22T06:36:35Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 6.2s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s) / OK [ran] [tree 92de4062eb0f] [world c30dcdb9a4] (2026-11-22T06:36:45Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.5 s; waited 10 s of 13 s wall for a slot (82%), 10 s summed over jobs) / OK [ran] [tree 92de4062eb0f] [world c30dcdb9a4] (2026-11-22T06:36:59Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 3.6s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s) / OK [ran] [tree cfbc793593e5] [world c30dcdb9a4] (2026-11-22T06:45:59Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 3.7s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s) / OK [ran] [tree cfbc793593e5] [world c30dcdb9a4] (2026-11-22T06:46:07Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.4 s) / OK [ran] [tree cfbc793593e5] [world c30dcdb9a4] (2026-11-22T06:46:12Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest 2>&1 | tail -8` → exit 0 · Ran 6 tests in 9.7s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 5.9 s) / OK [ran] [tree b63de884b6df] [world c30dcdb9a4] (2026-11-22T14:07:20Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 2.9s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.4 s) / OK [ran] [tree b63de884b6df] [world c30dcdb9a4] (2026-11-22T14:08:52Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s) / OK [ran] [tree b63de884b6df] [world c30dcdb9a4] (2026-11-22T14:09:00Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.5 s) / OK [ran] [tree b63de884b6df] [world c30dcdb9a4] (2026-11-22T14:09:03Z)
- (audit intent) `test_callcards -k suggest 6 OK, -k suggest_json 1 OK, whole module 142 OK after the recovery merge; fm-reviewer read callcards.suggest, the card parser and Suggest` → pass: card suggest lists the cards whose files match this worktree, best first, at most 10 lines, --json under 2 KB by construction [tree b63de884b6df] (2026-11-22T14:13:43Z)
- (audit adversary) `reviewer checked credential files and pattern input` → pass: _rel_ok keeps credential files out of the count; patterns matched with fullmatch over tracked names only (LOW: _rel_ok has no test) [tree b63de884b6df] (2026-11-22T14:13:44Z)
- (audit edge) `reviewer checked a Go-only repo, no match, N out of range` → pass: Go-only lists no language card; no match prints one line; LOW: N over 10 is capped silently while the usage line says 1 to 10 [tree b63de884b6df] (2026-11-22T14:13:44Z)
- (audit operator) `checked cost` → pass: about 0.6 s on request only; LOW: deleted tracked files and symlinks count toward a match [tree b63de884b6df] (2026-11-22T14:13:44Z)
- (audit maintainer) `read suggest and _fits` → pass: family cap of 3; LOW: docstring names callers that do not exist yet; cards with an unpatterned $path input never list [tree b63de884b6df] (2026-11-22T14:13:44Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → ✗ exit 1 · run.py: no test matches test_callcards with -k suggest [ran] [tree 7478ca28058a] [world c30dcdb9a4] (2026-11-22T15:14:25Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 4.9s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s) / OK [ran] [tree c98db747febe] [world c30dcdb9a4] (2026-11-22T15:16:59Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.5 s) / OK [ran] [tree c98db747febe] [world c30dcdb9a4] (2026-11-22T15:17:03Z)
- (audit intent) `builder: test_callcards 154 OK; AC1 test_callcards -k suggest 6 OK, AC2 -k suggest_json 1 OK (evidence recorded); test_left_out test_docs OK` → pass: sampo card suggest [N] lists at most 10 cards matching this repo, best first, three per name family [tree c98db747febe] (2026-11-22T15:17:44Z)
- (audit adversary) `read the resolved merge: the kept WIP commit carried conflict markers in callcards.py, cli.py, test_callcards.py` → pass: markers resolved keeping both sides (suggest and reach in choices, help and tests); diff against trunk is additions only [tree c98db747febe] (2026-11-22T15:17:44Z)
- (audit edge) `checked a repo with no matching cards` → pass: suggest prints a short list or none; reach unchanged [tree c98db747febe] (2026-11-22T15:17:44Z)
- (audit operator) `checked cost` → pass: reads card globs only, no model calls [tree c98db747febe] (2026-11-22T15:17:45Z)
- (audit maintainer) `read cmd_card branches` → pass: one action per verb, map line present; resume WIP committing markers filed separately [tree c98db747febe] (2026-11-22T15:17:45Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 3.0s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s) / OK [ran] [tree 705c3ea012c6] [world c30dcdb9a4] (2026-11-27T01:23:32Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.5 s) / OK [ran] [tree 705c3ea012c6] [world c30dcdb9a4] (2026-11-27T01:23:35Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 2.9s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 2.5 s) / OK [ran] [tree 705c3ea012c6] [world c30dcdb9a4] (2026-11-27T01:23:39Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.6 s) / OK [ran] [tree 705c3ea012c6] [world c30dcdb9a4] (2026-11-27T01:23:42Z)
- (audit intent) `sampo:fm-reviewer aa83cc5f9e09250c5` → approve with nits, 4 findings [tree 705c3ea012c6] (2026-11-27T01:28:54Z)
- (audit edge) `sampo:fm-reviewer aa83cc5f9e09250c5` → approve with nits, 1 finding [tree 705c3ea012c6] (2026-11-27T01:28:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 705c3ea012c6] (2026-11-27T01:53:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 705c3ea012c6] (2026-11-27T01:53:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b18a0873cf47] (2026-11-27T01:54:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b18a0873cf47] (2026-11-27T01:54:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b18a0873cf47] (2026-11-27T01:54:50Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k suggest` → exit 0 · Ran 6 tests in 4.3s (1 jobs, 16 at a time; slowest: Suggest 2s; cpu 3.2 s) / OK [ran] [tree a72d7f06ad03] [world c30dcdb9a4] (2026-11-27T02:07:03Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k suggest_json` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Suggest 1s; cpu 1.9 s) / OK [ran] [tree a72d7f06ad03] [world c30dcdb9a4] (2026-11-27T02:07:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f3cc5deec)` → as recorded before the merge, after lane tip f3cc5deec [tree a72d7f06ad03] (2026-11-27T02:07:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f3cc5deec)` → as recorded before the merge, after lane tip f3cc5deec [tree a72d7f06ad03] (2026-11-27T02:07:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f3cc5deec)` → as recorded before the merge, after lane tip f3cc5deec [tree a72d7f06ad03] (2026-11-27T02:07:03Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:15:01Z planned: it has criteria and steps
- 2026-11-22T06:15:04Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5610.builder.md
- 2026-11-22T06:30:47Z focused
- 2026-11-22T06:30:47Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:46:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:22:23Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/cli.py
- 2026-11-22T08:50:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a9c6d7a0867c22643 removed, work kept on worktree-agent-a9c6d7a0867c22643 — recovery 1 of 2: merge conflict
- 2026-11-22T14:04:49Z set priority=urgent
- 2026-11-22T14:04:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5610.builder.md
- 2026-11-22T14:06:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8a9bc71ed18e7872: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T14:06:20Z focused
- 2026-11-22T14:09:15Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:12:11Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/tests/test_callcards.py
- 2026-11-22T15:12:56Z set priority=urgent
- 2026-11-22T15:12:57Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8a9bc71ed18e7872 removed, work kept on worktree-agent-a8a9bc71ed18e7872 (forced: parked by the 09:10 train)
- 2026-11-22T15:13:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5610.builder.md
- 2026-11-22T15:13:13Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T15:13:21Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a8206fc46a46ea5fb: its start point is now this checkout's (was d507161d1); work done in the other is not in this diff
- 2026-11-22T15:13:21Z focused
- 2026-11-22T15:17:11Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:05:31Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:33Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:57:59Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a8206fc46a46ea5fb removed, work kept on worktree-agent-a8206fc46a46ea5fb — recovery 2 of 2: red after merge
- 2026-11-22T18:58:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5610.builder.md
- 2026-11-27T01:18:18Z planning pass: scope .sampo/README.md
- 2026-11-27T01:21:24Z lane: ~/.claude/foreman.lanes/T-5610 on foreman/T-5610
- 2026-11-27T01:21:32Z focused
- 2026-11-27T01:21:41Z focused
- 2026-11-27T01:23:47Z scope: edits to plugin/lib/sampo/callcards.py, cli.py, plugin/tests/test_callcards.py and docs/map/files-lib-4.md are the feature's own files, merged from the builder branch that held them (T-5610 brief's Resume)
- 2026-11-27T02:06:39Z merged foreman/T-5610 in merge train
- 2026-11-27T02:06:41Z scope: widened by the lane diff reviewed and merged at tip f3cc5deec (land)
- 2026-11-27T02:07:22Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T02:07:32Z done
- 2026-11-27T02:07:32Z land: close commit pending
- 2026-11-27T02:07:46Z committed 164767741 (1 file)
- 2026-11-27T02:07:48Z land: close committed
- 2026-11-27T02:07:49Z lane removed: ~/.claude/foreman.lanes/T-5610
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5611 [FEATURE M, planned, 2 steps] SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
- T-5606 [PERFORMANCE M, planned, 2 steps] `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards…
- T-5605 [FEATURE M, planned, 2 steps] Every builder brief and non-builder subagent start names the top 3 fitting calling cards…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: sampo card suggest [N] lists the calling cards whose files match this worktree, best first, at most 10 lines, with --json under 2 KB (T-5610)
TITLE: sampo card suggest [N]: the cards that fit this worktree, best first (T-5610)
LESSON: a ranked list must cap each family of near-identical entries, or the largest family fills it
NUMBERS: none: a new read-only listing; this repo's list runs in 0.63 s wall and its --json is 1326 bytes (measured once)
DOCS: docs/map/files-lib-4.md (new fmcallcards suggest entry)
## Measurements
none: a new read-only listing; this repo's list runs in 0.63 s wall and its --json is 1326 bytes (measured once)
## Lessons
- a ranked list must cap each family of near-identical entries, or the largest family fills it
## Files touched
- docs/map/files-lib-4.md
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_callcards.py
