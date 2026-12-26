# Sampo inside Claude Code

The `sampo-ui` mod draws Sampo's state in Claude Code. It only shows `sampo ui --json` and runs `sampo` when you press a
key; the rules and gates stay in Sampo.

<p align="center"><img src="assets/screens/claude-code.png" width="960" alt="Claude Code with the sampo-ui mod, mid-task: the chat as a tree of compact rows, the pane beside it on its board page with ten panels in two columns, a live tree of this session's calls, and the status line"></p>
<p align="center"><sub>The pane is on its second page, the board, as it was on 8 November 2026 (Sampo 1.2.51), before the map page came.</sub></p>

## The band above the prompt

- The task: type, id, title, its stage on a small rail and a step bar. Beside it, how long you've been on it and what
  that kind of task usually takes.
- What waits on you, the queue's counts, and background shells that Claude is waiting for.
- While work runs, one live tree: this session, a branch per subagent, each call with its time.
- `[f]` opens the pane and `[n]` goes on with the next task.

## The chat

- Every row is one quiet line: a mark, a label, its subject and the facts. `ctrl+o` opens it whole. A failing command
  shows its failing lines first.
- Each turn is one tree. Its last line says what the turn did: tools, edits, the step it proved.
- A Sampo permission prompt has a note under it that says what a yes grants.

## When a lead session gets stuck in a worktree

A shell can keep its working directory after a command finishes. If the lead started in the main checkout and
changed into a nested worktree, the guard applies the worktree’s limits there. A project task may stay visible
even though planning or blocking it requires the main checkout.

Run `pwd` to check the folder. In the lead session, run the `cd` command from the guard hint **on its own**,
then run `pwd` separately and check `sampo`. No special chat reply is required. A note in a task’s log leaves
its status unchanged. Check the status before repeating a blocked command.

The Stop hook can give a verified visitor one reminder while preserving pending job notifications. Builders
should stay in their own worktrees. For a quick inspection from the main checkout, use `git -C path/to/lane status`
or a subshell such as `(cd path/to/lane && make test)`.

## The pane

`/fm` opens it beside the chat. It has three pages. `p` turns to the next one, and the pane opens again on the page where
you left it.

1. **The map** opens first. The task in focus is in the middle, with a station round it for each part of Sampo: the board's
   panels, plus YOU (what waits for you), SPEND (today's cost against the day's cap) and LOOP (the rounds of
   `sampo loop`). Under it is what moves now. `g` picks the next station and shows its facts.
2. **The board** draws the same parts as pictures: ten panels in a grid that fits the dock.
3. **The details** hold every section as text and charts: the brief in focus, lanes, merges, this session's calls,
   subagents, checks, the queue, history, sessions, and today's closes beside four gauges (context, spend, hooks, gates).
   `b` steps back in time and `l` returns to now.

When something needs you, one line at the top says so on the map and the board. For a plan, `a` approves it and `s` shows it.

The board's panels:

| Panel | Shows |
|---|---|
| Lanes | each lane, the files it holds and its steps; a file two lanes hold is lit in both |
| Merge train | lanes waiting, the gate, what landed |
| CPU | cores by kind of work, against the goal |
| The loop | your words, the brief they became, its criteria and steps |
| Library | cards and moons kept |
| Models | which caller used which model in the last five minutes |
| Sampo | the newest commands and the queue |
| State | the state folder and the latest decision |
| Sessions | every live session on this machine, its context and task |
| Tests | a tile per test module: cached, running, failing or idle |

Keys on every page, while the pane has the focus (`ctrl+x tab`): `p` next page, `n` next task, `d` drive on or off, `u` full
auto or standard, `m` mute, `r` refresh.

## The status line

A session line (model, folder, branch, context, rate limits, cost) and a Sampo line (task, stage, steps, audits, queue,
autonomy, Ward). While the band is up, the Sampo line stays away, so nothing is said twice.

- `"statusline_layout": "stack"` in the install manifest brings back your own line and claude-hud above it. `NO_COLOR`
  drops the colour.
- In tmux, `set -g status-right '#(cd #{pane_current_path} && sampo state --line)'` shows the same task in the status bar.

## Settings of the mod

| Setting | What it does |
|---|---|
| `look` | the Board look (default) or `forge` |
| `palette` | `cb` for a colour-blind-safe pair, `riso` for print inks |
| `motion` | `full`, `reduced` or `off` |
| `chat` | `full` brings back the long rows |
| `mascot` | the Sampo crest, Claude in one of four colours, or off |
| `freshAt`, `freshTokens` | when a closed task compacts the chat: a percent of context, or a token count; 0 turns it off |

At 85% of context Sampo saves the task's place once, so a `/compact` resumes at the exact step.
