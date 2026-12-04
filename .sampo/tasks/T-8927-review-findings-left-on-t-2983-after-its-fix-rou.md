---
id: T-8927
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/research.py, plugin/tests/test_research.py, research/models]
depends_on: []
source: discovered
created: 2026-11-30T16:54:11Z
updated: 2026-11-30T16:54:11Z
asked: derived
deferred_from: T-2983
inferred_deps: [T-8223]
inferred_why: T-8223: named in its request
---
# Review findings left on T-2983 after its fix rounds
## Raw request
> The lane pilot accepted T-2983 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM CHANGELOG.md:13 The changelog entry still says 'survivors captured as T-8220 to T-8223', but no survivor exists: the notes call the ledger pass 'Not a survivor' and the other four are NOT-YET, and no T-822* task file exists in the lane. The fix delta does not touch CHANGELOG.md.
> - intent: LOW research/T-2983-ledger-surprise.md:14 The note says the 1.22x lift 'is ... which a random ranking nearly clears', but a random ranking's precision equals the base rate 0.61, which already clears the 0.50 literal bar outright, so the bar is not evidence at all.
> - intent: LOW research/T-2983-ledger-surprise.md:6 The filed note's counts (1879 tasks, 1203 positives, train 1315, re-fix 1177) do not match the output file it cites, research/models/T-2983-ledger-surprise.txt (1880, 1204, 1316, 1178), so the filed result cannot be reproduced from the cited output.
> - intent: LOW research/models/elo_backtest.py:42 Criterion 4 asks for models and scenarios rated from bench and exam rows, but the script rates only the four-scenario code-bench models and omits exam rows; the 'top' model is also a sort-order pick among four models tied at 1537.6 (line 50). The NOT-YE
> - operator: MEDIUM CHANGELOG.md:13 The changelog says the T-2983 kill tests left 'survivors captured as T-8220 to T-8223', but the notes say no result is a go (the ledger pass is 'Not a survivor until a person-only label is tested', and the other four are NOT-YET), and no T-822x task file or reference
> - maintainer: MEDIUM research/models/T-2983-rulebook.txt:1 The committed rulebook output still reads 'distilled from decider', but rulebook.py:61 now prints 'distilled from Smith triage find_fix, not the backtest best decider', so the cited evidence file no longer matches the script that produces it; 
> - maintainer: MEDIUM research/T-2983-elo.md:3 The note header says 'Rated on four scenarios', which contradicts its own line 19 and elo_backtest.py:44 ('scenarios are not rated'), so the criterion 4 evidence describes a rating the script does not compute.
> - maintainer: LOW research/models/world_model.py:31 The feats dict at lines 31-33 is built and never read, and its comprehension variable 'kind' shadows the loop's 'kind' from line 27.
> - maintainer: LOW research/models/ledger_surprise.py:13 ftime is filled at line 27 and never read, and the if-branch at lines 19-22 has only 'pass' as its body, so it does nothing.
> - maintainer: LOW research/models/elo_backtest.py:1 collections is imported and never used; rulebook.py:1 and world_model.py:2 have the same unused import.
> - maintainer: LOW research/models/rulebook.py:29 The comment claims features include 'answer-side cues the decider could see (run length)', but line 30 uses only request words, and the stored 'req' at line 31 is never read.
> - maintainer: LOW research/models/rulebook.py:72 The 40-rule cap is hard-coded as the literal 40 in the kill-bar check (line 72, and the message at line 71) while MAX_RULES=40 is defined at line 3, so changing the cap changes the loop but not the verdict.
> - maintainer: LOW research/models/rulebook.py:1 The loader at lines 1-31 is a near-copy of rulebook_triage_base.py lines 1-29, and the hash-based held-out split is repeated in world_model.py:9, rulebook.py:28 and rulebook_triage_base.py:28, so a change to one copy will not reach the others.
> - maintainer: LOW research/models/elo_backtest.py:17 The outcome dict is keyed by y['seed'], and those seed values are scenario names (guard-clause, danger), while the printed label at line 44 says 'scenarios', so the name 'seed' misleads the next reader.
> - maintainer: LOW research/models/ledger_surprise.py:5 Files are opened without with blocks (also elo_backtest.py:5, rulebook.py:11 and 13, rulebook_triage_base.py:10 and 12, world_model.py:13), which breaks the python stack card's 'closed via with' item.
> - maintainer: LOW research/models/ledger_surprise.py:38 day() builds naive datetimes with strptime for UTC timestamps, which breaks the python stack card's 'timezone-aware datetimes' item; the string comparison at line 47 hides the problem.
> - maintainer: LOW research/models/T-2983-world-model.md:1 Five 3-line stub notes in research/models/ repeat the top-level research/T-2983-*.md notes, which adds a second copy to keep in sync for each criterion.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T16:54:11Z created
## Follow-ups captured
