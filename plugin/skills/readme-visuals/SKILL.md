---
name: readme-visuals
description: "Use whenever a README or docs page is drafted or reworked: app screenshots, SVG diagrams, dark+light."
---

# Sampo: README visuals

A reader decides in seconds whether a project is for them, and words alone rarely carry it. So a README (or a docs or landing page) you write or rework gets figures without anyone asking, and every figure is real: a screenshot of the running app, a diagram drawn from the code's own parts, a chart of a measured number. The prose follows `../write-docs/SKILL.md`; this skill is its pictures.

The full procedure, with every flag and the diagram spec, is in `references/procedure.md`. Read it before any step, and after a compaction, re-read only your step's `##` section (`grep -n '^## '` lists them): this stub keeps only the step headings.

1. **Plan the figures from the repo**: `sampo readme plan` proposes each figure (kind, what it shows, where it goes); `--brief` writes the list into the active task. The product first, then how it works, then what it costs.
2. **Shoot the real app**: `sampo readme shots --cmd "<start command>" --routes /,/settings`, desktop and phone, light and dark. Seed realistic demo data first. A page showing a private string is refused and named; look at each shot before it ships.
3. **Draw how it works**: a spec, then `sampo readme diagram docs/assets/diagrams/architecture.json` for a dark and a light SVG, laid out by rank. Groups are the layers, nodes the real files and services. A chart of measured numbers follows `../playbooks/references/ui/data-viz.md`; mechanism panels follow `../board-panels/SKILL.md`.
4. **Ship each figure dark and light** in a `<picture>`, with alt text that says what the figure shows, never "screenshot".
5. **Check it all**: `sampo readme check` holds every image to its file, alt text, dark/light pair and size budget, and the prose to no wall of text. For the page's look: `../playbooks/references/ui/visual-qa.md`.
6. **Look at every figure** before the close: load: Skill sampo:show-it (open each shot, both themes, put the proof in the evidence).
7. **Say it in the close**: `sampo task finish ID --docs "README: <the figures added>"`.
