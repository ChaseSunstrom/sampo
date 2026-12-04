**Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces).

I had no shell, so I could not run `test_mapmerge`, `test_gitattributes_union` or `test_lane_train`. Every finding below is a hand trace of the code.

## lens: intent / adversary / edge

- MEDIUM — plugin/lib/sampo/mapmerge.py:219-236 — A line both sides moved to different places comes out twice, exit 0, and `_added` only dedupes within one gap. Input: base `[a,B,c,d,e]`, trunk `[a,c,d,e,B]`, lane `[a,c,d,B,e]` gives `[a,c,d,B,e,B]` with 0 conflicts. Trace: the diff3 walk yields a lane-only region `[B]` before `e`, then a trunk-only region `[B]` at the end, and both are taken. The same happens when both sides add one new module line at different places. This is the "stale copy beside the moved line" class the task exists to stop. — Fix: after the walk, track exact keyed lines that came from adds. Drop the second identical copy, and count a conflict if the text differs. — CONFIRMED (by code path)
- MEDIUM — plugin/lib/sampo/mapmerge.py:141 — The `x not in region_ours` filter drops any keyless line the lane adds that also appears anywhere in trunk's region, such as a code fence. Input: base `[h,m1,t]`, trunk `[h,"```",x,"```",m1',t]`, lane `[h,m1,"```",n,"```",t]`. The result is `[h,"```",x,"```",m1',n,t]`, so the lane's two fences are lost silently. Map lines are keyed, so only keyless lines are hit. — Fix: apply the filter only when `_key(x)` is not None, or only to lines in `ao`. — CONFIRMED (by code path)
- LOW — plugin/lib/sampo/mapmerge.py:154-172 — Inside a region both sides changed, `_resolve` emits lines in base order, so trunk's reorder of the changed lines is undone with no conflict. Input: base `[a,x,b]`, trunk `[a,b,x]`, lane `[a,x',b]` gives `[a,x',b]`. difflib treats `b` as the moved line, so trunk is seen as having kept `x` in place. — Fix: document it, or conflict when trunk's fate order differs from base order. — CONFIRMED (by code path)
- LOW — plugin/lib/sampo/train.py:1214 and plugin/lib/sampo/lanes.py:3439 — `ensure()` runs only in the train, and its return value is ignored. Other merge sites in this repo (`sampo lane merge` at lanes.py:3439, louhi.py:3683, release.py:437, pr.py:73) run with `merge=sampo-map` but no driver until a train has run. Git then does a plain text merge, so adjacent MASTER.md adds conflict where `merge=union` used to take both. — Fix: call `ensure` from a shared git helper, or log when it returns False and the driver is absent. — PLAUSIBLE

## Git driver call
No corruption path found. `main` computes the full text before opening `%A` for writing, and any exception exits 2 with `%A` untouched. `shlex.quote` covers paths with spaces. CRLF and non-UTF-8 content survive (`newline=""`, `surrogateescape`), and only conflict markers are written with plain `\n`. A stale driver path makes python exit 2, which git reports as a conflict.

## maintainer
- LOW — plugin/tests/test_lane_train.py:992-1000 — The `PrivateTerm` hold-order edit (T-5465) is unrelated to T-5472 and no step names it. — Fix: split it out. — CONFIRMED
- LOW — plugin/tests/test_mapmerge.py — Nothing tests the exit-2 path, CRLF, or a line both sides moved. — Fix: add the first two with the duplicate case from the first finding. — CONFIRMED

## Acceptance criteria
- Trunk repointed a line and the lane added beside it keeps trunk's line once plus the new line: **met by trace**. `test_a_line_the_lane_left_at_its_base_takes_trunks_change` follows the `_resolve` path to the expected output. I did not run it.
- `merge=sampo-map` on MASTER.md and docs/map, CHANGELOG still union, and the train configures the driver before it merges: **met by reading**. `.gitattributes` and `train.py:1214` do this, before `scratch_tree`. I did not run the tests.

## Implicit decisions
- Trunk is "ours" and the lane is "theirs", so trunk's lines come first.
- The module key is `- \`name\`` at the start of a line only; indented bullets count as keyless.
- Markers are always diff3 style.
- `keep_both` keeps a duplicate key in the file and counts it as a conflict.
- The driver path is `__file__` at the time of the call.

## Not checked
Performance of word-level merging on very long lines, and `%` characters in the install path.

Dismissed pre-audit items: the "secret" in mapmerge.py is the `_TOKEN` regex, and CHANGELOG.md stays union so the driver never reads it.

**Noticed:** none
