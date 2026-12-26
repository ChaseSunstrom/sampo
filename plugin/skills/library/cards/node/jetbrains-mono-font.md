---
name: jetbrains-mono-font
title: JetBrains Mono variable font (npm)
area: node
tags: [node, fonts, typography, monospace, fontsource]
detect: [dep:@fontsource-variable/jetbrains-mono]
related: [tailwind, vite]
---
@fontsource-variable/jetbrains-mono: the JetBrains Mono monospace font as a self-hosted variable font, bundled with the app instead of loaded from a CDN.

## Verify
- `npm ls @fontsource-variable/jetbrains-mono`: the version the project resolves.
- `npm run build`: the build emits the font files and the stylesheet without errors.
- In the browser devtools, the Network panel shows the woff2 served from the app's own origin, not a third-party host.

## Test first
Import the font stylesheet in a test and check the family name the CSS declares, so a wrong package path fails.
```js
import { test, expect } from "vitest";
import fs from "node:fs";

test("font stylesheet declares the variable family", () => {
  const css = fs.readFileSync("node_modules/@fontsource-variable/jetbrains-mono/index.css", "utf8");
  expect(css).toMatch(/font-family:\s*'JetBrains Mono Variable'/);
});
```

## Do
- Import the stylesheet once at the app entry point, not in each component.
- Import only the subsets you need (latin for most English-language UIs) to keep the download small.
- Set a fallback stack after the family name, such as `ui-monospace, monospace`.
- Use the variable weight axis with `font-weight` values rather than loading one file per weight.
- Serve the files from the app origin so the page makes no third-party request.
- Check the font loads before layout matters for large code views, using `font-display: swap` or the default.

## Avoid
- Importing every subset and every weight: the build ships megabytes the page never uses. Pick the subsets you need.
- Hard-coding the font's file path instead of the package import: a version change moves the file. Import the package.
- Loading the font from a CDN in addition to the package: the page then makes a third-party request and loads it twice.
- Omitting the monospace fallback: a missing font shifts code columns. Declare a fallback.
- Expecting ligatures in every browser setting: they depend on the font feature settings. Test in the target browsers.
- Assuming the family name matches the package name: it is the CSS family the stylesheet declares. Read it from the file.

## Review
- [ ] The stylesheet is imported once.
- [ ] Only the needed subsets are imported.
- [ ] A monospace fallback is declared.
- [ ] No third-party font request remains.
