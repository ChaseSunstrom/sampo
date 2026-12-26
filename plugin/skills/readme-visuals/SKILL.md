---
name: readme-visuals
description: "Use whenever a README or docs page is drafted or reworked: screenshots, SVG diagrams, dark+light."
---

# Sampo: README visuals

Start with `sampo visuals ROOT --no-shots` to draw and check figures. Use
`sampo visuals ROOT --into README.md` to place them between markers or
`sampo visuals check ROOT` for a read-only check. Without `--no-shots` a found start command
runs, only in the trusted project you are in; elsewhere it is named.
Use `--cmd` or `--url` only with permission. Existing specs and screenshots
stay without `--force`. Review every image before publishing.

For individual changes use `sampo readme draft`, `sampo panels plan ROOT` or
`sampo panels render docs/assets/panels/panels.json`.

Include real figures whenever you write or rework a README, docs or landing page.
Use `../write-docs/SKILL.md` for the prose. Read `references/procedure.md` before starting
for all flags and the diagram spec. When resuming after a compaction, read your step's
`##` section again (`grep -n '^## '` lists headings).

1. **Plan from the repo.** `sampo readme plan` suggests figure types, subjects and placement.
   Add `--brief` to record them in the active task. Show the product first, then how it works and what it costs.
2. **Capture the running app.** Seed realistic demo data. Use
   `sampo readme shots --cmd "<start command>" --routes /,/settings` for desktop and phone in light and dark.
   Fix any private text the capture refuses and inspect the pixels yourself.
3. **Draw how it works.** Follow the procedure's Editorial diagram rules (one message, about nine nodes, no shadows or Mermaid).
   Group real files and services by layer. Render the spec with
   `sampo readme diagram docs/assets/diagrams/architecture.json` for two SVGs laid out by rank.
   Use `../playbooks/references/ui/data-viz.md` for measured charts and `../board-panels/SKILL.md` for mechanisms.
4. **Publish both themes** in a `<picture>` with alt text describing the figure's content. Avoid generic labels like "screenshot".
5. **Check** with `sampo readme check` for missing files, alt text, theme pairs, oversized images and walls of text.
   Review the page against `../playbooks/references/ui/visual-qa.md`.
6. **Inspect every figure** in both themes before closing. Load the skill `sampo:show-it` and record the evidence.
7. **Report** with `sampo task finish ID --docs "README: <figures added>"`.
