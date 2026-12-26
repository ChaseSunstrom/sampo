# Other agents, MCP and the desktop app

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="../site/assets/diagrams/architecture-dark.svg">
  <img src="../site/assets/diagrams/architecture-light.svg" width="880" alt="How the pieces fit: Claude Code, other agents, Smith and headless runs call Sampo's hooks and the sampo CLI, which keep state on disk; the pane, the status line, Sampo Desktop and MCP clients read its JSON">
</picture></p>

## Codex, Gemini CLI and opencode

`sampo agents install codex|gemini|opencode` gives the agent Sampo's Ward, the context for each turn, the MCP server, a
short rules block and every skill and command in its own form. `sampo agents list` shows what is wired;
`sampo agents uninstall X` takes out exactly what was added.

- **Check it once.** The adapters follow each tool's documented hook format and are tested on recorded payloads, not on
  the live CLIs. See that a refused command is refused there before you rely on the Ward.
- Codex and Gemini CLI also get drive mode and the done gate. opencode has no hook for it.
- opencode must be 1.4.0 or newer. opencode 2 works too.
- Codex runs a new or changed hook only once you trust it: open `/hooks` in Codex after an install.
- Only Claude Code has the `sampo ask` prompt.
- The files that load the hooks (`~/.codex/hooks.json`, `~/.gemini/settings.json`, `opencode.json` and their project
  copies) are protected: an agent that edits them needs your yes. A config with comments is left alone, with a note.

## MCP

`sampo mcp` serves the project, read-only, to any MCP client: its state and next action, briefs, recall, the stack
library, the code tools (`outline`, `sym`, `impact`, `why`), `find`, `triggers`, `proof` and the calling cards.

- In Claude Code the plugin registers it, with no step from you.
- `sampo mcp register claude` prints the line that adds it by hand; `sampo mcp register desktop` prints the block for
  Claude Desktop.
- Paths must stay inside the project, each call has a time limit and everything sent is redacted. A sensitive project
  serves nothing.
- `sampo mcp new NAME --wrap 'CMD'` writes a small MCP server for any CLI, with its test. It refuses to wrap a destructive
  command or a shell.

## Taking knowledge out

- `sampo recall --export-rules` writes lessons to `.claude/rules/foreman-lessons/`, scoped to the files they are about, so
  Claude Code loads them even without Sampo.
- `sampo decide --export-adr DIR` writes one ADR file per decision.

## Sampo Desktop

[The desktop app](https://github.com/ChaseSunstrom/foreman-desktop) shows every project, session and device in one window.
`install.sh --desktop` installs its newest release.

- It starts, watches, messages and stops sessions of Claude Code, Codex, Gemini CLI and opencode.
- It opens every Claude Code session on every device (terminal, Remote Control, headless) and can continue it: the conversation
  with its images, the subagents with their transcripts, and the scratchpad's files and pictures.
- Each project has a dashboard with Start, Drop, Approve, capture, drive and autonomy.
- It has a Remote control page, a Ctrl+K palette, and pages for agents and devices that suggest your tailnet's machines.
- Its live views come from `sampo projects --follow`, `sampo ui --follow`, `sampo session list --follow` and
  `sampo session tail --follow`.
- It talks to no server: it runs `sampo … --json` here, and on your other devices over ssh.
