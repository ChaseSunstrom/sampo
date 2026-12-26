# Sampo: the names, the design, the repo profile

Sampo is the discipline layer for coding agents. It plans before it edits, proves its work, and runs a queue through
headless builders, a review pilot and a merge train that lands on main. The [README](README.md) shows how to use it; this
page holds what every part of it shares. It was formerly called Foreman. The prompt that renamed it is in this file's
history.

## The names

| Name | What it is | Command | Before |
|---|---|---|---|
| **Sampo** | the plugin, the harness and the product | `sampo` | Foreman, `fm` |
| **Smith** | the task loop: plan, build, prove | `sampo smith` | `code` |
| **Rune** | the prompt tower that writes itself toward a goal | `sampo rune` | Genesis |
| **Kalevala** | one Rune tower per aspect, run together | `sampo kalevala` | |
| **Moons** | the catalogue of big ideas | `sampo moons` | moonshots |
| **Louhi** | the exam | `sampo louhi` | `exam` |
| **Underworld** | the ledger of what can't be done yet | `sampo underworld` | not-yet |
| **Ward** | the guard | `sampo ward` | `guard` |

The myth behind them is told once, in the README. Everything a user already has keeps working: the `fm` command, the old
verbs, `FOREMAN_*` variables, plugin ids that end in `@foreman`, and old commit trailers. `sampo migrate` moves an old
install, and `sampo migrate --undo` puts it back.

## Design

An ancient forge that is also a precise machine: carved runes, hot metal and one star, with type as crisp as a terminal.
Never generic fantasy, never a generic web app.

- **One source.** Colours, type and motion live in `design/sampo/tokens.json`. The site, the pane, the status line, the
  Smith app, the diagrams and the share images read them. The glass of the Factory and the site is one set of tokens too,
  in `plugin/web/factory/design/tokens.json`.
- **The logo** has one home, `design/sampo/logo/`: the full mark, an icon that survives 16 px, a one-colour version, the
  wordmark, an animated version and its still.
- **Every page** loads nothing from another host, works without JavaScript, has a light and a dark theme, reads down to
  320 px and by keyboard, meets WCAG AA and has a still for each animation.
- **Checked by eye.** A visible change is shot at desktop and phone size in both themes (`sampo shot`), and somebody looks
  at the pictures.

[DESIGN.md](DESIGN.md) holds the working rules for dashboards.

## The repo automation profile

A repo tells Sampo what it can't know in `.sampo/automations.toml`: the test command, which tests a file affects, build and
cache folders, a lane's setup and teardown, extra gate commands. Each `[[entry]]` has a `point`, a `run` (or `paths`), a
`dry_run` and the `inputs` it depends on.

- **Drafted, not trusted.** `sampo automations draft` has a model fill an entry in. Nothing from the file runs, the dry run
  included, until a person types `sampo automations trust` in their own terminal. No agent can.
- **You see what you trust.** It shows the file's exact text, stamps that text and no other, and refuses an entry with
  hidden characters. Every command also passes the Ward.
- **The dry run comes first.** It must pass before Sampo uses the entry; its verdict is kept until its inputs or its command
  change.
- **A broken entry** falls back to Sampo's default and only that entry is drafted again, three times at most.
- `sampo automations show --coverage` lists what each point does and which points nothing reads yet.
