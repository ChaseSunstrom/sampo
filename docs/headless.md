# Headless: a server, a queue, a night

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/merge-train-dark.svg">
  <img src="assets/diagrams/merge-train-light.svg" width="860" alt="Lanes and the merge train: each lane is a worktree on its own branch; they merge in order in a scratch worktree and run the gates once; red parks the culprit, green fast-forwards main and closes each task">
</picture></p>

A run has two halves. The runner starts headless builders, one per task, each in its own worktree. The review pilot reads
what they return and hands the good ones to the merge train, which lands them.

## `sampo run`: work the queue

- One fresh `claude -p` session per task, so a long queue never piles up in one context. `--max-usd` caps the spend.
- It waits out a usage limit (six hours by default). A task that makes no progress is blocked with the reason and the run
  moves on.
- It keeps the machine awake where `systemd-inhibit` exists.

## `sampo serve`: your repo from anywhere

Ask Claude to "serve this repo". After one yes, Claude Code Remote Control runs there as a systemd user unit, so it needs
Linux. That yes also puts the project in full autonomy with drive on: it decides, records and goes on without asking you. The
Ward still stops what needs a grant.

- Claude Code has to trust the repo first: open `claude` there once.
- Send requests from claude.ai/code or the Claude app. They are planned, built, audited and committed one after another.
- The unit survives logout and reboot. After five failed restarts in ten minutes it stops, and `sampo serve status` says
  why.
- `sampo serve stop` removes the unit and puts the autonomy and drive you had before back.

## `sampo night`: budgeted background jobs

- It runs once a day in the first quiet stretch: 15 idle minutes, no load, not just after boot. `FOREMAN_NIGHT_EVERY_H`
  sets the interval in hours.
- `sampo night --stage` prepares an hourly timer and queues one request for your yes; then `sampo night --install` starts
  it and `sampo night --uninstall` removes it.
- `sampo triggers` lists what runs by itself, what it did today and what waits for you.

## The sandbox

On by default for unattended runs. Each worker runs under Claude Code's own sandbox (bubblewrap with socat on Linux,
Seatbelt on macOS).

- It writes only to the checkout, the cache folders, Sampo's state and the git folder.
  - Exception: inside the cache folders, the places a job could make run later are read-only to a worker: git-hook
    programs (`~/.cache/pre-commit`), shell and editor start files, the programs corepack unpacked
    (`~/.cache/node/corepack`), Sampo's own scripts (`~/.cache/claude-ops`) and the Hugging Face token folder
    (`~/.cache/huggingface`). Where one of them already exists on the machine, the worker can't write it: a model
    download into `~/.cache/huggingface` or a new hook install into `~/.cache/pre-commit` fails there. A missing one can
    still be created, and a folder above one can still be renamed: this makes a planted program harder, not impossible.
- It reaches only allowed hosts: GitHub, your git remote, the registries of the project's languages and a local model
  router. `sampo sandbox allow DOMAIN` adds one; `sampo outbound ID` lists what a task reached.
- `sampo sandbox off` turns it off for the project, `sampo sandbox on` turns it on for attended runs too, and
  `--no-sandbox` skips it once.
- `sampo run` refuses to start on a host that can't run the sandbox, and says what to install.

## Checks in the project's devcontainer

`sampo sandbox on --checks` runs a project's checks in the image its `.devcontainer/devcontainer.json` names, so its
toolchain need not be on this machine. Add `--net on` if the checks need the network.

- `docker pull` the image once. `postCreateCommand` runs once per checkout, with the network.
- A builder runs its own builds with `sampo sandbox run --image devcontainer -- CMD`. The Claude session, git and Sampo
  stay outside, where the Ward is.
- A check that can't have the image fails. It never runs on this machine instead.
- Refused: a privileged container, host networking, a mount outside the checkout, a line that mixes a Sampo command with
  others, and a link at a guarded name (`.claude`, `.envrc`, `.mcp.json`, `.vscode`, `.devcontainer`, git's `hooks` or
  `config`).
- One job at a time has the image in a checkout; another waits and says for which container.
- A worker inside Claude Code's own sandbox can't reach docker, so give such a project's unattended runs `--no-sandbox`.
