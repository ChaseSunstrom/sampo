---
id: T-10349
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:45:53Z
updated: 2026-12-04T00:55:50Z
asked: verbatim
builder: 2026-12-04T00:55:50Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Modernize the parlor site UX (concern K-DFF35A)
## Raw request
> Modernize the parlor site UX (concern K-DFF35A)
## Interpretation
Reading 1 (chosen): the site (site/, built by site/build.py from site/pages.py) leaves most of Sampo out: the user's words are 'what about all of the features? like that multi machine/organization stuff? and everything?'. Today no feature page or the landing names sampo fleet, machine, sync, share, bus, claude, serve, ship, triage, lsp or mcp as commands (only serve, mcp and agents appear in passing), so modernizing the site UX means (a) a features group for the multi-machine and team features, (b) a check that no user-facing sampo verb is missing from the site without a stated reason, and (c) a way to find a feature among 35 pages (a filter on the features index). Reading 2 (ruled out): restyle every page in the liquid-glass look; that is T-8426 (blocked, L, depends on T-6507) and shares no files of substance with this beyond pages.py, so this task leaves tokens, colours and motion alone and does not duplicate it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] every verb that `sampo help --all` lists is named on a built features page or is in a listed exclusion table with a reason, and fleet, machine, sync, share, bus, claude, serve, ship and triage are each named on one — verify with `python3 plugin/tests/run.py test_site_features`
- [ ] the features index has a client-side filter box (no outside load, works with scripts off by showing every link) and a features group for the multi-machine and team features with at least two pages, each page carrying only real commands (their flags exist in `sampo <verb> -h`) — verify with `python3 plugin/tests/run.py test_site_features`
- [ ] the existing site tests stay green, so every new page passes outside_loads and safe_out and no hand-typed count disagrees with the data — verify with `python3 plugin/tests/run.py test_site test_site_build test_site_claims test_site_shell test_site_sections`
## Non-goals
## Approach (options → choice → why)
Option 1: hand-write one long 'Everything else' page listing the missing verbs; likely outcome: ships fast, drifts the next time a verb is added, so the gap reopens. Option 2: use-what-exists: add a GROUPS entry in site/build.py and PAGES entries in site/pages.py (same dict shape as 'lanes' or 'guard': slug, nav, title, desc, lede, blocks of text/term/chart), plus a test that compares `sampo help --all` verbs against the pages' text with a short listed exclusion table (each with a reason); likely outcome: the gap is closed and stays closed, no new machinery. Option 3: do-less: only the fleet and machine paragraph on the existing lanes page; fails if the user's 'and everything' means every feature, which it does, and sync, share, bus, serve and claude stay unseen. Option 4: generate a full command reference page from `sampo help --all` at build; fails if the build runs where CI has no Sampo state (build.py only reads committed data, see stale_note), so it needs a committed site/data file and a refresh step, which is more than the gap needs now. Choice 2 (80%): it uses the generator's own page shape, is checked by a test so it cannot drift, and keeps the build free of Sampo state.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_site_features.py first (red): it builds the site to a temp folder as test_site_claims does, reads the verb list from `sampo help --all` (skipping when the CLI is absent), asserts each verb or its exclusion reason, the nine named verbs, the filter box on features/index.html and the new group's pages; run only this file and see it fail.  <- CURRENT
2. [ ] Read `sampo fleet`, `machine`, `sync`, `share`, `bus`, `claude`, `serve`, `ship`, `triage`, `mcp`, `lsp` and `agents` with -h and the README sections they cite; add a GROUPS entry (for example 'Many machines and teams': one line why, pages) in site/build.py and two or three PAGES entries in site/pages.py (machines and the fleet's claims on a shared remote; teams and shared lessons through sync, share and the bus; every session and agent one place: claude, serve, mcp, agents, lsp), each with a term block showing a real command and a one-line honest limit.
3. [ ] Add the filter box to the features index in site/build.py layout and site/site.js: it hides side-list and index links that do not match, shows all when scripts are off, loads nothing from outside, and sits in the existing style tokens (no new colours).
4. [ ] Add the exclusion table (internal verbs, each with a one-clause reason) beside the test; run test_site_features, then the site tests, then `sampo check --affected`; read the built features index and one new page at desktop and phone width in dark and light before closing (no empty slots, cut text or overlap), and list in the close any verb left excluded.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:08:36Z)
- (ac 2) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:08:36Z)
- (ac 1) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-04T00:55:30Z)
- (ac 2) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-04T00:55:30Z)
## Log
- 2026-12-03T12:45:53Z created
- 2026-12-04T00:55:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10349.builder.md
## Follow-ups captured
