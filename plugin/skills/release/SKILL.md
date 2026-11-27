---
name: release
description: Use whenever you release or ship: gate the commit, bump the version, changelog, tag, publish.
---

# Sampo: release

The procedure is `../playbooks/references/release/release-and-changelog.md`; this is how Sampo runs it. A release is a task like any other (`/sampo:intake` if none is active), and publishing is outward and hard to undo.

The full steps, with each command and rule, are in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps only the step headings.

## Any project

`sampo release VERSION` runs the ritual as named steps with a checkpoint after each. `--dry-run` prints the plan, `--resume` continues, and `--push` pushes the branch and tag only with the task's publish grant.

1. **Clean tree, green gate** on the exact commit you tag: `sampo check` (no `--affected`), nothing uncommitted.
2. **Version** by the project's scheme; bump every place that carries it in one commit.
3. **Changelog**: Unreleased moved under the new version with today's date; one user-facing line per change.
4. **Push, tag and publish** only with the task's publish grant (`sampo ask ID publish`). No grant: stop at the local commit and tag, and say what is left.
5. **After the push**: `sampo ci-watch` follows the CI run; install the published artifact from scratch and record it as evidence.

## Sampo's own repo

`sampo release VERSION` runs check, bump, changelog, commit, release-check, canary, push and round close as named steps. `--dry-run`, `--resume` and `--abandon` work as above; `--ui V` is required when `mods/sampo-ui` changed; `--push` spends the active task's publish grant.

Never push to a remote or publish a package by hand to get around a refusal: report the refusal and what it needs.
