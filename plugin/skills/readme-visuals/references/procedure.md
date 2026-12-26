# Sampo: README visuals, the full procedure

Paths in this file are relative to the skill folder.

SKILL.md is the stub for this skill and names this file; the seven steps here are the whole procedure, one `##` section each.

A reader decides in seconds whether a project is for them, and words alone rarely carry it: they need to see the
product, how it works, and what it costs. So a README (or a docs or landing page) you write or rework gets figures
without anyone asking, and every figure is real: a screenshot of the running app, a diagram drawn from the code's own
parts, a chart of a measured number. The prose itself follows `../../write-docs/SKILL.md`; this skill is its pictures.

## 1. Plan the figures from the repo

`sampo readme plan` reads the routes, API, commands, entry points and services
and proposes each figure (kind, what it shows, where it goes); `--brief` writes the list into the active task.
Keep the ones a reader needs: the product first (top, under the title), then how it works, then what it costs.

## 2. Shoot the real app

`sampo readme shots --cmd "<start command>" --routes /,/settings` (or `--url` for one
already running; `--wait-for TEXT` when data loads late) starts it, waits until it answers, shoots each route at
desktop and phone width, light and dark, writes PNGs under docs/assets/screens/ and stops it. `--size WxH` sets the
desktop view (a tall board: 1440x1200), `--full` shoots the whole page below the fold, and `--fixture TEXT` names the
data the app was fed. Each shot's record (route, view size, the command that remakes it) lands in
docs/assets/screens/shots.json beside it, so a remake is a command. Seed realistic demo
data first: an empty screen sells nothing. A page whose text shows a private string (a home path, a private IP, an
internal host, an email, a token, the login) is refused and named; fix the data, or `sampo private add` a term
that is fine to show. The scan reads page text, not pixels: look at each shot before it ships.

## 3. Draw how it works

Write a spec and run `sampo readme diagram docs/assets/diagrams/architecture.json`: a dark
and a light SVG, laid out by rank (never by hand), in the repo's DESIGN.md or CSS tokens or the Board look, gated
by `sampo works check`'s source gates. Groups are the layers, nodes the real files, routes and services (a box
labelled "Backend" teaches nothing), edges what calls what; `"motion": true` makes the edges flow:
`{"title": "How it works", "groups": [{"id": "srv", "label": "Server", "sub": "FastAPI"}], "nodes": [{"id": "ui",
"label": "index.html"}, {"id": "api", "label": "app.py", "sub": "/api", "group": "srv"}], "edges": [{"from": "ui",
"to": "api", "label": "fetch"}]}`. A chart of measured numbers follows `../../playbooks/references/ui/data-viz.md`.
Mechanism panels of the repo's parts (a funnel, lanes, tanks, a file tree) are planned by `../../board-panels/SKILL.md`.
Every diagram and panel follows the Editorial diagram rules at the foot of this file.

## 4. Ship each figure dark and light

in a `<picture>` (the verbs print the snippet): the dark file in a
`<source media="(prefers-color-scheme: dark)">`, the light one in the `<img>`, which is also the fallback. Alt text
says what the figure shows ("The watch page: a video grid with download progress"), never "screenshot".

## 5. Check it all

`sampo readme check` holds every image to its file, its alt text, its dark/light pair, a size
budget (400 KB a PNG, 150 KB an SVG) and an SVG with no private text, and the prose to no wall of text (a
paragraph over 80 words, more than 3 prose paragraphs in a row, an opening over 120 words); exit 1 names each
problem by file or line. For the page's
look as a whole: `../../playbooks/references/ui/visual-qa.md`.

## 6. Inspect every figure

Open each one in both themes at the width a reader has: a cut label, an empty table or a
wrong theme passes every check above. Load the skill `sampo:show-it` and record the evidence.

## 7. Say it in the close

`sampo task finish ID --docs "README: <the figures added>"`.

## Editorial diagram rules

Step 3's spec follows these, in Claude Code and in a headless run alike. They are diagram-design's editorial rules
(cathrynlavery/diagram-design, MIT) fitted to `sampo readme diagram` and the panel kit.

1. **Draw only what a paragraph can't carry.** If a table or two sentences say it as well, write those instead.
2. **One message per diagram, said in its title:** "A request's path from the page to the database", not
   "Architecture".
3. **Real parts, each one idea.** Groups are the real layers, nodes the real files, routes and services; two nodes
   that always travel together are one node.
4. **Ranks read in call order:** left to right (`"direction": "LR"`, the default), top to bottom (`"TB"`) only for a
   pipeline down a narrow page. Edges are what calls what, each labelled with a verb of a word or two (`fetch`,
   `writes`, `polls`).
5. **Aim for about 9 nodes and 12 edges.** Past that, split it into an overview and a detail diagram: the verb
   accepts up to 80 nodes, but a reader takes in far fewer.
6. **Labels fit; type never shrinks.** A node label up to 36 characters, its sub up to 44, a group or edge label up
   to 28: longer is cut with "…", so shorten the name rather than lose its end. Never hand-edit a font size.
7. **No chrome.** No shadows, gradients, icons or a second accent hue: borders and hairlines carry the structure. No Mermaid block either: GitHub draws it in its own layout and colours, with no
   dark/light pair for `sampo readme check` to hold.
8. **Dark and light from one spec,** the same labels in both: after any change, run the verb again rather than edit
   one SVG.
9. **The still frame carries every fact.** `"motion": true` only shows the flow; it stops under reduced motion, so
   nothing is said by the animation alone.

**Which treatment.** `sampo readme diagram` draws flat: its figures take no treatment. Mechanism panels on a
prose-led page (a README, a docs or landing page) take `--treatment editorial` on `sampo panels render` or
`sampo panels sheet`: the accent rule along the top and the hairline along the foot that `_editorial` in
`plugin/lib/sampo/panels.py` draws. A panel inside a data-viz chart or a dashboard takes none (`flat`). A panel
never takes `shaded` (a shadow), and takes `sketch`, `isometric` or `blueprint` only when the repo's DESIGN.md asks
for that look.
