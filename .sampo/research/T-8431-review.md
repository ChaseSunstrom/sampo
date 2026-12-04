# T-8431 review (sampo:fm-reviewer, one pass, five lenses)

Verdict from the reviewer: changes needed (2 MEDIUM, 4 LOW). Its findings and this lane's disposition:

## intent
- MEDIUM rune.py _uplift_rows returns duplicates already on disk (AC says it keeps one row per key). FIXED: _uplift_rows counts a generation's first benched row and first gap row per run once; test_uplift_rows_count_a_generations_bench_and_gap_once_even_when_a_race_wrote_both.
- LOW request said "catch Exception"; code catches KeyError only. KEPT, by plan: broadening to Exception hides bugs as skipped rows; TypeError test pins the propagation. Stated in the close note.

## adversary
- No findings. Destructive sinks cleared (louhi.py mkdtemp target, moonscale.py fullmatch name, rune.py SHAPE-checked rel path).

## edge
- MEDIUM the append used the default 5 s lock wait after minutes of exam_loop; a LockTimeout dropped the bench. FIXED: append waits up to 120 s (rune.py _append_uplift). A timeout after 120 s still ends as a skipped row (retried on the next select). No test for the timeout path (NOT ADDED).

## operator
- LOW skipped rows append one line per select on a failing gen. PRE-EXISTING for the other caught errors; the KeyError path now follows the same rule. KEPT.
- LOW the bench runs outside the lock, so two concurrent selects each pay one bench. KEPT by plan: holding the lock across the bench stalls selects (plan failure mode).

## maintainer
- LOW no test for the LockTimeout path. NOT ADDED (cost vs value); noted.
- Pre-existing nit: _saved_gap/_gap_of treat empty profiles as all profiles (reachable only from a hand-edited row). NOT TOUCHED (out of scope).
