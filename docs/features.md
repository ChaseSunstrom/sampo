# Features, in detail

One section for each row of the [README](../README.md#features)'s table, in its order. `sampo help` answers "can it…?" in
plain words. A few commands refuse or do nothing on a new machine: [what needs a step first](#what-needs-a-step-first).

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/loop-dark.svg">
  <img src="assets/diagrams/loop-light.svg" width="960" alt="The loop in five panels: your words, sampo find and sampo scout become a brief; the brief fans out to builder lanes; the lanes feed one merge train; green work closes and ships; lessons feed the next round">
</picture></p>

## Plans

- A request becomes a brief: type, size (S, M or L), criteria with the command that proves each, steps, scope and risks.
- M and L plans name two readings and three or more options with how each fails, and state a bet: `Choice N (NN%)`.
  Outcomes score that bet (`sampo outcomes --judgment`). A one-way step that is also ambiguous waits for you.
- The queue orders itself, dependencies included.
- Briefs live in Sampo's state, outside your repo, unless you turn on `sampo sync`.
- `sampo private add '*.home.example.test'` keeps a private name out: a lane that adds one is refused at merge, and
  `sampo ship` refuses a push that carries one.

## Knows your stack

- A stack card holds the exact commands that verify the work, a failing-test recipe, the mistakes models make and a
  review checklist. The cards cover languages, frameworks, data, infra, security, UX, games and named visual looks.
- Cards cost no context until read. The first edit of a file brings the pitfalls of the cards that match its type and
  imports, once per task, at most two an edit.
- `sampo lib show fastapi pytest --section verify` prints only that part. `sampo lib search` also finds the skills of
  plugins you have turned off.
- `sampo lib source add <git URL>` indexes someone else's skills repo read-only, pinned to a commit. Its licence decides
  how much `sampo lib show` prints. `sampo lib source defaults --dry` lists the vetted ones.
- `sampo lib stats` shows which cards reach Claude; `sampo lib inject off` turns the notes off.

## Verifies

- `sampo check` runs the project's gates and reuses a pass on an identical tree.
- `sampo task evidence --run` records a command's real exit code. `sampo task prove` shows the test failing on the start
  tree and passing now; `--hunks --run CMD` reverts each code hunk to show that the tests notice.
- `sampo task finish` closes in one call, only with fresh evidence and the audits, docs note and lesson its size needs. It
  says what is not verified and whether the work was pushed.
- Every few closes the full gates run in the background. A red run becomes one urgent task.
- Paths listed in a `.fmproved` file can't change without a test that failed first.

## Shows what happened

- `sampo tour --since main` ranks a branch by review risk. `sampo why FILE:LINE` traces a line to the words you asked in.
- `sampo show X` takes a task id, a FILE:LINE or plain words. `sampo at T-0042 -- pytest` runs a command as of a task's
  start.
- `sampo prove --rollup` lists closed tasks that no run here proved, each with the command that would. The same count
  shows in `sampo status`, the pane and the MCP `proof` tool.
- `sampo outcomes` grades each close by whether it survived 30 days. `sampo scorecard` reads the direction's measures
  against their bars. `sampo runway` estimates whether the queue can clear at today's rate.
- `sampo digest` sums up the week.

## Runs unattended

- `sampo run` works the queue in one fresh session per task; [headless.md](headless.md) has the details.
- `sampo scout` files work nobody asked for: dependency news, doctor failures, a few `sampo find` leads a day.
- `sampo goal set` keeps a big goal as items with checks across days, until `sampo goal verdict` says finished.
- `sampo lane race T` has two builders take a planned task by different approaches; `sampo lane pick` merges the better one.
- `sampo loop on` starts a new round of ideas when the queue is empty. Two thin rounds or `sampo loop off` end it.
- `sampo ci-watch` turns a red CI run into a fix task. `sampo pr threads` turns review comments into steps, and
  `sampo pr train` merges approved, green PRs in order.
- `sampo task finish --outcome SIGNAL` checks 1, 7 and 30 days later that a shipped feature is used.

## Learns a fix once

- When a command fails and a later one gets past it, Sampo keeps the pair. The next session that meets the failure, in any
  project on the machine, gets the fix with it. Sampo only says a fix; it never runs one.
- A code edit between the failure and the pass makes it a code fix, so nothing is kept. A fix that keeps missing stops
  being offered. A failure met three times with no fix becomes a task.
- `sampo sync on` carries fixes in `.sampo/fixes.md`. One that came with a repo is only a hint until
  `sampo fix trust N`. `sampo fix list` shows them all.

## Changes many spots

- `sampo edit` takes a batch of exact replacements (JSON or blocks) on stdin and applies them all or none, inside the
  task's scope and past the Ward.
- `sampo sub PATTERN REPL --glob G` previews a regex change as counts per file; `--apply` writes it.
- `sampo lane resume ID` takes back a builder whose session ended: its uncommitted files become a commit on its branch.

## Improves itself

- `sampo backtest` shows how often a new rule, fix or card would have fired on your real sessions. `sampo adopt` learns
  from a repo's history of reverts. `sampo friction` lists what cost time this week.
- `/sampo:improve` builds candidates in a separate worktree, scores them against the live version and proposes only what
  does as well or better. You approve each merge.

## Proves migrations, data and releases

The three `sampo prove` commands work on a throwaway copy and never open your real database.

- `sampo prove --migration` runs the migrations up, down and up again on a throwaway database, with the tree's own tool:
  plain SQL `.up.sql`/`.down.sql` pairs, dbmate, alembic or Django.
- `sampo prove --data --run CMD --check SQL` runs a data command on a copy of the tree and its sqlite or CSV data. Each
  check is a query that returns the rows that break a rule; it passes when none comes back afterwards.
- `sampo prove --release` builds the package offline, installs it into a throwaway prefix and starts each entry point from
  there. Python, npm, gem and Rust packages work. Nothing is published.
- `sampo release V` cuts the release in steps with a checkpoint after each: clean tree, gates, version, changelog, commit,
  tag. It pushes only with `--push`.
- What this machine can't run (a missing module, Postgres-only SQL with no Postgres) is reported as unproven, not as passed.
- `sampo task finish` runs the migration, data and infra proofs on what the task touched. Before it runs the tree's code it
  runs the prover self-test (below): when that fails, no migration tool, data command or `terraform validate` runs, nothing
  is recorded for them, and the reason is printed.

## Runs incidents

- `sampo capture --incident '<impact>' --signal CMD` opens an urgent FIX. The signal is one command that exits 0 when all is
  well. If it passes now, no incident opens; if it can't run at all, that is reported as a broken signal.
- `sampo capture --incident log '<action>' --expect '<effect>'` adds a line to the UTC timeline.
- It closes only when the same signal is green twice after the fix, and
  `sampo capture --incident follow-up '<what stops this recurring>'` has filed one follow-up.
- The signal stays watched afterwards by `sampo sentinel`.

## Checks infra files

- `sampo prove --infra` finds Dockerfiles, compose files, Terraform folders, Helm charts, Kubernetes manifests, CI workflows,
  shell scripts and systemd units, and gives each to its own validator, on a copy and offline.
- The validators are hadolint, `docker compose config`, `terraform validate`, `helm lint`, kubeconform, actionlint,
  shellcheck and `systemd-analyze verify`. Sampo installs none of them: a file whose validator is missing stays unproven,
  and the tool is named.
- It never runs a verb that touches an account.

## Finds problems unasked

- `sampo find --rank` lists likely faults, worst first, with no model: untested code, undeclared imports, SQL built from
  input, slow loops, flaky tests, stale docs, leaked keys. Each is a lead until a failing test shows it.
- `sampo find --ladder` also runs each stack's own analyzers (ruff, go vet, gosec), each in a shadow copy of the tree: an
  analyzer that writes leaves your checkout, `.git` included, exactly as it was, and its findings keep tree-relative paths.
  The copy leaves out `.git`, symlinks and anything named `node_modules`, `target`, `venv`, `.venv` or `__pycache__`, at any
  depth, so those are not analyzed; in a git checkout a note counts the tracked files left out.
- `sampo prove .` tries the best leads on a copy, and `--capture N` files the proven ones as tasks. `sampo prove --docs`
  checks what the docs say about your own command line. `sampo prove --at FILE:LINE --run CMD --expect TEXT` proves a fault
  that you name. Before any proof runs code, a prover self-test checks that it can tell a known-true repro (proven) from a
  known-false one (a command already green, not proven); when it can't, `sampo prove` keeps no code-running proof and says why.
- `sampo find --proven` lists the findings with a proof of the code as it is now; `sampo find --undo` takes back what they
  left in the project. `/sampo:initiative` goes from finding to fix.

## Improves itself, per aspect

- Rune runs generations toward one goal that you write once (gen-0). `sampo rune draft "your goal" > GEN0.md` drafts it.
  Read the file and change what is wrong, then `sampo rune init --file GEN0.md` seals it by its hash, for good. From then on
  `sampo rune step` names the next action from the tower's files, so a killed session picks up where it stopped.
- `sampo kalevala start` opens a tower for each aspect from that gen-0, `sampo kalevala step` runs one round and
  `sampo kalevala status` lists them.
- **A round costs money.** Most of its steps are paid Claude sessions, at most four a round, each capped at $8 on Opus or $4
  on Sonnet, inside the day's budget (`sampo budget`). They wait until you type `! sampo claude-bench on`.
- A cold reviewer reads each generation's diff, exam lines and friction.
- A rewrite stays only if it closes more exam scenarios than its parent (`sampo rune select`). Three reverted generations
  in a row stop the tower and hand it back to you.
- Moons, exam scenarios and your steers are shared between the towers, so a gain in one reaches all.
- `sampo moons` keeps the catalogue of big ideas. `sampo louhi steer cases` collects your past short
  instructions, and `sampo louhi steer run` measures how well Sampo expands the ones it has not seen into a full rule.

## Stays light

- Only the Ward and the write validators run in a call's path. Everything else records in the background or once a turn.
- Each hook has a time budget, checked on every release: 150 ms at the 95th percentile, 100 ms for a message being shown,
  and more only where the Ward reads a script before it runs.
- `sampo doctor` gives each hook's time on this machine beside its budget, and the pane's details page shows it live.

## Runs on every machine

- `sampo projects` lists every project on a machine (`--next` ranks their next actions). `sampo machine --name NAME` names
  the machine.
- `sampo fleet` keeps two machines off one task with a git ref, on any git remote. `sampo share on` shares
  privacy-filtered lessons between your projects.
- There are no accounts and no central server unless you run the [Factory](factory.md) yourself.

## Gets the tools it lacks

- When a command fails because a tool isn't there, a note says so at once (Claude Code's PostToolUseFailure hook; `sampo smith`,
  Codex, Gemini CLI and opencode do the same), and the task stays open until a run gets past it.
- `sampo which NEED` searches every shelf for it. `sampo new tool NAME` starts one of your own, with a test.
- An install waits for your yes: `sampo ask ID plugin --later` queues it. The band shows what waits, and so do the
  read-only MCP tools `which` and `grants`.

## Self-running work

- Sampo starts work by itself: from a red CI run, a new issue, a changed file or its own repeated failures. `sampo triggers`
  lists each source, how often it fired, how much of its work got done and where that work goes; the MCP tool `triggers`
  gives the same as JSON.
- `sampo pause on` stops everything that runs unattended, in every project; `sampo pause off` lifts it.
- One line in the band says what ran by itself today and what waits for you. `sampo outcomes --predictions` scores Sampo's
  guesses about your next request against a simple baseline.

## What needs a step first

| Command | Once, before it |
|---|---|
| `sampo factory install`, `sampo factory open` | `sampo factory token new --org NAME --member NAME`. `install` needs Linux with systemd; elsewhere run `sampo factory serve` |
| `sampo rune step` | `sampo rune draft "your goal" > GEN0.md`; read and change the file; `sampo rune init --file GEN0.md` |
| `sampo kalevala step` | the same three, then `sampo kalevala start`, and type `! sampo claude-bench on`: it starts paid sessions, at most four a round, up to $8 each |
| `sampo prove .`, also with `--migration`, `--data`, `--release` or `--at`; `sampo find --ladder` | your yes to run this tree's code: type `! sampo prove . --yes-run` |
| `sampo prove --infra` | the validators you want used, on your PATH. Terraform also needs `terraform init` run in its folder and your yes for the tree, as above |
| `sampo fleet` and its claims | `SAMPO_CLAIMS_REMOTE=origin` in each machine's environment |
| `sampo pr threads`, `sampo pr train`, `sampo ci-watch` | GitHub's `gh`, signed in with `gh auth login` (`ci-watch` also reads a public repo without it) |
| `sampo bench duel`, `sampo louhi steer run`: paid Claude sessions | type `! sampo claude-bench on` |
| `sampo serve` | Linux with systemd, and `claude` opened in the repo once so that it is trusted |
| `sampo night --install` | `sampo night --stage` and your yes. Without systemd it writes the crontab lines and says where they are |
| `sampo run` | the sandbox's tools: bubblewrap and socat on Linux; it says what is missing |
| `sampo lane race T` | a planned task with a check that fails now |
| `sampo smith` | a model or a coding CLI: `sampo smith models` and `sampo smith runners` list what it finds. A CLI needs a git repo |
| `sampo release V` | a clean tree and a `## Unreleased` heading in CHANGELOG.md |

## Reviews, ideas and docs

- `/sampo:review [range | branch | T-0123]` runs one reviewer per lens over a diff, then skeptics who try to refute each
  finding. `/sampo:ideas "<request>"` brainstorms with agents that read the code while they think. Both start several
  agents, so they cost more than one pass.
- Finished work is audited through up to five lenses: intent, adversary, edge cases, operations and maintainability. A UI
  change also gets a design read with its screenshots.
- `sampo docs` lists docs that no longer match the code. Files that must agree can be declared in
  `.sampo/sync-groups.json`; `sampo docs --sync` names the ones that don't.
