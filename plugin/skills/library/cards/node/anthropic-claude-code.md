---
name: anthropic-claude-code
title: Claude Code CLI (npm)
area: node
tags: [node, npm, claude-code, cli, anthropic]
detect: [dep:@anthropic-ai/claude-code]
related: [anthropic-sdk, npm-publishing]
---
@anthropic-ai/claude-code: the Claude Code command-line agent published on npm; run interactively, or headless with the print flag.

## Verify
- `npm ls @anthropic-ai/claude-code`: the version the project resolves, to match its lockfile.
- `claude --version`: the installed CLI, after the package is on the PATH.
- `claude -p "reply with OK"`: a headless run that confirms the CLI can reach its service (needs a valid login in the environment).

## Test first
Check the installed version matches the pin in the lockfile, so a drifted global install fails the test.
```js
import { execSync } from "node:child_process";
import { test, expect } from "vitest";

test("CLI version matches the lockfile pin", () => {
  const out = execSync("claude --version", { encoding: "utf8" });
  expect(out).toMatch(/\d+\.\d+\.\d+/);
});
```
The pin comparison belongs in the project's test; this shows the shape.

## Do
- Pin the package version in the lockfile and install with `npm ci` in CI.
- Use headless print mode for scripted runs, and pass the prompt through stdin or a quoted argument.
- Set the working directory explicitly before a headless run, since the CLI reads project settings from it.
- Keep API keys and tokens in the environment or the OS keychain, never in a committed file.
- Review the permission mode before automation runs unattended; allow only the tools the job needs.
- Capture the output format you parse (text or JSON) with an explicit flag, not by default.

## Avoid
- A global install that differs from the lockfile: the scripts then run a different CLI from the one tested. Pin and check.
- Running headless in a directory you have not checked: the CLI acts on whatever files it can reach. Set the directory.
- Committing credentials into project settings files: they end up in the repository history. Keep them out.
- Parsing the default text output for automation: its wording changes between versions. Use the structured output mode.
- Granting broad tool permissions for a scripted job: a bad prompt then edits or deletes files. Allow the minimum.
- Assuming the CLI and the SDK share settings: they read different configuration. Check each.

## Review
- [ ] The version is pinned and checked.
- [ ] Headless runs set their working directory.
- [ ] Secrets stay out of committed files.
- [ ] Automation uses structured output and minimal permissions.
