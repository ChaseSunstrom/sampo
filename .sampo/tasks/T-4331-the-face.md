---
id: T-4331
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4328, T-5282, T-5283, T-5284]
source: user
created: 2026-11-11T16:55:59Z
updated: 2026-11-26T01:50:48Z
parent: T-4236
inferred_deps: [T-3300]
inferred_why: T-3300: named in its request
big_branch: big/T-4331
big_cut: 3331b32be420208b344fc9058f7c63b7c1e19bef
batched_in: T-6732
---
# The face
## Raw request
> Milestone m4 of T-4236 (PROGRAMME 5 Surfaces: everything Sampo does is seen, live, and looks crafted): The face. Outcome: the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
## Interpretation
the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
This milestone is part of T-4236's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4331.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the website, logo, README and demo video are current and every claim on them is proved by a check (T-3300, T-3245)
- [ ] every README section and every site page names, in docs/proofs.json, the tests that prove its claims; a section or page with no entry, an entry for one that is gone, or a named test that does not exist fails naming it — verify with `python3 plugin/tests/run.py test_face_proofs`
- [ ] every sampo command a built site page shows parses against the real CLI, and every README link into the published site resolves to a file and anchor of a fresh build — verify with `python3 plugin/tests/run.py test_site_commands`
- [ ] the pane and statusline marks are the glyphs of design/sampo/logo/pane-glyph.txt, site/assets holds no old mark and no file nothing links, and each video or tour length the README states is within 5 s of its source — verify with `python3 plugin/tests/run.py test_face_media`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4331, then sampo big check T-4331  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:59Z created
- 2026-11-18T21:01:23Z slice: T-5032 README numeric claims test
- 2026-11-18T21:01:26Z slice: T-5035 site numeric claims test
- 2026-11-19T05:18:03Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:13:26Z big expand: c2=T-5282, c3=T-5283, c1=T-5284
- 2026-11-19T06:23:48Z expanded by the milestone planner workflow: c2=T-5282 c3=T-5283 c1=T-5284; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:48Z batched into T-6732
## Follow-ups captured
## Design
The face, finished: the README, the website, the logo on every surface and the demo videos say only current things, and each kind of claim on them has a check in the suite that fails when it drifts. Numbers, commands, paths, links, pictures, marks, video lengths and the prose of each section and page are all held by a test; the prose is held by a map from each section or page to the tests that prove it.
interface: docs/proofs.json is one JSON object with two keys, readme and site; readme maps each README.md ## heading and each <summary><b>title</b></summary> title to a list of proof ids; site maps each built page to a list of proof ids, keyed by its path in the build without .html: features/SLUG for each site/pages.py PAGES slug, plus the page kinds in PAGE_KINDS (index, features/index, genesis/index, cards, and stories/* and gallery/* once each for the generated case studies and the copied playbook examples)
interface: PAGE_KINDS lives in plugin/tests/test_site_commands.py (c2), whose one fresh build asserts every html page it writes is features/SLUG of a PAGES slug or one of PAGE_KINDS, so a new kind of page fails there; test_face_proofs (c1) imports it and builds nothing
interface: a proof id is module.Class.test_name of a module under plugin/tests, resolved statically (ast: the file, the class, the def), never imported or run by the map check; the suite running that test is the proof
decision: the map lives in docs/, not inside README.md or site/pages.py, so it never conflicts with lanes editing those files (T-3300, T-5032, T-5035)
decision: site command examples are judged by test_docexamples.check, one judge for the docs and the site, so a renamed verb or flag fails in both at once
decision: the logo has one home, design/sampo/logo; a surface carries it as a link, a byte-equal build copy or a glyph read from pane-glyph.txt, and every svg in site/assets outside diagrams/ is a link into design/sampo/logo
decision: site/assets/foreman.svg keeps its path for old pointers but becomes a link to design/sampo/logo/icon-16.svg, the file sampo.svg links to, instead of being deleted: T-4334 (Always current) keeps that path in its test_old_names inventory as the old-URL copy, and a symlink to its Sampo twin satisfies both plans; build.py line 808 still writes the same mark into the output
decision: a site/assets file is kept when it is a link into design/sampo/logo, a font licence beside its font (fonts/OFL-*.txt), or named by its path (assets/NAME or site/assets/NAME) in a site source, README.md, MASTER.md or a test under plugin/tests; a bare file name in a fixture string does not count (test_docs.py line 698 names a made-up poster.jpg URL)
decision: the published site is the build of main (.github/workflows/pages.yml runs python3 site/build.py _site on push to main), so a fresh build in a temp dir stands for it; no check calls a model or the network
decision: a check that finds a wrong doc line fails naming file:line; the fix goes in the doc or the code, never a wider exemption
relied on (done): T-4841 README audit fixes; T-4842 site counts from data and current names; T-3245 README figures, Sampo look and readme_figures.py --check; T-3989 recordings checked for retired names and stale depicted code; T-4008 live video re-recorded; T-3289 doc examples parse (test_docexamples.py, docs only, no site page); T-3522 README anchors (test_docs.py line 392, in-page anchors only); T-3287 docs --trace; T-3248 README diagrams (test_readme_diagrams, NAME.svg kept byte-equal to NAME-dark.svg); T-2850 and T-2753 logo system and the site wearing it (test_sampo_design, test_site_sampo)
relied on (in flight): T-5032 README numeric claims (test_readme_claims); T-5035 site numeric claims (test_site_claims, edits site/pages.py and site/build.py); T-5039 videos in step with their casts (test_recordings); T-4868 site stats and genesis refresh daily; T-3957 the recorder says Sampo and the rename scan covers demo/; T-5059 mods/foreman-ui becomes mods/sampo-ui (c3 reads kit.ts from either); T-3300 the claim-by-claim audit and its cold reads
note: external deps for the expand stage: c1 waits on T-5032, T-5035 and T-5039 (it names their test modules, which must exist for the static resolve); c2 waits on T-5035 (its lane edits site/pages.py, which c2 owns); c3 waits on none. c2 does not wait on T-4868: its lane diff touches rune, doctor, release, selfcheck, the design source page and their tests, no file c2 owns
note: c1 runs after c2 and c3 so the map can name test_site_commands and test_face_media and import PAGE_KINDS
note: T-4005 (captured: site/assets/poster.jpg orphaned) is delivered by c3; drop it when c3 lands
note: open: the map ties each section and page to the tests that pin its claims; it does not prove each prose sentence. T-3300 cold reads cover the prose once; a later reread is a new task
## Breakdown
[c1] Proof map: every README section and site page names the tests that prove it
type: FEATURE
tier: M
files: docs/proofs.json, plugin/tests/test_face_proofs.py
after: c2, c3
covers: 2
criterion: every README section and every built site page has an entry in docs/proofs.json naming at least one test that exists; a missing entry, an entry for a gone section or page, or an unknown test fails naming it :: python3 plugin/tests/run.py test_face_proofs
step: write plugin/tests/test_face_proofs.py first, red on an empty map: read README.md ## headings and summary titles, the site keys from site/pages.py PAGES slugs (features/SLUG) plus test_site_commands.PAGE_KINDS, and resolve each proof id with ast under plugin/tests; seed a gone section, a missing page and a made-up test id to see each fail by name
step: fill docs/proofs.json by reading each section and page against the tests that pin its claims (test_readme_claims, test_site_claims, test_recordings, test_docexamples, test_site_commands, test_face_media, test_docs, test_site, test_readme_figures, test_readme_diagrams and the per-page site tests)

