# Smith

`sampo smith "make calc.add add"` runs Sampo's loop without Claude Code: on a local model, on a cloud model, or by
handing each step to a coding CLI that you already have.

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/smith-tui-dark.svg">
  <img src="assets/screens/smith-tui-light.svg" width="880" alt="sampo smith tui after a closed run: the plan and its three steps checked off, the activity log, three passing checks, the changed files as bars, a time chart per step and tokens per call">
</picture></p>

## How a run works

1. The model writes a short plan. A malformed one goes back to be fixed.
2. For each step it picks one action at a time. Every edit and command passes the Ward first; a refusal goes back to the
   model, which tries another way.
3. Smith runs each criterion's check itself and hands a failure back: three rounds, and three more with
   `--escalate MODEL`.
4. It closes and commits the task when the checks pass, or blocks it with the reason.

| Flag | What it does |
|---|---|
| `--dry-plan` | show the plan, change nothing |
| `--no-commit` | close without committing |
| `--json` | print one event per line |
| `--verify "CMD"` | your own check; no planning model |
| `--resume` | carry on a run that was killed or lost its model |
| `--max-usd N` | stop the run once it has spent N dollars |

- The checks are the project's own commands, in any language. `cat error.log | sampo smith "fix the crash in this log"`
  reads the request's context from stdin.
- `sampo smith why` explains the newest run: how it ended, what stalled it and the one command to run next.
- In a sensitive repo only a model on this machine is used.

## Workers and runners

`sampo smith "FIX: make calc.add add" --worker codex --verify "python3 test_calc.py"` gives each step to a CLI, one
unattended turn at a time. `sampo smith runners` lists the ones Smith knows, which are installed and each one's record.

- `sampo smith runners --use codex` sets the default (`--here` for this project). `sampo smith runners --ping` asks each
  one a tiny question and says how it answered.
- Your own CLI goes in `$SAMPO_HOME/code.toml`: `[runners.mine]` with `work = "mycli {prompt}"`, then `runner = "mine"`.
  A template that turns its CLI's approvals off is refused until you add the `[ack]` line that the refusal prints.
- `runner = "auto"` gives the work to the runner with the best record on that kind of task. `chain = ["claude", "codex"]`
  hands a crashed turn to the next one.
- After each turn Smith stops what the worker left running and puts back anything Sampo refuses: protected files, git
  hooks, shell startup files, other agents' settings. It judges what the worker wrote, not what it read or sent.
- The claude sessions Smith starts load none of your plugins, MCP servers or hooks, only the Ward. `lean = false` in
  code.toml turns that off.

## Checking a full change

A passing example can miss requirements. In [three coding tasks](measurements.md#completing-a-coding-task),
one run closed with green visible tests and failed the independent interval arithmetic suite. For changes
spanning modules, test callers and compatibility as well as the new behavior. Keep an independent test
for review, especially if the model can edit its own tests.

If the field-by-field planner gives fewer acceptance checks than change steps, Smith can ask once for the
missing checks. The same validation rules apply to the reply. When a command pipes the planned check
through a filter such as `head`, a zero exit can belong to the filter. Run the original check directly.

## Finding failures in noisy checks

When progress messages hide the first diagnostic, Smith keeps a short excerpt of the redacted check output. The excerpt can include a TypeScript, Go, Rust or C/C++ error and its file and line. The check still runs in the usual environment and its exit status determines whether it passed. The location is a hint. Review the actual error before editing.

For example, a TypeScript error at `web/cart.ts(103,14)` can scroll out of the last 20 lines. Smith now includes the error and a searchable `web/cart.ts:103` reference. [Local model measurements](measurements.md#finding-a-failure-in-a-log) include the cases the models still missed.

## Benchmarks that call Claude

A benchmark, eval or comparison that would call a Claude model refuses until you type `! sampo claude-bench on` in your
project. `sampo claude-bench off` closes it again. The Claude permission applies only to Claude. Local model controls still apply to local evaluations.

- A custom `--worker` counts as Claude until you declare it: `! sampo claude-bench worker NAME`. The declaration pins the
  file's path and hash, so an edited script counts as Claude again. It can't name an interpreter, a shell or a wrapper
  (`python3`, `sh`, `env`), which could start anything. `--rm` takes it back.
- codex, gemini and aider are trusted only when the file that runs is really theirs and you can't write to it. A
  home-directory or Homebrew install is one you can write, so declare it. A configuration or environment that names a
  Claude model, or an Anthropic or OpenRouter key or address, counts as Claude.
- A worker runs as the exact file that was checked, from a sealed copy when you can write to it (`$0` is then
  `/proc/self/fd/N`). A user-owned package tree is not pinned. Off Linux the file is checked again just before it starts,
  and a write can still land until the interpreter reads the file.
- This is a guard-rail against accidental Claude use, not a boundary: `OPENAI_BASE_URL`, `GOOGLE_GEMINI_BASE_URL` and
  similar routes are not judged. The full rules are in [ops-2](map/ops-2.md).

## The app

`sampo smith` on its own opens it: the project's task, queue, inbox and past runs. `sampo smith tui --tour` plays a
30-second guided run.

- `Enter` runs a task, `n` starts a request, `m` picks the runner, `d` shows the diff, `h` the past runs, `,` the settings
  and `?` the keys. `u` twice undoes a closed run.
- When a run stalls, `x` opens a live CLI with the task's brief. When you leave it, Smith runs the checks again.
- `sampo settings list` shows every setting, `sampo settings set motion reduced` changes one and `sampo settings undo`
  takes it back. Themes include one for colour-blind eyes and one with no colour.
- `sampo smith config` lists every Smith setting, its value and where it came from.
- A Python file in `~/.claude/sampo/tui/` adds a panel or a command. One that fails or is slow is switched off with a
  note.
- `[on]` in code.toml runs a command of yours when a run closes, blocks or needs you, with the event on stdin.

## The model layer

Some questions can go to a model: a request's type and size, whether two items are the same, whether a lead is real. A
fixed rule answers first, then a local model, then a cloud one, and never a cloud one from a sensitive project.

- A use starts in shadow: the rule decides and the model's answer is only logged. It goes live only by a decision that
  cites the exam run where it beat the rule.
- No Ward or evidence gate ever asks a model. The layer installs nothing.
- A server of yours goes in `$SAMPO_HOME/models.json` with `"own": true` and `key_env`, the name of the variable that
  holds its key. It is asked after the local servers and before the clouds, also by the model cards, and never for a
  sensitive project. `sampo doctor` lists what the layer can reach and which uses are live.

## Debug a local coding run

When a run has a deadline, Smith counts the time spent waiting for the workspace against the time left for a shell command. A command with no time remaining is skipped.

For a guided test after an edit, Smith prefers a check the worker can run. When all criteria use scripts stored in Smith’s private journal, it can suggest the project’s own regression command. That command supplies feedback. Smith still runs the original criteria through the evidence recorder. A worker permission error leaves the check unverified.

See [Measuring local coding and classification](local-capability.md) for reproducible attempts with raw traces, independent grading and a separate experiment for small Python packages.
