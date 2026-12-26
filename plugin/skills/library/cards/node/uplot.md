---
name: uplot
title: uPlot
area: node
tags: [javascript, charts, time-series, canvas, visualization, performance]
detect: [dep:uplot]
related: [vitest, typescript-generics, vite, web-performance]
---
uPlot: a small, fast canvas charting library for time-series and large numeric data, with a columnar data format.

## Verify
- `npx tsc --noEmit`: the options and data types match the installed uplot version.
- `npx vitest run -t chart`: chart creation and data updates run in a DOM test environment.
- `git grep -nE "new uPlot\(" -- '*.ts' '*.tsx' '*.js'`: every chart created has a matching `destroy()` call on unmount.

## Test first
Check that setting data and destroying the chart does not throw in a DOM environment.
```ts
// @vitest-environment jsdom
import { it, expect } from "vitest";
import uPlot from "uplot";

it("creates, updates and destroys a chart", () => {
  const el = document.createElement("div");
  document.body.appendChild(el);
  const opts = { width: 400, height: 200, series: [{}, { label: "v" }] };
  const plot = new uPlot(opts as uPlot.Options, [[1, 2, 3], [4, 5, 6]], el);
  plot.setData([[1, 2, 3, 4], [4, 5, 6, 7]]);
  expect(() => plot.destroy()).not.toThrow();
});
```
Canvas drawing is not verified in jsdom; this test covers the API calls only.

## Do
- Pass data as columns: `[xs, ys1, ys2]`, each an array of numbers, with `xs` sorted ascending.
- Give the chart an explicit `width` and `height`, or size it from the container and handle resize.
- Call `plot.setData(data)` to update, instead of destroying and recreating.
- Call `plot.destroy()` on unmount to remove listeners and the canvas.
- Use `uPlot.sync` to link the cursor of several charts on one page.
- Import it on the client only in server-rendered apps; it reads `window` and `document`.

## Avoid
- Unsorted x values: lines zig-zag and the axis scale is wrong.
- Rows of objects instead of columns: uPlot expects arrays per series.
- `null` gaps read as zero; use `null` on purpose, and set `spanGaps` if you want lines across them.
- Recreating the chart on every data tick: it re-allocates everything. Use `setData`.
- Forgetting `destroy()`, which leaks resize and cursor listeners across route changes.
- Sizing by CSS alone with no resize handler: the canvas keeps its old pixel size.
- Passing time as a `Date` object: uPlot wants seconds (or ms) as numbers.

## Review
- [ ] Data is columnar with ascending x values.
- [ ] Size is set and updates on resize.
- [ ] Updates go through `setData`.
- [ ] Every created chart is destroyed on unmount.
- [ ] Client-only import in SSR apps.
- [ ] Gaps (`null`) are intended and rendered as intended.
