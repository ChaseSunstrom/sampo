---
id: T-9696
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:07:11Z
updated: 2026-12-01T22:07:11Z
asked: derived
trigger: lane-exception
trigger_key: 825293fec8beabfe
inferred_deps: [T-6815]
inferred_why: T-6815: named in its request
---
# FIX: T-6815's pilot raised 3 times at 9b074bd257d8: the land stopped asking there
## Raw request
> FIX: T-6815's pilot raised 3 times at 9b074bd257d8: the land stopped asking there
> lane exceptions: T-6815
> CONTEXT: lane ~/.claude/foreman.lanes/T-6815 at 9b074bd257d8. Lens findings and reason: intent: HIGH plugin/lib/sampo/cardauthor.py:442 The T-5641 split is not built: callcards.py:2984-2985 passes split=getattr(args, 'split', False) into cardauthor.author(), whose signature (cardauthor.…; intent: LOW plugin/lib/sampo/cost.py:2701 The digest's cards line never states tokens saved on real data: saved_tokens is None unless a passed row carries a hand receipt, and no card declares a hand …; adversary: MEDIUM plugin/lib/sampo/graph.py:313 `pack` ranks any graph node that `os.path.exists` accepts (graph.py:281-282 follows symlinks and has no realpath containment, unlike `_repo_files` at g…; adversary: LOW plugin/lib/sampo/graph.py:359 The budgeted pack prints each signature raw: `cli.out` (cli.py:70-71) only applies `c.as_loaded`, not `c.plain`, so a repo `def` line holding a raw ESC or…; adversary: LOW plugin/lib/sampo/callcards.py:2659 `_mutant`'s `finally` calls `shutil.rmtree(root, ignore_errors=True)` with `root = os.path.realpath(tempfile.mkdtemp(...))` and no check that root is…; adversary: LOW plugin/lib/sampo/callcards.py:1186 `exam_load` returns `{}` on any OSError or ValueError (lines 1182-1189), so a corrupt or unreadable exam.json silently drops every recorded failure a…; edge: MEDIUM plugin/lib/sampo/callcards.py:1337 When the retry ask fails because the model went away or timed out (the first ask gave a bad answer, the second `_ask` raises ValueError), `_model_step`…; edge: MEDIUM plugin/lib/sampo/callcards.py:1460 A model card whose after_gen or after_check hook fails after its asks returns that hook's failure without the `info` dict, so Session.call (line 2095) …; edge: LOW plugin/lib/sampo/callcards.py:1199 _exam_record does an unlocked read-modify-write of exam.json, so two concurrent `sampo card exam` runs (two sessions) each read the old file and the last …; edge: LOW plugin/lib/sampo/callcards.py:1202 exam_load accepts any dict, but _exam_record indexes data[model] without checking its type, so a corrupt exam.json whose model entry is a list or string r…; edge: LOW plugin/cards/md-append-bullet/gen.py:42 A whitespace-only text such as ' ' passes the input pattern, is stripped to an empty bullet, and the duplicate check compares the stripped line to '-…; operator: LOW plugin/lib/sampo/callcards.py:1856 A model card call that gives one bad answer and then takes a retry can run past the 240 s row bound: each ask may wait up to MODEL_TIMEOUT (120 s, cal…; operator: LOW plugin/lib/sampo/callcards.py:2852 Night's 'card fuzz --capture' has no time budget and files crashes only after fuzz() has run every card (callcards.py:2852-2860), so when night cuts t…; maintainer: LOW plugin/lib/sampo/callcards.py:216 NON_IDEMPOTENT is an empty frozenset, so the card spec's "idempotent" key can never exempt a card: _load (line 258) always yields idempotent=True, an…; maintainer: LOW plugin/lib/sampo/callcards.py:2648 _mutant repeats _run_cases' per-file write loop (lines 2537-2540: makedirs, open with newline='', write), so the same write-a-case's-files logic now…
> DONE-WHEN: the lane is reviewed clean at a new tip, or its findings are fixed on it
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
- 2026-12-01T22:07:11Z created
## Follow-ups captured
