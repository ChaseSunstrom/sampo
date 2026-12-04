# Model-matched T-5498 before/after: Sonnet builder lanes before vs after 2026-11-22 03:01Z (T-7520, T-8280)

Source: `sampo cost --per-lane --json --days 400` (1,172 builder lanes with a builder record, landed 2026-11-03 to 2026-11-30; saved as perlane.json), cut at T-5498's landing, 2026-11-22 03:01:59Z. Task type and tier read from each task's frontmatter (1,062 of 1,172 found). Script: mix.py, t7520.py in the same folder.

Model-matched = lanes whose builder ran only Sonnet (`claude-sonnet-5-5`). Mixed and Haiku lanes are excluded.

## The 20-vs-20 window (the headline in T-7520)

| window | n | turns median | cache_read median |
|---|---|---|---|
| before: latest 20 Sonnet-only lanes | 20 | 77 | 3.56M |
| after: earliest 20 Sonnet-only lanes | 20 | 38 | 1.44M |

Mixed-class variant (any lane using Sonnet): before 77 -> after 38 turns, cache_read 3.93M -> 1.44M. All-class 20 vs 20: turns 77 -> 66, cache_read 3.93M -> 3.55M.

The 20-vs-20 drop is not a clean effect. The windows take the nearest lanes on each side of the cut, so the two windows hold different task types. Before: 16 of 20 are FEATURE, 17 of 20 are M. After: 9 FEATURE, 5 PERFORMANCE.

## Stratified by task type and tier (all Sonnet-only builder lanes)

| stratum | n before -> after | turns median before -> after | cache_read median before -> after |
|---|---|---|---|
| FEATURE M | 205 -> 43 | 62 -> 46 | 3.01M -> 2.08M |
| PERFORMANCE M | 35 -> 33 | 66 -> 90 | 3.61M -> 5.19M |
| FIX M | 115 -> 19 | 73 -> 100 | 3.83M -> 5.83M |
| FIX S | 93 -> 43 | 31 -> 28 | 1.05M -> 0.94M |
| FEATURE S | 28 -> 10 | 30 -> 40 | 0.97M -> 1.77M |
| all types (unstratified) | 619 -> 183 | 49 -> 60 | - |

Only FEATURE M goes down. The other strata go flat or up. The unstratified medians rise (49 -> 60 turns). The shift in the mix is the main reason: after the cut, Sonnet builders get fewer FEATURE tasks and more PERFORMANCE and FIX.

## Discrepancy with the brief

The brief says "Sonnet-only n=8 after". This data has 183 Sonnet-only builder lanes after the cut (388 builder lanes after the cut in total). The brief's figure probably comes from a narrower filter or window. The 8 is not reproduced here.

## Reading

- The model-matched before/after does not show a clean improvement from the change on 2026-11-22. FEATURE M turns fall about 26%, the rest rise, and the total median rises.
- Any routing decision needs a tier- and type-matched comparison with a fixed window, not the nearest 20 on each side. Even then the per-lane record counts turns and cache-read for the whole lane, not per Sonnet builder run.
- No Claude runs were made. This is read-only on existing records.
