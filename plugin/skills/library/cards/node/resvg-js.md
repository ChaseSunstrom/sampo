---
name: resvg-js
title: resvg-js (npm)
area: node
tags: [node, svg, rendering, png, resvg]
detect: [dep:@resvg/resvg-js]
related: [sharp, puppeteer]
---
@resvg/resvg-js: Node bindings for resvg, a Rust SVG renderer, used to turn SVG markup into PNG images on the server without a browser.

## Verify
- `npm ls @resvg/resvg-js`: the version the project resolves, and that its native binary matches the platform.
- `node -e "require('@resvg/resvg-js')"`: confirms the native module loads on this machine.
- `npm test`: the rendering tests pass and compare the output size or a checksum.

## Test first
Render a small SVG and check the PNG signature, so a failed native load or a wrong encoder call fails the test.
```js
import { test, expect } from "vitest";
import { Resvg } from "@resvg/resvg-js";

test("renders a PNG", () => {
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><rect width="10" height="10" fill="red"/></svg>';
  const png = new Resvg(svg).render().asPng();
  expect(Buffer.from(png.subarray(0, 4)).toString("hex")).toBe("89504e47");
});
```

## Do
- Create one `Resvg` instance per render and pass the options (size, fonts) to its constructor.
- Use `fitTo` to set the output width or height instead of editing the SVG.
- Load fonts explicitly through the options when the SVG uses text, so the output does not depend on system fonts.
- Render at the size you ship; a large render costs memory and time.
- Validate the SVG source before rendering when it comes from users.
- Free large results by letting them go out of scope rather than holding many in memory.

## Avoid
- Rendering untrusted SVG without a size limit: a huge or deeply nested file uses lots of memory. Cap the input size.
- Relying on system fonts in production: the server may lack them and the text changes. Pass the font files.
- Expecting a browser's full CSS support: resvg supports a subset. Test the styles you use.
- Installing with a lockfile from a different platform: the native binary is per platform, so the module fails to load. Install on the target.
- Treating the output as byte-identical across versions: the encoder changes. Compare sizes or decoded pixels.
- Ignoring render errors: a bad SVG throws, and the caller then sends an empty image. Return a clear error.

## Review
- [ ] Input SVG is size limited.
- [ ] Fonts are passed explicitly.
- [ ] The native module loads on the target platform.
- [ ] Render errors reach the caller.
