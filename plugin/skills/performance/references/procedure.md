# Sampo: performance, the full procedure

Paths in this file are relative to the skill folder.

SKILL.md is the stub for this skill and names this file; its six steps are in the stub, and the detail is here.

## 1. Baseline

Run the workload several times and record the numbers with their noise band. The method is in `../../playbooks/references/perf/benchmark-statistics.md`. Save the command in the brief: `sampo task evidence ID --step 1 --run "<benchmark>"`.

## 2. Find where the time goes

Before guessing, profile: `../../playbooks/references/perf/profiling.md` (the biggest frame first). The stack's own profiler and the special cases are listed in `../../playbooks/references/perf/INDEX.md`: database queries, regex backtracking, mobile startup, frame budget, latency-critical paths.

## Web performance checklist

Run after step 2, on the page's source (SRC) and its built output (DIST). Thresholds are web.dev's, measured at the 75th percentile: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less. A grep hit is a lead to read, not a verdict. Playbooks: `../../playbooks/references/perf/profiling.md` and `../../playbooks/references/perf/benchmark-loop.md`.

- The first-view image is not lazy-loaded, and it gets `fetchpriority="high"` (LCP). Check: `grep -rn 'loading="lazy"' SRC` lists no image above the fold.
- Every `<img>` has `width` and `height`, so the layout does not shift (CLS). Check: `grep -rn '<img' SRC | grep -v 'width='` prints nothing.
- Each `@font-face` sets `font-display` (LCP, CLS). Check: `grep -c '@font-face' FILE` equals `grep -c 'font-display' FILE` for each stylesheet.
- No synchronous `<script src>` in the head, unless it is a `defer` or `async` one. Check: `grep -rn '<script src' SRC | grep -v 'defer\|async\|type="module"'` lists only the scripts you mean to block.
- Animations change `transform` and `opacity` only, never layout properties (CLS). Check: `grep -rnE 'transition:[^;]*(width|height|top|left|margin)' SRC` prints nothing.
- Scroll and touch listeners are passive (INP). Check: `grep -rn "addEventListener('\(scroll\|touchstart\|wheel\)'" SRC | grep -v passive` prints nothing.
- The built JS stays under the budget the repo records, measured on the built output. Check: `wc -c DIST/*.js` against that number.
- The page meets LCP, INP and CLS in a lab run, when Lighthouse is a dev dependency. Check: `grep -q '"lighthouse"' package.json && npx lighthouse URL --only-categories=performance --quiet`, and read the three metrics.

## 3. One change, one measurement

`../../playbooks/references/perf/benchmark-loop.md`. Keep the change if the gain is outside the noise band; revert it if not. Never bundle two changes.

## 4. Know the code you touch

`sampo graph blast PATH` for what depends on it, `sampo sym PATH:NAME` for its callers. A faster path that fails an existing test is a regression, not a win.

## 5. Record the result

The before and after numbers, from the same command on the same machine, as evidence; then `sampo check --affected --evidence ID`.

## 6. Stop at the target

The criterion names the metric and the target. Further gains are a new task: `sampo capture --source discovered`.
