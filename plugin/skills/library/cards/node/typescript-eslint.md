---
name: typescript-eslint
title: typescript-eslint
area: node
tags: [typescript, eslint, linting, flat-config, type-aware, static-analysis]
detect: [dep:typescript-eslint]
related: [eslint, typescript-advanced-types, tsconfig, prettier]
---
typescript-eslint: the ESLint parser and rules for TypeScript, with flat config presets and type-aware rules that need a project.

## Verify
- `npx eslint . --max-warnings=0`: the whole repo lints with no warnings.
- `npx tsc --noEmit`: the type-aware rules and the compiler agree on the project.
- `git grep -nE "eslint-disable" -- '*.ts' '*.tsx'`: each disable comment names a rule and a reason.

## Test first
Check the config catches an obvious problem, so a broken config fails loudly.
```ts
// eslint.config.ts
import tseslint from "typescript-eslint";

export default tseslint.config(
  tseslint.configs.recommendedTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
);
```
Add a fixture file with an unawaited promise and run `npx eslint fixtures/` to see it flagged. Delete the fixture after.

## Do
- Use the flat config (`eslint.config.*`) with `tseslint.config(...)`.
- Start from `recommended`, then move to `recommendedTypeChecked` once `projectService` is set.
- Set `parserOptions.projectService: true` and `tsconfigRootDir` for type-aware rules.
- Enable `no-floating-promises` and `no-misused-promises`: they catch most async bugs.
- Keep `stylistic` rules in a separate block so formatting disputes do not hide real findings.
- Scope the config to the folders that need it with `files` and `ignores`.

## Avoid
- Setting `parser` but not `projectService` or `project` for type-aware rules: they error or silently skip.
- Turning off `no-explicit-any` for the whole repo; disable it on the line that needs it.
- Using `.eslintrc` for a new project: the legacy format is gone from current ESLint.
- Blanket `/* eslint-disable */` at the top of a file: name the rule and the line.
- Running type-aware lint without a `tsconfig` that includes the files: the rule has no types to check.
- Treating `--fix` output as reviewed: it changes code the rule chose, so read it.
- Letting `typescript-eslint` and the formatter fight over style; keep formatting to one tool.

## Review
- [ ] Config uses flat config with `tseslint.config`.
- [ ] Type-aware rules have `projectService` and `tsconfigRootDir` set.
- [ ] `no-floating-promises` is on.
- [ ] Every disable comment names one rule and says why.
- [ ] `--max-warnings=0` runs in CI.
- [ ] The config is tested with a fixture that must fail.
