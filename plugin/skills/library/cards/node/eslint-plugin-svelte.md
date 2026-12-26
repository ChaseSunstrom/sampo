---
name: eslint-plugin-svelte
title: eslint-plugin-svelte (npm)
area: node
tags: [node, eslint, svelte, linting, flat-config]
detect: [dep:eslint-plugin-svelte]
related: [eslint, typescript-eslint, svelte]
---
eslint-plugin-svelte: ESLint rules for Svelte components, with flat-config presets for recommended and accessibility checks.

## Verify
- `npm ls eslint-plugin-svelte`: the version the project resolves, and that it matches the ESLint major in use.
- `npm run lint`: the lint script runs over the .svelte files without configuration errors.
- `node -e "console.log(Object.keys(require('eslint-plugin-svelte').configs))"`: lists the presets the installed version provides (CommonJS install only).

## Test first
Lint one deliberately broken component and check the rule fires, so a config that skips .svelte files fails.
```js
import { Linter } from "eslint";
import svelteParser from "svelte-eslint-parser";
import svelte from "eslint-plugin-svelte";

test("flags a missing key in an each block", async () => {
  const linter = new Linter({ configType: "flat" });
  const config = [...svelte.configs["flat/recommended"]];
  const messages = linter.verify("<script></script>{#each items as item}{item}{/each}", config, "A.svelte");
  expect(messages.some((m) => m.ruleId === "svelte/require-each-key")).toBe(true);
});
```
The code is a sketch; match the parser and preset names to the installed version.

## Do
- Use the flat config presets (`flat/recommended`) with the flat config format of the ESLint version in use.
- Add the Svelte parser through the preset, and set the TypeScript parser in `<script lang="ts">` blocks.
- Enable the accessibility rules for components that ship to users, not only the recommended set.
- Run the linter with the same config in editor and CI so results agree.
- Fix rules in code rather than disabling them per line; a disable comment needs a reason.
- Keep the plugin version aligned with the Svelte version it checks.

## Avoid
- Using the legacy eslintrc format with a flat-config ESLint: the config is ignored or errors. Match the format.
- Missing the svelte parser: `.svelte` files then fail to parse and the rules never run. Use the preset.
- Disabling `svelte/valid-compile` to silence a real compile error: the component then fails at build. Fix the error.
- Turning off `require-each-key` globally: keyless lists reorder wrongly on update. Key the list.
- Linting generated code in the output folder: the noise hides real findings. Ignore the build folder.
- Trusting a green lint as proof the component works: the rules check patterns, not behaviour. Keep the tests.

## Review
- [ ] The flat config format matches the ESLint version.
- [ ] Svelte and TypeScript blocks are both parsed.
- [ ] Accessibility rules run on shipped components.
- [ ] Disable comments carry a reason.
