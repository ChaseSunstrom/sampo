---
id: T-10144
type: FEATURE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T17:38:19Z
updated: 2026-12-04T00:51:02Z
asked: verbatim
rival_at: 2026-12-04T00:51:02Z
rival_split: true
---
# Showcase page: one-page scroll artifact of Sampo's whole architecture and pipeline…
## Raw request
> Showcase page: one-page scroll artifact of Sampo's whole architecture and pipeline (glass UI, animated logo, mermaid, real favourable numbers) to hand to people
## Interpretation
Reading 1 (chosen): the one-page scroll showcase of Sampo (glass UI, animated logo, mermaid, real favourable numbers) must cover every feature, not only the core loop: the multi-machine side (machine identity, fleet claims on a shared remote, remote control via serve, sessions bus, repo sync of briefs, session list across the device) and the multi-project and organization side (share lessons across projects, private terms, sensitive repos, agent integrations for Codex, Gemini CLI and opencode, MCP server, accounts pool and budgets), plus a command index that names every sampo verb. The first published version (10 sections, 16 diagrams, 244 modules) has no source in the repo, so the page source is rebuilt in the repo and published again. Reading 2 (ruled out): only append one multi-machine paragraph to the old artifact, because the user asked about all of the features and everything, and the old source is not recoverable to patch.
## Assumptions (confidence)
## Acceptance criteria
- [ ] docs/showcase/showcase.html exists as one self-contained page with a section for each feature group: core loop, multi-machine (machine identity, fleet claims, serve remote control, bus, repo sync), multi-project and organization (share, private terms, sensitive, agents, mcp, accounts pool), and a command index, and every verb listed by sampo help --all appears in it — verify with `python3 -m pytest plugin/tests/test_showcase.py -q`
- [ ] the page carries real numbers read from the repo (task, module and verb counts match the tree) and no private term (home path, hostname, personal name or email) — verify with `python3 -m pytest plugin/tests/test_showcase.py -q -k numbers_and_private`
- [ ] the page renders at 1280 and 400 px width in dark and light with no horizontal scroll and every mermaid block drawn, checked from screenshots — verify with `python3 -m pytest plugin/tests/test_showcase.py -q -k renders`
## Non-goals
## Approach (options → choice → why)
Option 1: hand-write one self-contained HTML page at docs/showcase/showcase.html (inline CSS, mermaid from a pinned CDN, animated SVG logo) with a feature-group section per subsystem and a command index, then a test that fails when a verb, feature group or numbers source is missing. likely outcome: full coverage, drift caught by the test, page is one file to publish. Option 2: use-what-exists: generate the page from site/build.py and the landing page data. likely outcome: reuses the numbers but the landing page is a github-pages site, not a hand-over scroll page, and it bakes in its own layout, so the multi-machine sections would need new build code anyway. Option 3: do-less: add one section to the published artifact only. fails if: the source is gone, so a patch means rewriting it blind, and the rest of the feature gaps stay. Option 4: generate the command index and module list from sampo help --all and plugin/lib at build time with a small script. fails if: it adds a build step the person handing the page out never runs; a checked-in page plus a drift test gives the same guarantee. Choice 1 (70%): a checked-in single HTML file plus a drift test is the simplest thing that stays complete.
## Risks and rollback
Risk: the page names a feature the code does not have, or leaves a verb out as the CLI grows; the drift test reads sampo help --all and the tree, so both turn it red. Risk: private terms leak into the page; the test scans for home paths, hostnames and emails. Risk: mermaid or fonts fail to load offline; the test checks the drawn SVGs. Rollback: the page is one new file plus one test; revert that commit, and the earlier published artifact version stays at its link.
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_showcase.py first (red): section ids for each feature group, every sampo help --all verb present, counts equal the tree, private-term scan, headless render at two widths and both themes with mermaid drawn  <- CURRENT
2. [ ] Read the code for each multi-machine and organization feature (fmfleet, fmclaims, fmserve, fmbus, fmsync, machine, share, private, agents, mcp, accounts pool) so the page states what each really does, with real numbers from sampo status and the tree
3. [ ] Build docs/showcase/showcase.html: glass UI, animated logo, one mermaid diagram per group, command index of every verb; make the test green and fix what the screenshots show
4. [ ] Publish the page as the artifact at the existing link (task allow publish), then note the version in the task log
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T17:38:19Z created
- 2026-12-02T19:56:43Z published: https://claude.ai/artifact/4xEt2scZoqLxesd2wwknyX (v1, 2026-12-02): 10 sections, 16 mermaid diagrams, all 244 modules named once (checked against the module list), private-term grep clean, QA'd at 1280 and 400 px in dark and light with mermaid 11.4.1; source in the session scratchpad (head.html + logo + tail.html)
- 2026-12-03T19:04:49Z guard authorization added: publish
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Build a portable one-page HTML artifact (e.g. `site/showcase.html` or `design/sampo/index.html`) that people can open without running `fm`, with glass UI, animated logo, Mermaid, and favourable numbers.
- Refresh an existing showcase/design file (`design/sampo/index.html`, `design/site/12-forge-illustrated/index.html`) into a single scroll page rather than create a new app under `mods/sampo-ui` or `plugin/templates/web/index.html`.
- Make the page source-derived: architecture/pipeline labels come from `plugin/lib/sampo/core.py`, `lanes.py`, `hooks.py`, `fmguard.py`, and `cli.py`, while evidence numbers come from the listed gates.
- Treat “real favourable numbers” as sampled local gate outputs from `plugin/tests/bench_hooks.py`, `e2e/roundtrip.py`, `workflowlint.py`, `pytest`, and `fm replay`, not permanent SLAs or production benchmarks.
Approaches:
- Create a standalone `site/showcase.html` (or edit `design/sampo/index.html`) with scroll sections: hero/logo, architecture, pipeline, evidence, usage; reuse glass styling from `design/site/12-forge-illustrated/index.html` and animate the logo with CSS/SVG.
- Generate Mermaid from code: use `plugin/lib/sampo/lanes.py`/`core.py` for stage/lane names, `hooks.py`/`fmguard.py` for guard/hook behaviour, and `plugin/bin/fm`/`plugin/lib/sampo/cli.py` for entrypoints; avoid using the 10k-file map as the architecture.
- Run the gate set to collect numbers: `python3 plugin/tests/bench_hooks.py --runs 20`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 -m pytest -q`, plus `fm replay`; insert pass counts, runtime percentiles, and lint status into a metrics table with …
- Keep it hand-off friendly: inline or vendor Mermaid, keep the page self-contained under `site/` or `design/sampo/`, and add a footer stating source commit and that numbers are from a local favourable sample run.
Failure modes:
- External `mermaid` CDN or remote fonts break offline `file://` viewing; vendor `mermaid.min.js`/assets or pre-render diagrams to SVG in `site/assets/`.
- Numbers from `plugin/tests/bench_hooks.py --runs 20` vary by machine/run; label them as local sample, include timestamp/commit, and do not present them as guaranteed performance.
- A diagram built from `plugin/` directory names can misstate Sampo’s runtime flow; validate the Mermaid pipeline against `plugin/lib/sampo/lanes.py`, `hooks.py`, `fmguard.py`, `fm replay`, and `plugin/tests/e2e/roundtrip.py`.
- Glass UI + animated logo can hide content or slow scroll; scope `backdrop-filter` to hero, honour `prefers-reduced-motion`, and ensure Mermaid labels remain legible on narrow screens.
## Dissent
- [ ] rival reading: Refresh an existing showcase/design file (`design/sampo/index.html`, `design/site/12-forge-illustrated/index.html`) into a single scroll page rather than create a new app under `mods/sampo-ui` or `plugin/templates/web/index.html`.
- [ ] rival reading: Make the page source-derived: architecture/pipeline labels come from `plugin/lib/sampo/core.py`, `lanes.py`, `hooks.py`, `fmguard.py`, and `cli.py`, while evidence numbers come from the listed gates.
- [ ] rival reading: Treat “real favourable numbers” as sampled local gate outputs from `plugin/tests/bench_hooks.py`, `e2e/roundtrip.py`, `workflowlint.py`, `pytest`, and `fm replay`, not permanent SLAs or production benchmarks.
- [ ] rival approach: Create a standalone `site/showcase.html` (or edit `design/sampo/index.html`) with scroll sections: hero/logo, architecture, pipeline, evidence, usage; reuse glass styling from `design/site/12-forge-illustrated/index.html` and animate the logo with CSS/SVG.
- [ ] rival approach: Generate Mermaid from code: use `plugin/lib/sampo/lanes.py`/`core.py` for stage/lane names, `hooks.py`/`fmguard.py` for guard/hook behaviour, and `plugin/bin/fm`/`plugin/lib/sampo/cli.py` for entrypoints; avoid using the 10k-file map as the architecture.
- [ ] rival approach: Run the gate set to collect numbers: `python3 plugin/tests/bench_hooks.py --runs 20`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 -I plugin/lib/sampo/workflowlint.py`, `python3 -m pytest -q`, plus `fm replay`; insert pass counts, runtime percentiles, and lint status into a metrics table with …
- [ ] rival approach: Keep it hand-off friendly: inline or vendor Mermaid, keep the page self-contained under `site/` or `design/sampo/`, and add a footer stating source commit and that numbers are from a local favourable sample run.
