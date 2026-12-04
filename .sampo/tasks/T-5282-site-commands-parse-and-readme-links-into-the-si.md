---
id: T-5282
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_site_commands.py, site/pages.py, site/index.html]
depends_on: [T-5035]
source: user
created: 2026-11-19T06:13:26Z
updated: 2026-11-25T17:42:28Z
parent: T-4331
big_key: c2
big_sig: 57f08b3c
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5282
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-25T17:15:51Z
plan0_scope: [plugin/tests/test_site_commands.py, site/pages.py, site/index.html]
review_tree: 9f025fabbcef
changes_asked: a56a7625442898b34
changes_asked_at: 2026-11-25T17:22:26Z
changes_asked_tree: 9f025fabbcef
ptier: trivial
ptier_why: tests only
verified: strong
---
# Site commands parse and README links into the site resolve
## Raw request
> Child c2 of T-4331 (The face): Site commands parse and README links into the site resolve
## Interpretation
T-4331's Design, the interfaces this child touches:
- interface: docs/proofs.json is one JSON object with two keys, readme and site; readme maps each README.md ## heading and each <summary><b>title</b></summary> title to a list of proof ids; site maps each built page to a list of proof ids, keyed by its path in the build without .html: features/SLUG for each site/pages.py PAGES slug, plus the page kinds in PAGE_KINDS (index, features/index, genesis/index, cards, and stories/* and gallery/* once each for the generated case studies and the copied playbook examples)
- interface: PAGE_KINDS lives in plugin/tests/test_site_commands.py (c2), whose one fresh build asserts every html page it writes is features/SLUG of a PAGES slug or one of PAGE_KINDS, so a new kind of page fails there; test_face_proofs (c1) imports it and builds nothing
- decision: the map lives in docs/, not inside README.md or site/pages.py, so it never conflicts with lanes editing those files (T-3300, T-5032, T-5035)
- relied on (in flight): T-5032 README numeric claims (test_readme_claims); T-5035 site numeric claims (test_site_claims, edits site/pages.py and site/build.py); T-5039 videos in step with their casts (test_recordings); T-4868 site stats and genesis refresh daily; T-3957 the recorder says Sampo and the rename scan covers demo/; T-5059 mods/foreman-ui becomes mods/sampo-ui (c3 reads kit.ts from either); T-3300 the claim-by-claim audit and its cold reads
- note: external deps for the expand stage: c1 waits on T-5032, T-5035 and T-5039 (it names their test modules, which must exist for the static resolve); c2 waits on T-5035 (its lane edits site/pages.py, which c2 owns); c3 waits on none. c2 does not wait on T-4868: its lane diff touches rune, doctor, release, selfcheck, the design source page and their tests, no file c2 owns
## Assumptions (confidence)
## Acceptance criteria
- [x] every sampo command in a code or pre element of a freshly built site page parses with test_docexamples.check, every README link under the published site URL names a built file and an id that exists, and every built html page is features/SLUG of a PAGES slug or one of PAGE_KINDS — verify with `python3 plugin/tests/run.py test_site_commands`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes site/build.py, plugin/tests/test_site_claims.py, plugin/lib/sampo/cli.py, plugin/tests/test_louhi_loop.py, plugin/lib/sampo/louhi.py.
## Execution prompt
## Steps
1. [x] write plugin/tests/test_site_commands.py: build the site once into a temp dir (setUpClass), unescape each page code and pre text, judge each sampo command with test_docexamples.check, map each README link under the site URL to its built file and anchor, and define PAGE_KINDS (index, features/index, genesis/index, cards, stories/*, gallery/*) with the test that every built html page falls under a PAGES slug or a kind; seed a made-up flag and a made-up anchor to see each fail
2. [x] fix each command the CLI rejects in site/pages.py or site/index.html; a README link that does not resolve is fixed on the site side (a page or an id) or captured, since README.md belongs to other lanes
## Resume here
## Docs impact
none: the site's commands and README links already resolve, so no page or README text changed; the test is the guard
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_site_commands 2>&1 | tail -40` → exit 0 · Ran 4 tests in 22.6s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 20.9 s) / OK [ran] [tree 9f025fabbcef] [world c30dcdb9a4] (2026-11-25T17:17:36Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_site_commands 2>&1 | tail -40` → exit 0 · Ran 4 tests in 22.6s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 20.9 s) / OK [ran] [tree 9f025fabbcef] [world c30dcdb9a4] (2026-11-25T17:17:36Z)
- (step 1) `python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 0 tests in 11.5s (0 jobs, 16 at a time; slowest: ; cpu 10.5 s); 4 more green in the cache / OK [ran] [tree 9f025fabbcef] [world c30dcdb9a4] (2026-11-25T17:17:52Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 2.0 s) / OK [ran] [tree 9f025fabbcef] [world c30dcdb9a4] (2026-11-25T17:17:58Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 2.2 s) / OK [ran] [tree 9f025fabbcef] [world c30dcdb9a4] (2026-11-25T17:18:13Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 2.0 s) / OK [ran] [tree 0b4f75c8ebab] [world c30dcdb9a4] (2026-11-25T17:23:19Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 2.0 s) / OK [ran] [tree 0b4f75c8ebab] [world c30dcdb9a4] (2026-11-25T17:23:22Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: SiteCommands 1s; cpu 2.0 s) / OK [ran] [tree 0b4f75c8ebab] [world c30dcdb9a4] (2026-11-25T17:23:29Z)
- (audit intent) `fm-reviewer pass: fnmatch * crossed folders; fixed, seeded test plants gallery/sub` → Criteria met by the code; one fix applied (folder-exact kind match) [tree 0b4f75c8ebab] (2026-11-25T17:24:52Z)
- (audit adversary) `fm-reviewer pass: friction-log pollution from unisolated test; fixed by SampoTestCase; command segments and env prefixes checked` → Unknown-word count unchanged at 18 across runs; ./sampo path forms not checked (none in site) [tree 0b4f75c8ebab] (2026-11-25T17:24:52Z)
- (ac 1) `python3 plugin/tests/run.py test_site_commands` → exit 0 · Ran 4 tests in 25.1s (1 jobs, 16 at a time; slowest: SiteCommands 2s; cpu 18.8 s) / OK [ran] [tree 0b4f75c8ebab] [world c30dcdb9a4] (2026-11-25T17:25:48Z)
- `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_commands` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:23:29Z [ran] [tree 0b4f75c8ebab] [world c30dcdb9a4] (2026-11-25T17:25:48Z)
- (audit intent) `fm-reviewer pass (intent, adversary) on the diff; both findings fixed and re-run; test home isolated` → folder-exact page kinds; the seeded fault plants gallery/sub/planted.html [tree 0b4f75c8ebab] (2026-11-25T17:25:48Z)
- (audit adversary) `fm-reviewer pass (intent, adversary) on the diff; both findings fixed and re-run; test home isolated` → friction log isolated (unknown-word count unchanged at 18 across runs); command segments (&&, ;, ||, env X=1) checked [tree 0b4f75c8ebab] (2026-11-25T17:25:48Z)
- (audit self) `fm-reviewer pass (intent, adversary) on the diff; both findings fixed and re-run; test home isolated` → no findings [tree 0b4f75c8ebab] (2026-11-25T17:25:48Z)
## Log
- 2026-11-19T06:13:26Z created
- 2026-11-19T06:19:58Z set depends_on=['T-5035']
- 2026-11-25T17:15:41Z lane: ~/.claude/foreman.lanes/T-5282 on foreman/T-5282
- 2026-11-25T17:15:51Z focused
- 2026-11-25T17:15:51Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-25T17:15:56Z focused
- 2026-11-25T17:18:09Z step 2: the probe of every built page's commands and README site links found nothing the CLI rejects and no unresolved link, so site/pages.py and site/index.html need no change; the test above is the check that would catch one
- 2026-11-25T17:25:13Z surface waived: no page, stylesheet or script changed (site/index.html and site/pages.py are untouched); the test builds the site and checks what the pages show (commands, README links, page names), and the build still reports 29 feature pages
- 2026-11-25T17:35:20Z done
- 2026-11-25T17:35:27Z committed f55aca038 (2 files)
- 2026-11-25T17:42:28Z lane removed: ~/.claude/foreman.lanes/T-5282 (branch foreman/T-5282 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5284 [FEATURE M, planned, 2 steps] Proof map: every README section and site page names the tests that prove it
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-4868 [FIX M, done, 5 steps] The website's daily stats and genesis refresh (rune live) has not run since 2026-11-02,… — lesson: A gate placed before a daily job can ski…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- similar finished tasks took 2–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench_hooks.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_d…
## Preflight
Changed in scope since this was planned (2026-11-19): site/pages.py; re-ground the plan against them before editing
## Outcome
file:plugin/tests/test_site_commands.py

Read it: sampo outcomes --silent
## Lessons
- A built site's commands and links need a test that builds it into a temp folder and reads the output; a planted bad command logs a friction vote, so such a test runs in its own FOREMAN_HOME
## Files touched
- plugin/tests/test_site_commands.py
