---
name: vscode-language-client
title: vscode-languageclient (npm)
area: node
tags: [node, vscode, lsp, language-server, extension]
detect: [dep:vscode-languageclient]
related: [vscode-extension, typescript]
---
vscode-languageclient: the client library a VS Code extension uses to start a Language Server Protocol server and talk to it.

## Verify
- `npm ls vscode-languageclient`: the version the project resolves, and that it matches the VS Code engine the extension declares.
- `npm run compile`: the TypeScript build succeeds with the client imported.
- Open a file of the language in the Extension Development Host and confirm the server log shows an initialize request.

## Test first
Build the server options and check the command and arguments the client will spawn, so a wrong path fails before VS Code runs.
```ts
import { test, expect } from "vitest";
import { serverOptions } from "../src/server";

test("server is started with the bundled binary", () => {
  const opts = serverOptions("/ext/root");
  expect(opts.command).toContain("language-server");
});
```
The helper is the project's own; it returns the ServerOptions it passes to the client.

## Do
- Create one `LanguageClient` per extension activation and start it with `client.start()`.
- Pass the server as a `ServerOptions` value with an explicit command and arguments, not a shell string.
- Declare the document selector for the languages the server handles, in `LanguageClientOptions`.
- Dispose the client in the extension's deactivate function, so the server process ends with the extension.
- Log server traces to the output channel while developing, and turn that off for release builds.
- Match the library's major version to the VS Code engine version in `package.json`.

## Avoid
- Starting the client on every activation event: each start spawns a new server. Guard with a single instance.
- Building the server command from user settings without validation: a setting can point at any binary. Check the path.
- Forgetting to dispose: the server keeps running after the extension stops. Return the dispose handle.
- Mixing the library major version with an old VS Code engine: the client fails to start with no obvious error. Align them.
- Using a shell string for the server command: quoting breaks on paths with spaces. Pass command and args separately.
- Leaving trace logging on in release: it writes every message to the output panel and slows the editor. Turn it off.

## Review
- [ ] One client is created per activation and disposed on deactivate.
- [ ] Server commands are passed as command and args.
- [ ] Document selectors name the handled languages.
- [ ] The library version matches the engine.
