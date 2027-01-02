<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="design/sampo/logo/readme-header-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="design/sampo/logo/readme-header-light.svg">
  <img src="design/sampo/logo/readme-header-dark.svg" width="720" alt="Sampo: a steel anvil on a rune-cut stone bound with a riveted band, a many-coloured fire behind it, beside the Sampo wordmark">
</picture></p>

<h1 align="center">Sampo</h1>

<p align="center"><i>formerly Foreman</i></p>

<p class="hero-banner" align="center"><b>Your coding agent, with a smith on the job.</b><br>
Plan work in Git, run tasks in parallel worktrees and review the commands behind each change.<br>
A discipline layer for coding agents including Claude Code, Codex, Gemini CLI, opencode and Sampo’s own <code>smith</code>.</p>

<p align="center">
  <a href="#quick-start"><b>Quick start</b></a> ·
  <a href="https://chasesunstrom.github.io/sampo/#factory"><b>Factory tour</b></a> ·
  <a href="docs/factory.md"><b>Connect a machine</b></a> ·
  <a href="#how-it-works"><b>How it works</b></a> ·
  <a href="docs/README.md"><b>Docs</b></a> ·
  <a href="https://chasesunstrom.github.io/sampo/"><b>Site</b></a>
</p>

<p align="center"><a href="https://github.com/ChaseSunstrom/sampo/actions/workflows/test.yml"><img src="https://github.com/ChaseSunstrom/sampo/actions/workflows/test.yml/badge.svg" alt="tests"></a></p>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="plugin/web/factory/design/shots/served/org-1440-dark.png">
  <img src="plugin/web/factory/design/shots/served/org-1440-light.png" width="960" alt="Factory Overview with six active sessions across three projects, two blocked lanes, a task in focus and an offline machine">
</picture></p>
<p align="center"><sub>Factory Overview · Northwind Labs is a sample team. <a href="plugin/web/factory/design/shots/served/org-390-light.png">Phone view</a> · <a href="docs/factory.md#finding-active-work">Find your work</a></sub></p>

## Quick start