[c2] Site commands parse and README links into the site resolve
type: FEATURE
tier: M
files: plugin/tests/test_site_commands.py, site/pages.py, site/index.html
covers: 3
criterion: every sampo command in a code or pre element of a freshly built site page parses with test_docexamples.check, every README link under the published site URL names a built file and an id that exists, and every built html page is features/SLUG of a PAGES slug or one of PAGE_KINDS :: python3 plugin/tests/run.py test_site_commands
step: write plugin/tests/test_site_commands.py: build the site once into a temp dir (setUpClass), unescape each page code and pre text, judge each sampo command with test_docexamples.check, map each README link under the site URL to its built file and anchor, and define PAGE_KINDS (index, features/index, genesis/index, cards, stories/*, gallery/*) with the test that every built html page falls under a PAGES slug or a kind; seed a made-up flag and a made-up anchor to see each fail
step: fix each command the CLI rejects in site/pages.py or site/index.html; a README link that does not resolve is fixed on the site side (a page or an id) or captured, since README.md belongs to other lanes

[c3] Logo and media claims current
type: FEATURE
tier: S
files: plugin/tests/test_face_media.py, site/assets/foreman.svg, site/assets/poster.jpg
covers: 4
criterion: the mod paneMark and the statusline MARK use pane-glyph.txt glyphs, every svg in site/assets outside diagrams/ is a link into design/sampo/logo, every other site/assets file is kept by the Design rule (a logo link, a font licence beside its font, or named by its path), and each N-second length README.md states for live.mp4 and the tour is within 5 s of live.cast and the tour length :: python3 plugin/tests/run.py test_face_media
step: write plugin/tests/test_face_media.py: the mod (mods/sampo-ui when present, else mods/foreman-ui) hooks/kit.ts paneMark and plugin/hooks/statusline MARK against pane-glyph.txt rest and turn; the site/assets rules; README length claims (the whole N-second run, an N-second guided run) against the last event of demo/live.cast and len(TOUR_RUN) times TOUR_GAP plus TOUR_HOLD in plugin/lib/sampo/smithtui.py; red today on foreman.svg (the hard-hat mark) and poster.jpg
step: replace site/assets/foreman.svg with a link to ../../design/sampo/logo/icon-16.svg (as sampo.svg is) and delete site/assets/poster.jpg (orphan since 2026-10-16, T-4005); check the build still writes assets/foreman.svg
## Integration
criterion: every face check passes together on the merged tree: the proof map, site commands and links, logo and media, README and site numbers, recordings, doc examples, README anchors and site links, diagrams, figures, the logo system and the site wearing it :: python3 plugin/tests/run.py test_face_proofs test_site_commands test_face_media test_readme_claims test_site_claims test_recordings test_docexamples test_docs test_readme_diagrams test_readme_figures test_sampo_design test_site_sampo
covers: 1
criterion: every README figure is current with its table and data :: python3 demo/readme_figures.py --check
covers: 1
## Children
c2 → T-5282  Site commands parse and README links into the site resolve  (block 57f08b3c)
c3 → T-5283  Logo and media claims current  (block 72aa1d9d)
c1 → T-5284  Proof map: every README section and site page names the tes…  (block 53451a6a)
