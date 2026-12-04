---
id: T-7902
type: FEATURE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T07:33:06Z
updated: 2026-12-04T00:56:36Z
asked: verbatim
rival_at: 2026-12-04T00:56:36Z
rival_split: true
---
# UI effect cards and runnable templates in the style of award-level creative-coding…
## Raw request
> FEATURE: UI effect cards and runnable templates in the style of award-level creative-coding sites, as the user asked (reel: ten sites credited offbrand.studio, a racing driver's site, shopify editions, jhey.dev, lusion, joshpuckett.me; tags #threejs #creativecoding). Only original implementations of each technique, never a copy of any site's look, assets or name. Effect families, each one card in plugin/skills/playbooks/references/ui (INDEX.md, motion.md, interaction.md, scene-3d.md, scrollytelling.md) plus one self-contained template under ui/templates/ (only scene.html exists today) and one entry on a gallery page: WebGL fluid or ink cursor trail; a 3D object hero that turns with scroll and the pointer (three.js, as scene-3d); a shader image reveal and distortion on hover; scroll-driven CSS animation (animation-timeline view/scroll) with fallback; View Transitions page morphs; text scramble, split-letter and variable-font weight waves; magnetic buttons and a spring-physics cursor; a spotlight or glow border card that follows the pointer; 3D tilt cards with parallax layers; an infinite marquee and kinetic type; a particle field that forms words or logos; noise gradient and mesh-gradient backgrounds; horizontal scroll sections pinned to scroll; a bento grid with micro-interactions; a sticky stack card deck; liquid-glass and refraction panels; a cursor-reactive dot grid; an SVG path draw and morph; a page-load intro sequence. Each one honours prefers-reduced-motion, runs at 60 fps on an integrated GPU, works in dark and light, and is checked with the visual QA (screenshots at 400 px and desktop). Ties to T-7899 (hero sections).
> CONTEXT: user, 2026-11-29 01:3x: 'As part of the UI cards and templates and what not, can you add these (and way more that are really cool like them)' with an Instagram reel of ten showcase sites; the video itself could not be read, only its caption and tags.
> DONE-WHEN: every family has a card and a runnable template, the gallery page shows each one live, and a library test fails when a template is missing its card, a reduced-motion path or a theme :: python3 plugin/tests/run.py test_ui_templates
## Interpretation
Reading 1 (chosen): grow the UI playbook library with 20 original effect families (fluid cursor trail, 3D scroll hero, shader hover reveal, scroll-driven CSS, View Transitions morph, text scramble and variable-font waves, magnetic buttons and spring cursor, spotlight border card, 3D tilt cards, marquee and kinetic type, particle words, noise and mesh gradients, pinned horizontal scroll, bento grid, sticky card stack, liquid-glass panel, reactive dot grid, SVG draw and morph, page-load intro): each is a card (a section in motion.md, interaction.md, scene-3d.md or scrollytelling.md, listed in INDEX.md), one self-contained runnable template under references/ui/templates/, and one tile on a new effects gallery page, with a library test that fails when a template lacks its card, a reduced-motion path or a theme. Reading 2 (ruled out): copying the look, assets, names or code of the credited showcase sites, because the request says original implementations of each technique only. Reading 3 (ruled out): one mega-card or a hosted gallery that loads three.js or fonts from a CDN, because the library rule is that a template loads nothing from another host (test_site_gallery) and the gallery must show each one live.
## Assumptions (confidence)
## Acceptance criteria
- [ ] each template and card is an original implementation: none names or links a credited showcase site, its brand or its assets, and each card states the technique in its own words (test_originality) — verify with `python3 plugin/tests/run.py test_ui_templates -k originality`
- [ ] the four WebGL templates (fluid cursor trail, 3D object hero that turns with scroll and the pointer, shader image reveal on hover, particle words) keep scene.html's survival clauses (a poster and text twin, context-loss handling, no frames offscreen or in a hidden tab, devicePixelRatio cap) and the hero reads both scroll and pointer (test_webgl_survival) — verify with `python3 plugin/tests/run.py test_ui_templates -k webgl`
- [ ] every one of the 20 families has a card in a ui playbook, a self-contained template under references/ui/templates/ that passes sampo new check, loads nothing from another host and carries a prefers-reduced-motion path and light and dark themes, and one tile on the built effects gallery page; the test fails when any is missing — verify with `python3 plugin/tests/run.py test_ui_templates`
- [ ] the existing one-example-per-playbook gallery and the playbook index checks stay green — verify with `python3 plugin/tests/run.py test_site_gallery test_playbook_check`
- [ ] the playbook library check passes with the new cards listed in INDEX.md — verify with `sampo check playbooks`
## Non-goals
## Approach (options → choice → why)
Option 1: a data-driven family manifest in a new test (slug, card file, heading) as the single list; each family is effect-SLUG.html under references/ui/templates/ plus a '### Card' section carrying a 'Template:' line; the site builder gains an effects page that copies every effect-*.html to gallery/effects/ and embeds each live in a sandboxed iframe tile. likely outcome: green test, one place to add a family, reuses the existing gallery build path. Option 2: use-what-exists: extend the one-per-playbook Example: gallery in site/pages.py. likely outcome: breaks the test that says one gallery card per playbook and cannot hold 20 effects, so it only works for 5. Option 3: do-less: cards only, no live templates or gallery. fails if: the request is read at all, since it asks for runnable templates, a live gallery page and a failing test. Option 4: pull in three.js and ogl from a CDN for the WebGL families. fails if: the no-outside-host rule and offline gallery build reject it; use raw WebGL2 (as templates/scene.html does) and describe the three.js route in the card. Choice 1 (80%): one manifest-driven test plus one effects gallery page keeps additions cheap, honours every rule the library already enforces, and lets the builder land the families in waves (each wave green on its own).
## Risks and rollback
Risks: a template that burns an integrated GPU (cap devicePixelRatio, pause offscreen and in hidden tabs, as templates/scene.html does); the gallery's live iframes making the page heavy (lazy-load, sandbox, pause on reduced motion); a family quietly copying a showcase site (the originality test and no outside host); View Transitions and animation-timeline missing in some browsers (each card ships a fallback). Rollback: the work is additive files (templates/effect-*.html, a test, one gallery page, card sections), so reverting the merge removes it and leaves the existing one-example-per-playbook gallery untouched.
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_ui_templates.py first (red): the 20-family manifest, and per family the card heading, the Template line, new.check clean, no outside loads, a prefers-reduced-motion rule, light and dark colour handling, a gallery tile in a built site; keep the 'one gallery card per playbook' invariant in test_site_gallery intact.  <- CURRENT
2. [ ] Wire the effects gallery: site/pages.py and site/build.py copy each references/ui/templates/effect-*.html to gallery/effects/NAME.html and render a feature page with one live iframe tile per effect (title, the technique, a link to its card); add the page to the features index.
3. [ ] Wave A, motion and type: scroll-driven CSS with fallback, View Transitions morph, text scramble and split-letter and variable-font weight waves, infinite marquee and kinetic type, page-load intro, SVG path draw and morph; cards in motion.md, one template each.
4. [ ] Wave B, pointer: magnetic buttons and spring cursor, spotlight glow border card, 3D tilt cards with parallax layers, cursor-reactive dot grid, bento grid micro-interactions, liquid-glass panel; cards in interaction.md.
5. [ ] Wave C, scroll and layout: horizontal scroll sections pinned to scroll, sticky stack card deck, noise and mesh gradient backgrounds; cards in scrollytelling.md and composition.md.
6. [ ] Wave D, WebGL in raw WebGL2 (no CDN), keeping scene.html's survival clauses: fluid or ink cursor trail, 3D object hero turning with scroll and pointer, shader image reveal and hover distortion, particle field forming words; cards in scene-3d.md that also show the three.js route.
7. [ ] List every card in INDEX.md, add a CHANGELOG line, run sampo check playbooks, the new test and test_site_gallery in the foreground, and screenshot each template at 400 px and desktop with the visual QA playbook, fixing empty slots, cut text and overlap.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T07:33:06Z created
- 2026-12-03T19:07:41Z set tier=L
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A library expansion in `plugin/skills/playbooks/references/ui`: about 18 families (the semicolon list), each getting one card, one self-contained template in `ui/templates/` and one live gallery entry, plus `plugin/tests/test_ui_templates.py` enforcing card, reduced-motion path and theme. This is t…
- "Each one card in (INDEX.md, motion.md, …)" could mean each family is a section inside those existing files rather than a new card file per family. This changes what the test treats as "its card".
- "And way more that are really cool like them" asks for families beyond the list. The listed set is the floor, and extras must meet the same card, template, gallery and test bar.
- A showcase reading: one flashy award-style page or hero set (tied to T-7899) that demonstrates the effects. This is the least likely, because the request asks for reusable cards and templates.
Approaches:
- A manifest-driven library: one list mapping family → card anchor → `ui/templates/<family>.html`. The gallery is generated from it and iframes each template, and `test_ui_templates` checks both directions (no orphan template, card or entry). Templates stay the single source of truth.
- Hand-written, fully standalone HTML per family with inline CSS and JS, and a static hand-maintained gallery. The test globs `ui/templates/*.html` and parses markers. It is simpler, but the gallery can drift.
- A shared runtime (theme tokens, reduced-motion switch, visibility and rAF loop, WebGL setup) authored once and inlined into each template by a build step, so every file is still self-contained. A freshness test catches stale inlining.
- Dependency policy: raw WebGL2, Canvas and CSS everywhere, with three.js only for the 3D hero, loaded the way `ui/templates/scene.html` already does it. Check that file first and reuse its conventions, and reuse or extend it for the hero instead of making a duplicate.
Failure modes:
- `test_ui_templates` passes on string presence: a `prefers-reduced-motion` media query that never stops the rAF, WebGL or three.js loop, or a `prefers-color-scheme` rule that canvas and shader colours ignore. JS needs `matchMedia`, a live change listener and a static fallback frame. The test should …
- The gallery runs about 18 live templates at once: it hits the browser's WebGL context limit (about 16), loses contexts and misses 60 fps. Offscreen iframes need to be unloaded or paused. A gallery that iframes `ui/templates/` by relative path can also break wherever it is published (`site/` versus …
- Visual QA gives false results: headless screenshots show blank WebGL, a pre-intro frame or an unscrolled state for pinned and sticky sections. At 400 px or on touch, pointer effects (cursor trail, magnetic, tilt, spotlight) show nothing, and horizontal pinning overflows. `animation-timeline` and Vi…
- "Self-contained" or "original" is broken: CDN imports, remote fonts (the variable-font wave needs a font axis that exists offline) or images for the reveal, or copied shader code (common fluid solvers and noise functions) without a licence. Showcase site names, looks or assets leaking into cards or…
## Dissent
- [ ] rival reading: "Each one card in (INDEX.md, motion.md, …)" could mean each family is a section inside those existing files rather than a new card file per family. This changes what the test treats as "its card".
- [ ] rival reading: "And way more that are really cool like them" asks for families beyond the list. The listed set is the floor, and extras must meet the same card, template, gallery and test bar.
- [ ] rival reading: A showcase reading: one flashy award-style page or hero set (tied to T-7899) that demonstrates the effects. This is the least likely, because the request asks for reusable cards and templates.
- [ ] rival approach: A manifest-driven library: one list mapping family → card anchor → `ui/templates/<family>.html`. The gallery is generated from it and iframes each template, and `test_ui_templates` checks both directions (no orphan template, card or entry). Templates stay the single source of truth.
- [ ] rival approach: Hand-written, fully standalone HTML per family with inline CSS and JS, and a static hand-maintained gallery. The test globs `ui/templates/*.html` and parses markers. It is simpler, but the gallery can drift.
- [ ] rival approach: A shared runtime (theme tokens, reduced-motion switch, visibility and rAF loop, WebGL setup) authored once and inlined into each template by a build step, so every file is still self-contained. A freshness test catches stale inlining.
- [ ] rival approach: Dependency policy: raw WebGL2, Canvas and CSS everywhere, with three.js only for the 3D hero, loaded the way `ui/templates/scene.html` already does it. Check that file first and reuse its conventions, and reuse or extend it for the hero instead of making a duplicate.
