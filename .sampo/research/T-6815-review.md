# T-6815 review (sampo:fm-reviewer, five lenses, read-only, no tests run)

Verdict: approve with nits. No HIGH or CRITICAL finding verified. Four LOW items are unverified observations from reading.

## lens: intent
- none

## lens: adversary
- none. Destructive sinks cleared: callcards.py:1038, 1044, 1487, 2288, 2363; cardauthor.py:340, 342, 481, 494. Targets are bounded sources (os.walk of the work copy with symlinks rejected, realpath(mkdtemp), sha1[:12] dir, staged mkdtemp). Caveat: a test stubbing tempfile.mkdtemp to "" would make realpath return cwd; no touched test does this.
- Subprocess at callcards.py:805 is a fixed argv, no shell. Kill at callcards.py:826 goes through killsafe.killpg on a real Popen pid.

## lens: edge
- LOW dataproof.py:81-112: csv/jsonl loaded whole into an in-memory sqlite table, bounded by the 10 s deadline, no size cap. Confidence low, not measured.

## lens: operator
- LOW callcards.py:2387 and night.py card fuzz job: one confined subprocess per mutant (cards x cases x 3 seeds); count and wall-clock not measured.
- LOW cost.py:2697,2703 (cards_summary on every digest; reads calls.jsonl and requests.jsonl): not measured. cost.py is committed, not in this diff.

## lens: maintainer
- LOW cardmine.py:126 miss_count: no direct test; covered only indirectly by test_cost.py:2133-2145. Confidence medium.

## Acceptance criteria
- T-5620 (digest --json holds cards {calls, saved_tokens, missed_asks}; no cards key when empty): met by reading; test_cost.py:2133-2145 asserts both. Not run by reviewer.
- T-5624 (graph pack --budget 1500 lists callcards.py in first 3 files, no .claude/worktrees/, at most 1500 tokens): not verifiable from code alone; not run by reviewer.

## Implicit decisions
- Split writer gives no second paid try after a checker-pass failure.
- Fuzz skips model cards.
- miss_count excludes rows with source, scenario or failure_class set.
- Rejected dir keyed by sha1[:12] of normalized request.
- idempotent defaults true unless card.json says false.
- SQL capped at 40 rows and 10 s.
