---
name: design-extract
description: DESIGN.md's token table from a repo's CSS custom properties, its contrast proved, or a light/dark palette from one seed colour (usage /sampo:design-extract [ui root | seed colour]).
argument-hint: "[ui root | seed colour]"
disable-model-invocation: true
---

# Sampo: design tokens

Three `sampo design` verbs, stdlib only, the same from Claude Code and a Smith (`sampo smith`) session. User-started (the skill listing has no room for another skill Claude starts itself); Claude reaches the verbs through the directions skill and the playbook `../playbooks/references/ui/type-and-colour.md`.

- `sampo design extract PATHS` writes the CSS custom properties and a tailwind.config's colours into the `## Tokens` section of `DESIGN.md`, with each role pair's WCAG contrast.
- `sampo design contrast TOKENS.css [fg/bg[:need[,dark need]] ...]` proves pairs in light and dark; it exits 1 on any failure.
- `sampo design palette SEED [--format css|dtcg|tailwind]` makes the roles in both themes from one colour; the export goes to stdout and the proof to stderr.

The full procedure, with every flag, file and rule, is in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps only the step headings.

1. A brief: writing `DESIGN.md` or a token file is an edit, so work inside a focused task.
2. Read `$ARGUMENTS`: a colour is a seed (step 4); a path is the UI root; none means the repo.
3. Extract: `sampo design extract <ui root>`, then read the table back; a FAIL pair is a finding.
4. No tokens yet, or a new palette asked for: `sampo design palette '<seed>'` into the token file the playbook names.
5. Prove it in CI: add `sampo design contrast <token file>` to the project's checks and record it as evidence.
6. No direction yet (`DESIGN.md` has no `## Direction` section): offer `/sampo:directions`.