[1.2.52-rc.1](https://github.com/ChaseSunstrom/sampo/releases/tag/v1.2.52-rc.1) is a prerelease. These instructions follow `main`. Check [CI results](https://github.com/ChaseSunstrom/sampo/actions/workflows/test.yml) before unattended use.

**Try it without installing.** Use Git and Python 3.12.7 or newer (except 3.13.0) on Linux, macOS or WSL.

```bash
git clone https://github.com/ChaseSunstrom/sampo.git
cd sampo
./plugin/bin/sampo demo
```

Watch Sampo reproduce a bug, verify the fix and commit it in a temporary repository. The demo cleans up on exit and uses no model API.

**Install** with your current permission mode after [reviewing the installer](INSTALL.md).

```bash
./install.sh --no-bypass
```

Open a fresh terminal and run `sampo doctor`. `fm` still works as an alias. To see active sessions in your browser, [connect the Factory](docs/factory.md#open-the-factory).

Or from inside Claude Code:

```
/plugin marketplace add ChaseSunstrom/sampo
/plugin install sampo@sampo
```

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/quick-start-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/quick-start-light.svg">
  <img src="demo/figures/quick-start-dark.svg" width="880" alt="Quick start: a table of 4 rows (Then, How): Ask for something; Watch it first; See where things stand; Let it run. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Then | How |
|---|---|
| **Ask for something** | `fix the login timeout on slow wifi`, in plain words. That's the whole interface. |
| **Watch it first** | `sampo demo` runs the real `sampo` and Ward hook on a seeded bug in a throwaway repo: no model calls, nothing left behind. |
| **See where things stand** | Bare `sampo` in a project says what's next; `sampo help` answers "can it…?" in plain words; `sampo which NEED` searches past fixes, your tools, MCP servers, binaries, skills and plugins at once, and says which hits need a grant. |
| **Let it run** | Say `FULL AUTO`: it works the whole queue, then finds its own next work. `sampo lane max` sets how many builders run at once. |

</details>

<details>
<summary><b>Templates and new tools</b></summary>

Starting a page, a 3D scene or a `sampo smith` panel? Start from a template that already passes the check that keeps it strict:

```bash runnable
sampo help can scaffold an mcp server   # the commands whose help answers it, or a plain no
sampo new list                                  # the templates: web, scene, panel
sampo new web site                              # site/index.html: tokens, light and dark, no outside hosts
sampo design lint site                          # still clean: no generic-design tells
```

Nothing found for a missing tool or skill? Build it: `sampo new tool NAME` writes `tools/NAME.py` and a `tests/test_NAME.py` that fails until it works; `sampo new skill NAME` writes a project skill in the listing's format.

</details>

<details>
<summary><b>More ways to install, requirements and flags</b></summary>

- **Requirements:** Linux, macOS or WSL (not native Windows), `git`, and Python 3.12.7 or newer (but not 3.13.0, whose argparse drops trailing arguments) as `python3`. Without a fitting Python the installer gets one with Homebrew on macOS or with `uv` elsewhere, no sudo. Claude Code (tested on 2.1.319; the pane needs 2.1.299 or later) is optional: without it the installer puts `sampo` on your PATH and wires Codex, Gemini CLI or opencode if it finds them.

- **From inside Claude Code**, the plugin install changes nothing outside the plugin. Say "finish setting up Sampo" later to add the status line, the deny rules, the bypass question and `sampo` in your shell. `sampo uninstall-user` undoes that.

- **Having Claude install it for you?** Tell it: "install Sampo following https://github.com/ChaseSunstrom/sampo/blob/main/INSTALL.md". [INSTALL.md](INSTALL.md) has it explain the defaults and ask before each change.

**With the GitHub CLI** (uses your `gh` login):

```bash
gh repo clone ChaseSunstrom/sampo ~/.claude/sampo && ~/.claude/sampo/install.sh --no-bypass
```

**In your shell:** the first session puts `sampo` on your PATH in `~/.local/bin`; `sampo doctor` gives the line for your profile if a new terminal can't find it. `eval "$(sampo complete --shell bash)"` in `~/.bashrc` (or `--shell zsh`) completes commands, options and live task ids.

**Flags:**

- `--security`: Trail of Bits security skills.
- `--docs`: Office and PDF skills.
- `--apply-conflicts`: disable plugins that compete with Sampo instead of only reporting them.
- `--no-plugins`: skip the curated plugin setup.
- `--no-migrate`: skip the old plugin-id move, so the user's plugin id is never moved by an install.
- `--bypass` / `--no-bypass`: make bypass mode your default, or keep your current permission mode, without being asked.
- `--local-models` / `--no-local-models`: pull the pinned Ollama embedding models (bge-m3, nomic-embed-text) for the moons funnel, or don't and don't ask. Needs Ollama installed; the installer never installs it.
- `--no-mod`: skip the sampo-ui mod.
- `--no-wiring`: don't touch `~/.claude`.
- `--no-native`: don't build the native guard binary (step 10; the full doctor run passes it).
- `--build`: open Claude Code on `/sampo:build` to rebuild from `BUILD_PROMPT.md`.
- `--desktop`: also install the desktop app (still named Foreman Desktop, `foreman-desktop`) from its newest release (the AppImage and a menu entry on Linux x86_64, the app in `~/Applications` on macOS).

**What `install.sh` does:**

1. **Python**: installs Python 3.13 when `python3` is missing or older than 3.12.7.
2. **Clone or update the repo**: clones to `~/.claude/sampo`, or pulls `main` when the clone is clean and on `main`; otherwise it says why it didn't.
3. **Home migration**: updates an older installation in place. `sampo migrate home --dry-run` previews an optional move and `sampo migrate home` applies it.
4. **Curated plugins**: runs `setup-plugins.sh`, which adds the missing ones and reports conflicts. It never uninstalls anything. Skipped with `--no-plugins`.
5. **Sampo plugin**: registers this repo as a local marketplace and installs `sampo@sampo`, plus the `sampo-ui` mod unless `--no-mod`. An install from before that name is moved by `sampo migrate plugins` instead.
6. **Permission mode**: asks whether to make `bypassPermissions` your default, the mode Sampo's Ward is built for. With no terminal to ask on and no `--bypass`, your mode stays as it was.
7. **Wiring into ~/.claude**: `sampo install-user` adds a status line wrapper, 11 deny rules for catastrophic commands, a higher Stop-hook limit for drive mode, a marked block in `~/.claude/CLAUDE.md`, the rules link and the `sampo` and `fm` links. Each change is recorded in `state/install-manifest.json`, so it can be undone exactly. Skipped with `--no-wiring`.
8. **Foreman Desktop**: with `--desktop`, installs the desktop app from its newest release.
9. **Local embedding models**: pulls the pinned Ollama models with `--local-models`, or asks on a terminal. It never installs Ollama.
10. **Native guard binary**: builds it when `cargo` is there and installs it only if every check passes. Skipped with `--no-native`.

Each step prints ✓ when it's done, • with the reason when it skipped, and ! when it needs you. To pick up an install or update, run `/reload-plugins` in Claude Code; after a plugin move (`sampo migrate plugins`), restart Claude Code instead.

</details>

## What it does

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/what-it-does-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/what-it-does-light.svg">
  <img src="demo/figures/what-it-does-dark.svg" width="880" alt="What it does: a table of 9 rows (Sampo, So that): Finds the work; Plans before it edits; Builds in parallel; Lands in one gate run; Proves it; Ships it; Improves itself; Guards bypass mode; Stays cheap. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Sampo | So that |
|---|---|
| **Finds the work** | `sampo find` ranks bugs, untested code, slow paths and stale docs with no model; `sampo scout` files work nobody asked for. Plain words work too. |
| **Plans before it edits** | A task brief specifies its type, size, acceptance criteria and how to check the work. |
| **Builds in parallel** | Each task gets a lane: its own git worktree and a builder agent that writes the failing test first. `sampo lane max` sets how many run at once. |
| **Lands in one gate run** | The merge train takes up to 8 finished lanes, runs the tests they reach once, names a red run's culprit and lands the rest. |
| **Proves it** | Sampo records commands, exit codes and output so you can inspect the evidence for a change. |
| **Ships it** | Green work fast-forwards main; `sampo ship` pushes it and `sampo ci-watch` turns a red CI run into a fix task. |
| **Improves itself** | Kalevala runs a Rune tower per aspect that rewrites its own process each generation, kept only when it scores better on the exam. |
| **Guards bypass mode** | The Ward checks supported commands for destructive actions and can snapshot work before a Git operation. |
| **Stays cheap** | Track model costs, use rules for routine decisions and cap spend with `sampo budget`. |

</details>

## How it works

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/loop-dark.svg">
  <img src="docs/assets/diagrams/loop-light.svg" width="960" alt="The loop in five numbered panels: your words, sampo find and sampo scout become a T-NNNN brief; the brief fans out to three lanes, each a builder in its own worktree; the lanes feed one merge train; green work goes to task finish and sampo ship; lessons from the ship feed the next round of finding">
</picture></p>

Start from a request, the queue or a repository finding.

- **Brief.** Intake turns words or findings into a brief: its type, its size (S, M or L), what done means with the command that proves it, and the steps.
- **Build.** `sampo lane brief` hands each task to a builder in its own worktree; edits wait for the brief, and every command passes the Ward.
- **Land.** `sampo lane land` merges finished lanes through the train below; each landed task closes through `sampo task finish`'s checks.
- **Learn.** Lessons, fixes and decisions are recorded, and the next queued task starts by itself.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/merge-train-dark.svg">
  <img src="docs/assets/diagrams/merge-train-light.svg" width="860" alt="Lanes and the merge train: four lanes, each a worktree on its own foreman/T-NNNN branch, merge in order in a scratch integration worktree and run the gates once; red names the culprit from the gate's own output and parks it while the rest land; green fast-forwards main, closes each task and runs the full suite in the background">
</picture></p>

Each builder gets a Git worktree. The merge train combines changes in a scratch worktree and checks the batch for regressions.

## Kalevala: it improves itself

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/kalevala-dark.svg">
  <img src="docs/assets/diagrams/kalevala-light.svg" width="880" alt="Kalevala: towers for initiative, efficiency, self-repair and 23 more aspects, each from a sealed gen-0, and the shared moons, lessons and steers all feed one generation: a seed of up to eight missions, built as tasks in lanes, critiqued and scored on Louhi's seeded exam, selected only if it beats its parent, then reviewed and swept">
</picture></p>

Sampo is built by Sampo, and so is the way it builds. Kalevala runs one Rune tower per aspect (26 for Sampo itself), each climbing generation after generation and rewriting its own seed, missions and lenses.

A rewrite stays only if it closes more exam scenarios than its parent, and what one tower learns, every tower reads.

<details><summary><b>Start your own towers</b></summary>

```bash
sampo rune draft "your goal" > GEN0.md   # drafts the goal; read the file and change what is wrong
sampo rune init --file GEN0.md           # seals it for good
sampo kalevala start                     # opens a tower for each aspect
sampo kalevala step                      # runs one round; sampo kalevala status lists the towers
```

A round starts at most four paid Claude sessions, each capped at $8 on Opus or $4 on Sonnet, inside the day's budget (`sampo budget`). They wait until you type `! sampo claude-bench on`.

</details>

<details><summary>The names</summary>

They come from the Kalevala. Ilmarinen the smith forged the Sampo, the mill that makes by itself: that is **Smith**, the task loop that plans, builds and proves. Väinämöinen sang runes that made things: **Rune**, the tower that writes itself toward a goal. Louhi set impossible tasks: **Louhi**, the exam. The stolen sun and moon were forged anew: **Moons**, the ideas worth forging. Lost words were fetched back from the underworld: **Underworld**, the not-yet ledger. And the **Ward** guards.

</details>

## By the numbers

From November 1 through December 24, 2026, the development ledger recorded **2,917 distinct completed tasks**, **31,173 evidence events** and **2,331 lane merges**. [See the snapshot](site/data/stats.json) and [counting methods](docs/measurements.md).

Git charts count first mentions of task IDs and `def test_` lines. The December 26 count of **46,054 definitions** differs from [tests run by CI](https://github.com/ChaseSunstrom/sampo/actions/workflows/test.yml).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/chart-closed-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/chart-closed-light.svg">
  <img src="demo/figures/chart-closed-dark.svg" width="410" alt="First mentions of task IDs in daily commit subjects from November 26 through December 25, 2026">
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/chart-tests-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/chart-tests-light.svg">
  <img src="demo/figures/chart-tests-dark.svg" width="410" alt="Source lines starting with def test_ over time, ending at 46,054 on December 26, 2026">
</picture></p>

`sampo cost --all-in` splits your own bill by kind of session.

## Talking to it

Plain requests work. Tags and a few lines of context make them precise:

```
fix the login timeout on slow wifi            # plain words work: classified, planned, proved
FIX: login times out after 30s on slow networks
FEATURE: export report as CSV @src/reports
CLEAN: collapse the three date helpers into one
CONTEXT: Django app; don't touch migrations
DONE-WHEN: all tests pass and the CSV opens in Excel
```

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/talking-to-it-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/talking-to-it-light.svg">
  <img src="demo/figures/talking-to-it-dark.svg" width="880" alt="Talking to it: a table of 4 rows (You say, What happens): NOW: · PAUSE · STATUS; &quot;super improve it&quot;; FULL AUTO; &quot;is sampo ok?&quot; · &quot;clean up&quot; · &quot;this repo is sensitive&quot;. Its text follows">
</picture></p>
<details><summary>As text</summary>

| You say | What happens |
|---|---|
| `NOW:` · `PAUSE` · `STATUS` | switch tasks on purpose · checkpoint · where things stand |
| "super improve it" | a brainstorm first: each idea checked against the real code, the best ones queued |
| `FULL AUTO` | the whole queue without questions; decisions recorded, one summary at the end (`STANDARD AUTONOMY` switches back) |
| "is sampo ok?" · "clean up" · "this repo is sensitive" | Claude runs `sampo doctor`, `sampo tidy` or `sampo sensitive on`. You never have to type a command. |

</details>

Work runs in the order CLEAN → PERFORMANCE → SECURITY → FIX → FEATURE, after a baseline check. Brainstorms and audits run extra model sessions: [what each one does](docs/features.md#reviews-ideas-and-docs).

## The Ward

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagrams/guard-dark.svg">
  <img src="site/assets/diagrams/guard-light.svg" width="880" alt="The Ward: every command passes the Ward hook first; tests, builds and in-scope edits run; commands that would discard uncommitted work are snapshotted first; dangerous ones are refused with how to grant them">
</picture></p>

Keep permission prompts on while evaluating the prerelease. [Ward coverage](docs/ward.md) depends on the host and installed hooks.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/the-ward-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/the-ward-light.svg">
  <img src="demo/figures/the-ward-dark.svg" width="880" alt="The Ward: a table of 6 rows (Area, Stopped until you grant it): Deletes; Git; Secrets; System; Outward; Sampo itself. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Area | Stopped until you grant it |
|---|---|
| **Deletes** | recursive deletes outside the project; recursive or world-writable `chmod`/`chown` on /, the home folder or system folders |
| **Git** | force-pushes and hard resets on default branches |
| **Secrets** | reading credential files (~/.ssh keys, ~/.aws/credentials, ~/.netrc …), sending the environment or a key over the network, `curl \| sh` |
| **System** | disk, firewall and system-service changes; ending the session's own tmux server (`kill-server`), or its tmux session, window or pane (`kill-session`, `kill-window`, `kill-pane` naming the lead's), or any `source-file` on that server (its commands aren't read), or Claude's process tree, the user's login sessions (`loginctl terminate-*` / `kill-*`) or every process outside its own session (`killall5`) (no grant lifts these) |
| **Outward** | publish and deploy commands; starting a remote session |
| **Sampo itself** | direct writes to Sampo state; edits to Sampo's protected core and to Claude Code's `~/.claude.json` |

</details>

A blocked command says how to authorize it. Before a command throws uncommitted work away, the Ward saves it, and `sampo oops --apply` brings it back. [The Ward in detail](docs/ward.md).

## Features

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/features-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/features-light.svg">
  <img src="demo/figures/features-dark.svg" width="880" alt="Features: a table of 15 rows (What you get, Try): Plans; Knows your stack; Verifies; Shows what happened; Runs unattended; Learns a fix once; Changes many spots; Improves itself; Proves migrations, data and releases; Runs incidents; Checks infra files; Finds problems unasked; Improves itself, per aspect; Stays light; Runs on every machine. Its text follows">
</picture></p>
<details><summary>As text</summary>

| | What you get | Try |
|---|---|---|
| **Plans** | Briefs with type, tier, criteria and steps; M and L work lists approaches first; the queue orders itself | `sampo queue` |
| **Knows your stack** | Over 1,000 stack cards in 29 areas; a card's pitfalls arrive with the first edit of a file it covers | `sampo lib` |
| **Verifies** | Gates that reuse a pass on an identical tree; a fix needs a test that failed first | `sampo check` · `sampo task prove` |
| **Shows what happened** | A branch ranked by review risk; any line traced back to the words you asked in | `sampo tour` · `sampo why` |
| **Runs unattended** | Drive mode, full auto, one fresh session per task, budgeted jobs that run in the first idle stretch of a day | `sampo run` · `sampo night` |
| **Learns a fix once** | A failure that was fixed before gets its fix offered next time, in any project | `sampo fix list` |
| **Changes many spots** | Batches of exact replacements, applied all or none, inside the task's scope | `sampo edit` · `sampo sub` |
| **Improves itself** | Rule changes backtested on your real sessions; self-improvement kept only when evals agree | `/sampo:improve` |
| **Proves migrations, data and releases** | Migrations up, down, up on a throwaway database; data commands on a copy, invariants checked; the release built offline, run from a throwaway prefix, tagged by `sampo release V` in any repo | `sampo prove --migration`, `--data`, `--release` |
| **Runs incidents** | `sampo capture --incident '<impact>' --signal CMD` opens an urgent FIX only when the harm signal is red, keeps a UTC timeline, closes only on the same signal green twice plus one follow-up, and leaves the signal for `sampo sentinel` | `sampo capture --incident` |
| **Checks infra files** | Dockerfiles, compose, Terraform, Helm, Kubernetes, CI workflows, shell, systemd units: each through its own validator on a copy, offline; no validator installed, unproven | `sampo prove --infra` |
| **Finds problems unasked** | Untested code, undeclared imports, SQL built from input, slow loops, flaky tests, stale docs, leaked keys: no model, worst first; proven on a copy, or named by you with a command that shows it or a line no test guards | `sampo find --rank [--ladder]` (tools: trusted only), `sampo find --proven`/`--undo`, `sampo prove --capture N`/`--docs`/`--at FILE:LINE`, `/sampo:initiative` |
| **Improves itself, per aspect** | Kalevala: a Rune tower per aspect, generations toward one goal you write; a rewrite stays only if it closed more exam scenarios | `sampo kalevala status` · `sampo rune step` |
| **Stays light** | Compare hook times with their budgets and inspect slower calls | `sampo doctor` |
| **Runs on every machine** | Devices over ssh in Sampo Desktop; Remote Control with `sampo serve`; headless `sampo run`; `sampo projects` across a machine; fixes in `.sampo/fixes.md` through git; `sampo fleet` claims and `sampo share` lessons; no accounts and no central server unless you host the Factory | `sampo projects` · `sampo serve` |

</details>

[Each row in depth](docs/features.md). A few commands need one step from you on a new machine: [the list](docs/features.md#what-needs-a-step-first). The stack cards also hold twenty named looks with measured palettes, for UI work.

**It bets on its plans.** An M or L plan states `Choice N (NN%)`, and `sampo outcomes --judgment` scores those bets later. `sampo lane race T` builds two options side by side. A one-way step that is also ambiguous waits for you.

**Full coding tasks.** Local Smith passed 0 of 6 attempts across three Ledger tasks on December 26. A separate offline worker with Qwen 9B repair passed 1 of 6 on December 27. Its successful migration used an example.

[See the original tests](docs/measurements.md#completing-a-coding-task) and [the repair results, token costs and eight additional tasks](docs/local-capability.md).

**Hook timings.** The hooks tank shows session timings. These p95 measurements are from November 5, 2026.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/chart-hooks-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/chart-hooks-light.svg">
  <img src="demo/figures/chart-hooks-dark.svg" width="560" alt="Each hook's p95 time per call against its budget, from plugin/tests/bench_hooks.py">
</picture></p>

## Where you see it

**In Claude Code**, the `sampo-ui` mod draws Sampo live: a pane beside the chat, a tree of this session's calls, compact rows and a status line.

`/fm` opens the map. Press `p` for the board or details. [Pages and keys](docs/claude-code.md).

<p align="center"><img src="docs/assets/screens/claude-code.png" width="960" alt="Claude Code with the sampo-ui mod, mid-task on a seeded bug: the chat as a tree of compact rows (the one-line diff, the evidence, the new test), the pane beside it on its board page with FIX T-0001 verifying in its header and ten panels in a two-column grid (the merge train into main, the CPU by kind, the loop's brief, the models called, the sampo commands run, the state folder, the session), a live tree of this session's calls with time bars, and the status line with model, context, spend and the task"></p>
<p align="center"><sub>A real session, recorded by <code>demo/record_live.py</code> in a throwaway repo (<a href="demo/live.mp4">the whole 30-second run, MP4</a>). The pane is on its second page, the board, as it was on 8 November 2026 (Sampo 1.2.51), before the map page came.</sub></p>

**In a terminal**, `sampo smith` runs the same loop on any model and draws it: the stations from plan to close, each check, what changed, time and tokens per call.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/screens/smith-tui-dark.svg">
  <img src="docs/assets/screens/smith-tui-light.svg" width="880" alt="sampo smith tui after a closed run adding a --json flag to todo.py: plan and three steps checked off on the track, the activity log, three passing checks, the changed files as bars, a time chart per step and tokens per call">
</picture></p>

**In the browser**, open **Overview** for current work. On Linux with systemd, `sampo factory install` starts the hub and agent. Create the organization once and keep the owner token private.

```bash
sampo factory token new --org Acme --member Sam   # once: makes the organization and its owner, prints a token
sampo factory install                             # starts the hub and this machine's agent as user services
sampo factory open                                # opens the page, signed in
```

[Setup without systemd](docs/factory.md#without-systemd) · [Missing work](docs/factory.md#if-the-factory-looks-empty)

**Everywhere else**, use Sampo’s JSON commands or run `sampo mcp` to read project state from an MCP client.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/assets/diagrams/architecture-dark.svg">
  <img src="site/assets/diagrams/architecture-light.svg" width="880" alt="How the pieces fit: Claude Code, other agents, Smith and headless runs call Sampo's hooks and the sampo CLI, which keep state on disk; the sampo-ui pane, the status line, Sampo Desktop and MCP clients read sampo's JSON">
</picture></p>

**Other agents:** `sampo agents install codex|gemini|opencode` gives them the same Ward, context and skills. [Setup for each](docs/agents.md).

**MCP:** `sampo mcp` serves a project, read-only, to any MCP client.<br>
**Knowledge out:** `sampo recall --export-rules` writes lessons as Claude Code rules; `sampo decide --export-adr DIR` writes one file per decision.

**Desktop app:** [Sampo Desktop](https://github.com/ChaseSunstrom/foreman-desktop) shows every project, session and device in one window.

## Every harness: headless, other agents and Smith

### Headless on a server

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/headless-on-a-server-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/headless-on-a-server-light.svg">
  <img src="demo/figures/headless-on-a-server-dark.svg" width="880" alt="Headless on a server: a table of 4 rows (sampo serve, sampo run): What; Start; You; When it fails. Its text follows">
</picture></p>
<details><summary>As text</summary>

| | `sampo serve` | `sampo run` |
|---|---|---|
| **What** | Claude Code Remote Control as a systemd user unit | The queue in fresh `claude -p` sessions, one task each |
| **Start** | Ask Claude to "serve this repo" (one yes grants `remote`) | `sampo run` (`--max-usd` caps the spend) |
| **You** | Send requests from claude.ai/code or the Claude app | Come back to closed tasks |
| **When it fails** | Restarts; stops after five failed restarts in ten minutes | Waits out a usage limit; blocks a stuck task with the reason |

</details>

Unattended runs are sandboxed by default, and a project's checks can run in its devcontainer. [How they run](docs/headless.md).

### Smith: any model, Sampo's loop

`sampo smith "make calc.add add"` runs on a local or cloud model. `sampo smith models` lists available profiles.

`sampo smith runners` lists supported coding CLIs.

Smith records checks as it works. [How a run works](docs/smith.md).

<details><summary>What to ask it</summary>

- A bug: `sampo smith "total() in cart.py ignores the quantity" --worker claude` writes a failing test, fixes it, proves both.
- A feature: `sampo smith "add a --json flag to todo.py, with a test"`.
- A change across files: `sampo smith "rename fetch_user to load_user everywhere"`.
- Docs: `sampo smith "document every environment variable config.py reads in README.md"`.
- A question: `sampo smith "what does parse_dates do with a date that has no timezone?"` answers from the files, citing them, and changes nothing.
- A new project: in an empty `git init` folder, `sampo smith "make a Python CLI that counts lines, words and characters, with tests"`.
- The app: `sampo smith` on its own opens it, the way `claude` does, and `sampo smith tui --tour` plays a 30-second guided run.
- A run that stopped: `sampo smith why` says what happened, and `sampo smith --resume` carries on.

Real runs of each kind are on the [Smith page](https://chasesunstrom.github.io/sampo/features/code.html#ex-fix), recorded in `demo/examples/`.

</details>

### Model layer: models advise, proof decides

The first diagram illustrates routing. The accuracy chart shows a November 10, 2026 experiment on held-out projects. [Read the measurement notes](docs/measurements.md).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/model-scene-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/model-scene-light.svg">
  <img src="demo/figures/model-scene-dark.svg" width="640" alt="Every model kind in Sampo working with Claude, lane by lane: Claude plans and judges; Kev, Jeff and SelfJev route and classify; embedders dedupe and recall; rerankers, small generators and big local models are not measured here yet">
</picture></p>

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/chart-models-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/chart-models-light.svg">
  <img src="demo/figures/chart-models-dark.svg" width="560" alt="How often each model picks a task's type right on projects it never saw (leave one project out), scored from a local bench log and kept in demo/figures/data.json">
</picture></p>

Routing can use a rule, a local model or a cloud model. [Choose and evaluate a model](docs/hands.md).

## When not to use Sampo

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/when-not-to-use-sampo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/when-not-to-use-sampo-light.svg">
  <img src="demo/figures/when-not-to-use-sampo-dark.svg" width="880" alt="When not to use Sampo: a table of 6 rows (Skip it for, Why, and what instead): Quick one-off questions or scripts; Native Windows; Approving every command yourself; Tight token budgets; Installing no plugins; Code that must not leave the machine. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Skip it for | Why, and what instead |
|---|---|
| **Quick one-off questions or scripts** | Planning, evidence and audits are overhead for a five-minute job; even an S task has a brief. Plain Claude Code is faster. |
| **Native Windows** | Sampo needs Linux, macOS or WSL. |
| **Approving every command yourself** | It's built for bypass mode with the Ward as the brake. It works in the default mode too, but its drive keeps stopping at prompts. |
| **Tight token budgets** | Brainstorms, second plans and audits run extra model sessions (capped by `sampo budget`). Turn them down, or skip Sampo. |
| **Installing no plugins** | [`plugin/templates/CLAUDE.lite.md`](plugin/templates/CLAUDE.lite.md) is the discipline in under 40 lines for a CLAUDE.md, with nothing enforcing it. `sampo bench duel --vs snippet` measures what it's worth; it calls Claude, so you type `! sampo claude-bench on` first. |
| **Code that must not leave the machine** | Mark the repo sensitive (`sampo sensitive on`) so outward tools are refused, or don't use cloud-facing features there. |

</details>

To add the lite rules to a project:

```bash
curl -fsSL https://raw.githubusercontent.com/ChaseSunstrom/sampo/main/plugin/templates/CLAUDE.lite.md >> CLAUDE.md
```

## Documentation

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/documentation-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/documentation-light.svg">
  <img src="demo/figures/documentation-dark.svg" width="880" alt="Documentation: a table of 6 rows (Doc, What&#x27;s in it): docs/; MASTER.md; INSTALL.md; CHANGELOG.md; BUILD_PROMPT.md; The site. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Doc | What's in it |
|---|---|
| [`docs/`](docs/README.md) | The guides: features, the Ward, Claude Code, Smith, headless runs, the Factory. |
| [`MASTER.md`](MASTER.md) | The system map: how to prompt it, every file, how the parts interact, operations and limitations. |
| [`INSTALL.md`](INSTALL.md) | Installation steps written for an agent to follow, asking before each change. |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes. |
| [`BUILD_PROMPT.md`](BUILD_PROMPT.md) | The spec Sampo was built from, including the plugin choices (§4.6 and Appendix A). |
| [The site](https://chasesunstrom.github.io/sampo/) | A page per feature, with recorded runs. |

</details>

## Updating and removing

<details><summary>Upgrading (formerly Foreman)</summary>

Sampo was formerly Foreman, and everything you have keeps working. [INSTALL.md](INSTALL.md) has the details.
- **The installation** is updated where it is. `sampo migrate home` moves it and `sampo migrate --undo` restores it.
- **Old names still work:** `fm`, the old verbs, `FOREMAN_*` variables and the `Foreman-Task` trailer.
- **Plugin ids** ending in `@foreman` stay valid. `sampo migrate plugins` moves them to `sampo@sampo` and `sampo-ui@sampo`; `--undo` restores the files.
- **Commands** begin with `/sampo:` now, not `/foreman:`, and agents with `sampo:`.

</details>

- **Update:** `sampo update` (then `/reload-plugins`); `--check` previews and `--undo` puts the old commit back ([INSTALL.md](INSTALL.md)).
- **Health check:** ask "is sampo ok?" (`sampo doctor`). It also names any line in your CLAUDE.md, rules or Claude Code's memory that contradicts Sampo's, with a fix. **Hygiene:** "clean up" (`sampo tidy`).
- **Remove:** `~/.claude/sampo/plugin/uninstall.sh`. It uninstalls the plugin and marketplace and undoes the wiring. It keeps `state/` unless you pass `--purge-state`, and `--dry-run` previews.

<details>
<summary><b>Starting from a clean slate (optional)</b></summary>

`reset-claude.sh` resets only the parts that change Claude's behavior, after backing up `~/.claude` and `~/.claude.json` to `~/.claude-reset/<timestamp>/`. It resets:
- plugins, except the ones Sampo keeps;
- user hooks and permissions;
- the global CLAUDE.md, rules, skills, agents and commands.

Login, MCP servers, history, memory, themes and per-repo `.claude/` folders are untouched. Undo with the `tar` command it prints.

```bash
./reset-claude.sh            # dry run
./reset-claude.sh --apply    # close Claude Code first
```

</details>

## Development

<details>
<summary><b>Tests, recordings and the repo layout</b></summary>

```bash
python3 plugin/tests/run.py                                     # unit + behaviour, one class per CPU slot, shared by every run on the machine (many minutes; name modules for a quick run)
python3 plugin/tests/bench_hooks.py --runs 50                   # hook latency
python3 plugin/tests/e2e/roundtrip.py                           # install/uninstall/reinstall in a sandbox HOME
python3 plugin/tests/e2e/scenarios.py                           # live §12 scenarios (uses claude -p; costs tokens)
python3 demo/record.py [--mp4]                                  # re-record sampo demo (demo/demo.cast, .svg, .mp4)
python3 demo/readme_figures.py [--check|--refresh]              # redraw the README's figures; --check exits 1 on a stale one; --refresh measures the charts again
python3 demo/record_live.py [--from-cast]                       # re-record Claude Code + the mod (demo/live.*; a Sonnet turn)
```

`sampo doctor` checks the recordings under `demo/` and `docs/assets/screens/`: one that shows a retired name fails, and one older than 21 days whose code has changed warns. Each line ends with the command that makes it again.

`sampo release-check` runs every fence marked `bash runnable` in this file and MASTER.md, each in a throwaway home. That is hygiene, not a sandbox: such a fence can still reach any file and the network.

[Measurement and capture instructions](docs/measurements.md) explain how to refresh the Factory screenshots, dates and charts. `sampo readme diagram docs/assets/diagrams/NAME.json` renders an illustration from its spec. `sampo readme check README.md` checks the linked artwork.

```
BUILD_PROMPT.md       the spec Sampo was built from
MASTER.md             system map
INSTALL.md            the install steps, written for an agent doing it for someone
DESIGN.md             the design language (its tokens are in design/sampo/tokens.json)
CHANGELOG.md          release notes
SAMPO.md              the names, the design rules and the repo automation profile
MOONSHOT.md, SEED_PROMPT.md   the standing prompts Sampo was built from, kept as written
install.sh            one-liner bootstrap
setup-plugins.sh      curated plugin setup (safe to re-run; --dry-run to preview)
configure-repo.sh     one-time for forks: point everything at your GitHub repo
reset-claude.sh       optional: reset Claude Code's behavior layer before installing
release.py            thin wrapper over `sampo release VERSION [--push]` (--push needs the task's publish grant)
.claude-plugin/       local marketplace "sampo"
plugin/               the Sampo plugin (sampo, hooks, skills, rules, agents, tests, evals)
mods/sampo-ui/        the Claude Code pane mod (mods/foreman-ui stays a link to it)
plugins/              plugins Sampo ships beside its own (sampo-design)
bench/, research/     the benchmark suites and the research behind the model layer
design/, scripts/     design tokens; one-off scripts
.sampo/               this repository's own task briefs, decisions and research, mirrored by `sampo sync`
demo/                 the recordings (Claude Code with the mod; sampo demo), the table figures and the scripts that make them
docs/                 the guides (docs/README.md lists them), the map's shards, dated reports
docs/assets/          the README's screens and diagrams (each diagram's spec beside it)
site/                 the project site; site/assets/diagrams holds the hand-drawn diagrams
local/ state/ backups/   machine-specific, gitignored
```

The reasoning behind the curated plugins, their measured context costs and conflicts are in `BUILD_PROMPT.md` (§4.6 and Appendix A) and `MASTER.md`. Preview what `setup-plugins.sh` would change with `./setup-plugins.sh --dry-run`.

</details>

## License

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="demo/figures/license-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="demo/figures/license-light.svg">
  <img src="demo/figures/license-dark.svg" width="880" alt="License: a table of 2 rows (Use, License): Personal and other noncommercial use; At or for a company, or any commercial purpose. Its text follows">
</picture></p>
<details><summary>As text</summary>

| Use | License |
|---|---|
| Personal and other noncommercial use | Free under the [PolyForm Noncommercial License 1.0.0](LICENSE); ported files keep their own licences ([`plugin/THIRD_PARTY_LICENSES.md`](plugin/THIRD_PARTY_LICENSES.md)) |
| At or for a company, or any commercial purpose | A paid commercial license: [COMMERCIAL.md](COMMERCIAL.md) says who needs one and how to ask |

</details>
