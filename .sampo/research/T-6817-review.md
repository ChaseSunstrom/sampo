**Verdict:** approve with nits. No CRITICAL, HIGH or MEDIUM finding. The builder's own lens pass is missing (the brief says so), so this review is the only lens pass. I checked test names and code paths, not test bodies.

## lens: intent
- LOW — plugin/lib/sampo/callcards.py ~357-393 (`example_call`) — the criterion says "first passing case"; the code skips refusal cases and takes the first passing applied case (logged decision) — amend the criterion to say so, or accept — high — siblings: none found
- LOW — plugin/lib/sampo/cardauthor.py:300 — truthiness check: a real case with `"facts": {}` or `[]` is not a check, so a card whose correct result is empty cannot pass the gate — test `"facts" in x` instead — medium — siblings: none found
- LOW — plugin/lib/sampo/callcards.py:_origin_of (ORIGINS) — `caller` can also be bench, test or mcp, not only smith, harness or cli — amend the criterion or the wording — high — siblings: none found

## lens: adversary
- Destructive sinks cleared: callcards.py:1171/1177 (rollback of `done`/`made`, which only the call wrote), 1605 (scandir entry of the cache dir, and unlink on a dir fails safely), 2592 (`staged` from `_try`'s own mkdtemp), 2715 (`realpath(mkdtemp)`). sinks.py:112, 294, 299, 301 are detector labels and kill nothing. The test cleanup is not checked.
- LOW — plugin/lib/sampo/callcards.py ~990-995 (`_why`) — the denial line puts the jail's read folders into a model prompt — show the path only — medium — siblings: none found

## lens: edge
- LOW — plugin/lib/sampo/callcards.py:2979 — `n in found` with a list or dict card name raises TypeError before the refusal prints. Repro: `sampo card chain --steps '[{"card":["py-outline"]}]' --read-only` — `isinstance(n, str) and n in found` — high — siblings: none found
- LOW — plugin/lib/sampo/scanlocal.py:24-42 (`changed_lines`) — git-quoted paths (non-ASCII or special characters) give `path=None` and are silently skipped — parse the quoted header — medium — siblings: none found

## lens: operator
- LOW — plugin/lib/sampo/callcards.py:_pick / `task new` — every non-fitting task in a non-sensitive project now writes a row (≤2000 chars) to the global requests.jsonl. Unmeasured; at 20 such tasks a day that is about 40 KB a day, and rotation was not checked — medium — siblings: none found

## lens: maintainer
- LOW — CHANGELOG.md, MASTER.md, docs/map/files-lib-4.md — hunks serve no step (recurring nit) — drop them or tie them to a step — high — siblings: none found

## Acceptance criteria
- T-5637 plan_gap: tests exist (test_callcards.py:2886-2904); assertions not read
- T-5638 teach_back: exists (test_cardmine.py:535); `requests()` reads `title`, so the row is valid
- T-5640 onefile: exists (test_callcards.py:2930-2984; test_cardauthor.py:575-592); bodies not read
- T-5643 denial: exists (test_callcards.py:2995); the reads wiring is in `_spawn`
- T-5649 inline_chain and refused: exist (test_callcards.py:3038-3120)
- T-5650 scan_local and free: exist (test_audit.py:1826-1928); loopback-only on a sensitive project confirmed (moonscale.py:591); budget ledger not verified
- T-5654 example: exists (test_smith_cards.py:41; test_callcards.py:3136-3165); differs from the literal criterion (see intent)
- T-5655 bench_by_model and caller_row: exist (test_callcards.py:3176-3211)

## Implicit decisions
- Refusal cases are skipped for the example line; `_gate` uses truthiness; `covered` scores authored cards only; scanlocal reads files up to 1 MiB; `task new` files misses in non-sensitive projects.

## Not checked
Test bodies; the test-cleanup sink; the bench read path; `moonscale._local` budget ledger; `c.read_meta`. The flagged secret-looking lines: no common secret shapes matched in test_callcards.py or test_cardmine.py.

**Noticed:** the Files-vs-steps map names no step for any of the 14 changed files (plan gap); the `example_call` refusal-skip wants a criterion update.
