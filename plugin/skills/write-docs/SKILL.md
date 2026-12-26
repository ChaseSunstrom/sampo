---
name: write-docs
description: Use whenever you write or rework docs, a README or a how-to guide: task-first, examples that run.
---

# Sampo: write documentation

Start with `/sampo:intake` if the task has no brief. Use FEATURE or CLEAN for docs-only work.

1. **Check the code.** Use `sampo map` for entry points, `sampo sym PATH:NAME` for behavior and `--help` for flags.
   Read numbered lines with `sampo card call md-section path=FILE heading=TITLE`. Omit `heading` for the heading tree and line spans. Set `subsections=false` to stop at the first subheading.
2. **Write the page** by `../playbooks/references/context/docs.md`: the reader and outcome first, one kind of page per page, the common path first, numbered steps that each end in what you should see, plain words.
   **A README is scanned, never a wall of text.** Top: the name, one line on what it is, a figure, then install and
   the first command in ten lines or fewer; short sections under task headings below, depth on linked pages under
   docs/. The rules and limits for any prose (README, report, research note, CHANGELOG, close) are in
   `../playbooks/references/context/write-plainly.md`; `sampo readme check` names each wall of text by line: fix
   every one before the close.
3. **Show it.** A README, docs or landing page gets real figures (app screenshots, architecture and flow diagrams, dark and light): load: Skill sampo:readme-visuals (`sampo readme plan`); a diagram or dashboard of the repo's parts: `../board-panels/SKILL.md`.
4. **Run each command and code block.** Show actual output. Mark untested examples.
5. **Keep the repo's doc set fresh** (README, CHANGELOG, guides, MASTER). In `../playbooks/references/context/`: `living-docs.md`; a project instruction file (CLAUDE.md, rules) → `instruction-files.md`; a deck, report or status update → `decks-and-reports.md`.
6. **Check links, names and shape:** grep the repo for each renamed command or path, open each relative link, and
   run `sampo readme check` on each README you touched (figures and walls of text; exit 0 before the close).
7. **Say it in the close:** `sampo task finish ID --docs "<the pages changed>"` records the docs impact; `sampo check --affected --evidence ID` runs the repo's doc tests.
8. **Humanizer pass, before step 7.** Reread the prose once and cut the AI-writing tells: `references/humanizer.md` has each rule with a before and after. Then run `sampo readme check --prose PATH` on each page: it exits 1 until no listed phrase is left.
