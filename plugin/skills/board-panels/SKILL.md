---
name: board-panels
description: "Use whenever a diagram, dashboard or architecture overview is drawn: panels of the repo's parts."
---

# Sampo: board panels

Start with `sampo visuals ROOT --no-shots` to draw and check figures. Use
`sampo visuals ROOT --into README.md` to place them between markers or
`sampo visuals check ROOT` for a read-only check. Without `--no-shots` a found start command
runs, only in the trusted project you are in; elsewhere it is named.
Use `--cmd` or `--url` only with permission. Existing specs and screenshots
stay without `--force`. Review every image before publishing.

For one diagram use `sampo readme draft` and `sampo readme diagram docs/assets/diagrams/flow.json`.
For a diagram, dashboard or architecture overview in a README, docs, app or report, plan from
the repo and always check the result. Use real components and measurements.

1. **Plan.** `sampo panels plan ROOT --out docs/assets/panels/spec.json` cites each part's file,
   scanning services, routes, queues, jobs, stores, tests and deployments.
   Use `--json` to see omissions and reasons. If no parts exist, draw nothing.
   `sampo panels kinds` explains the choices. Use `arch` for connections, `funnel` for jobs entering a queue,
   `lanes` for CI stages, `filetree` for stores and entry files, `terminal` for commands and tests,
   and `tanks` for compose services or build stages.
2. **Edit.** Keep useful panels and shorten titles and `foot` lines. Open any part you add
   (`sampo sym PATH:NAME`). Cite each scanned count or measured number in its `foot`.
3. **Render.** `sampo panels render docs/assets/panels/spec.json` prints `<picture>` snippets for dark and light
   SVGs in repo colours. Choose `--style board|blueprint|paper`. Optional `--treatment NAME` applies sketch,
   isometric, blueprint, flat, editorial or shaded to all panels. It excludes plan, kinds, sample,
   `--html` and `--term`. Correct the spec for any kit limit or private text refusal. Keep checks intact.
4. **Check.** `sampo readme check` verifies files, alt text, theme pairs and size. Inspect each SVG for real
   names, clipping and crowding. Follow `../playbooks/references/ui/visual-qa.md`.
5. **Capture and inspect** the page in both themes with `sampo readme shots --cmd "<start command>" --routes /`
   (step 2 of `../readme-visuals/SKILL.md`).
6. **Report** with `sampo task finish ID --docs "panels: <diagrams added and where>"`.

For prose use `../write-docs/SKILL.md`, for README figures `../readme-visuals/SKILL.md` and
for charts of measurements `../playbooks/references/ui/data-viz.md`.
