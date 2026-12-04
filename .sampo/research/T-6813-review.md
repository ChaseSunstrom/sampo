Verdict: changes needed (intent MEDIUM confirmed; operator MEDIUM confirmed by reading the gate).

lens intent
- MEDIUM callcards._deck_tail stored the deck memo before the empty-shortlist return: a deck change made while no card fits was dropped. FIXED test-first (DeckTail in test_callcards; start_line computes the shortlist first, tail after it).
- LOW funnel() lists only cards with offers or calls, while health/stats list every deck card. CAPTURED T-8796.
- LOW board.part_library health() got list(found)[:HEALTH_MAX] but rows used sorted(found). FIXED (sorted both).

lens edge
- LOW repo_files 30 s timeout versus the 5 s SessionStart hook timeout. FIXED: REPO_FILES_S = 3. The os.walk fallback has no time budget: CAPTURED T-8799.

lens operator
- MEDIUM night 'card bench' (argv[0] == 'card') was not in HEAVY, so it could run beside a land (T-4278). FIXED test-first (NightLand.test_a_card_bench_replays_exam_arms...; "card" added to HEAVY).
- LOW every SessionStart/SubagentStart runs git ls-files and appends offer rows, with no numbers. FIXED with numbers: start_line 72 ms cold / 30 ms warm on 10,116 files; repo_files 20 ms (measured, not a before/after: the path is new).

lens adversary
- LOW callcards._brief strips control characters only; a model-written purpose reaches always-on context. CAPTURED T-8797.
- LOW value() matched a file by substring (a.txt in data.txt). FIXED test-first (_same_file: whole path parts).

Not checked: the ten destructive sinks (none added by this diff); whether the export's cards section displaces later sections under the 32 KiB cap; no screenshots (board.js draw unverified visually); louhi.runs ties on equal run numbers (pre-existing) CAPTURED T-8798.
