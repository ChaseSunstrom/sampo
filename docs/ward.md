# The Ward

The Ward is the hook that reads every Bash command and file edit before it runs, including the commands Sampo stores and
runs later. If it crashes or times out, the call is blocked.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="../site/assets/diagrams/guard-dark.svg">
  <img src="../site/assets/diagrams/guard-light.svg" width="880" alt="Every command passes the Ward first: tests, builds and in-scope edits run; commands that would discard uncommitted work are snapshotted first; dangerous ones are refused with how to grant them">
</picture></p>

## What a refusal means

| Kind of block | Who can lift it |
|---|---|
| A destructive category (deletes, git, secrets, system, publish) | a grant on one task: `sampo task set ID --allow KIND`; it holds for every session on that task until `sampo task set ID --disallow KIND` |
| Sampo's own code, a remote session, a plugin or MCP server | only your yes, in Claude Code's own prompt |
| Sampo's state, authorizing itself, a builder outside its worktree (`confine`) | nobody |
| An edit with no task (`brief`) | start a task: `sampo task new … --focus` |

`--disallow` counts from the next guarded call, in running sessions too. A command that already passed its check is not stopped.

A request found in an old transcript is worked only after you say that it is yours. Scheduling (`crontab`, `at`,
`systemd-run`, `sampo night --install`) counts as system work.

## What it does besides refusing

- **Snapshots.** Uncommitted work is saved before `git reset --hard`, `checkout -- .`, `clean -f` and the like.
  `sampo snapshots` lists them; `sampo oops` shows the newest and `sampo oops --apply` restores it.
- **Install checks.** A package one edit from a popular name, or published in the last 14 days, gets a note
  (`sampo deps check "<cmd>"`). A command copied from a web page or an MCP result asks before it runs.
- **Risk budget.** Destructive blocks, failed closes and reverts spend points. Past the daily cap, autonomy steps down a
  notch until tomorrow. `sampo risk` shows it; only you move the cap. A blocked command that the same session then passes
  in a safe form costs nothing.

## Settings only you can change

You type these yourself. The Ward refuses each of them from Claude.

| You want | You type |
|---|---|
| Let Claude edit the Ward and Claude Code's settings | `/fm-trust on`; it stays on until `/fm-trust off` |
| Stop the risk budget, everywhere or here | `/fm-risk off` or `/fm-risk off here`; `/fm-risk on` (or `on here`) turns it on again |
| Only the Ward and the evidence gate in this repo | `! sampo posture lite` (`sampo posture full` brings the rest back) |
| No dialog for commands that only read, outside bypass mode | `! sampo approve-reads on`; `sampo approve-reads off` ends it |

- **Standing yes for Sampo's own code.** Say "don't ask to edit Sampo". One prompt (`sampo ask ID core --standing`) covers
  its code, rules and evals for later tasks, until `sampo standing off`. The Ward's file, Claude Code's settings and
  Sampo's state still ask each time.
- **Read-only answers.** `approve-reads` answers for a command only when every part is a plain reader (`ls`, `cat`,
  `grep`, `git status`, `find` without `-exec` or `-delete`), with no redirect except to `/dev/null` and no `$`.
- **A typed line has to come from you.** `/fm-risk` and `/fm-trust off` also work where the mod isn't loaded, such as on a
  phone. A program's prompt, a scheduled prompt or a subagent's is refused, and so is a line that arrives while a tool is
  typing into a terminal, or within 15 minutes after (2 hours for one left running). `/fm-trust on` works only in the
  terminal. `sampo risk`, the band and `sampo doctor` say who set it and when.

## Sensitive repos

Tell Claude "this repo is sensitive" (`sampo sensitive on`) for client code or anything with production credentials. Its
content then stays on this machine, and Sampo writes this to the repo's `.claude/settings.local.json`, outside commits:

```json
{ "permissions": { "defaultMode": "default" } }
```

`"acceptEdits"` works there too. Claude Code ignores `auto` and `bypassPermissions` in project settings.
`sampo sensitive suggest` lists what hints that a repo needs this and changes nothing; `sampo sensitive off` undoes it.

To turn bypass mode off everywhere, set `defaultMode` to `"auto"` (or delete it) in `~/.claude/settings.json`. The
original is in `~/.claude/sampo/backups/`.
