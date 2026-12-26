# Local settings

Run `sampo config list` in a Sampo checkout. The catalogue covers what a project can set: spending, risk, autonomy, the drive, builders, checks and the switches with a verb of their own (`project.*`, `checks.*`, `loop.*`, `tasks.*`), which are shown here and changed by the verb that their help names. Switches read only from the environment (`SAMPO_X`) are not in it yet. Use `--json` on any command. The following examples only read state.

```sh
sampo config list budget
sampo config get budget.run
sampo config explain budget.stop_percent --task T-42
sampo config diff
sampo config check
sampo config history budget.day --limit 10
sampo config presets
sampo config preset frugal --layer machine --dry-run
```

## What the values mean

Task, project, organization and machine values take precedence in that order. The default applies if no layer sets a value. `diff` compares the selected value with that default. `explain` includes layer values and any pin conflict. `check` validates the selected stores and registered values, including hidden layers. It does not certify every project or detect every kind of corrupt native state.

**Stored only** means a layer records the value but the running system still uses its native store. Daily and per-command caps use machine storage. The weekly stop uses project storage. Task files are indexed by task ID across the machine, so two projects can refer to the same task settings. Use distinct IDs. Organization storage is local. A pin binds settings API writes and leaves earlier values in place.

## Edits and recovery

Edits require `--layer machine|project|org|task`. Supply `--org NAME` for an organization or `--task T-42` for a task. Project commands use the current project unless selected with `-p SLUG`. Use `set KEY VALUE` or `unset KEY`, optionally with a short public `--why`. Do not enter private data. Live autonomy, drive, risk and horizon edits use their dedicated commands. Increasing a live cap or weekly stop requires the corresponding budget command and reason.

Preview a preset first. The preview lists proposed changes, skipped keys, storage-only values and controls that require separate commands. Omit `--dry-run` to apply a supported preset. Check each result because a refused key can be skipped. The history records each applied change under one batch. It does not include unrelated native command edits.

Review `history` before `undo [KEY] --layer LAYER`. Undo checks the newest pending entry against the requested destination. An optional key limits reversal to that key. Omitting it selects the whole latest pending batch. If the value changed independently or restoring it would raise a limit, undo refuses. A disk error can leave a partial write. Inspect the files and history before any further edits.

## Local settings page

Run `sampo config serve` from a terminal to open a local settings server. Follow the single-use link it prints on this machine. Use the search box to filter by name or description. The page shows the selected value, default and source. For a specific project pass `-p SLUG`. Edit forms are limited to the backing stores for machine caps and the project weekly stop. Changes are logged as settings page edits. Stop the server with Ctrl-C.
