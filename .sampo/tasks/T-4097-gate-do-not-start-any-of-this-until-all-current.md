---
id: T-4097
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-09T17:17:59Z
updated: 2026-12-04T00:54:49Z
steer_method_rate: 0.218
builder: 2026-12-04T00:54:49Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# **Gate:** Do not start any of this until all current in-progress work is finished and…
## Raw request
> when it's done with everything it is currently working on, have it completely clean up the entire repository with unused/dead code/briefs/docs, write the README with beautiful videos showing it, make a site I can put on github pages that showcases AURA and all of its features, beautiful one page scroll, etc. completely 0 PII/addresses/links or whatever inside of the code/tests, etc. and I will want it to backup the state it has right before it starts this, copy all of the files, delete the git tree, create a new git repo and then push to github: https://github.com/ChaseSunstrom/aura (AFTER ALL OF THE OTHER STUFF IS COMPLETED), and before the push make sure it has a one line install/setup GUI/etc. etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): the part of the old cleanup-and-showcase steer that still applies after the AURA to Sampo rename: the landing site (site/, built to _site) and the README must show EVERY feature, including the multi-machine side (devices over ssh, Remote Control serve, headless run, projects across the machine, sync of fixes with the repo) and any organization-level feature, backed by a test that fails when a documented feature has no place on the site. The user's follow-up asked exactly this: what about all of the features, multi machine and organization, and everything. Reading 2 (ruled out): do the whole old steer in one go, including deleting .git, making a fresh repo and pushing to a new aura remote. Ruled out because the project is now Sampo with a live sampo remote, README, site and one-line install already built, and wiping history and pushing outward is irreversible and needs the user's explicit grant, not a builder lane. The dead-code sweep and PII scrub are separate work, captured apart.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Every feature the README's Features, Where you see it and Every harness sections name, and every device or multi-machine capability (ssh devices, Remote Control serve, sampo run, projects across a machine, repo-synced fixes), has a place on the built site and in the README feature index, checked by a new test — verify with `python3 plugin/tests/run.py test_site_features`
- [ ] The site still builds clean and its existing tests stay green — verify with `python3 plugin/tests/run.py test_site_build test_site_claims test_site_landing test_readme`
- [ ] No personal names, emails, hostnames or home paths in the new site text or test — verify with `python3 plugin/tests/run.py test_site_features`
## Non-goals
## Approach (options → choice → why)
Option 1: hand-write a features section on the site and README for the multi-machine items. likely outcome: looks right today, drifts again at the next feature. Option 2: use-what-exists: derive the feature list from the README Features, Where you see it and Every harness sections plus sampo help --all verb groups, and add a test that every such feature name or its anchor appears in the built site or the README features table; fill the gaps it finds using the site's existing section and card builders (site/pages.py, site/cards). likely outcome: gaps are found by machine, closed with the existing look, and the test keeps them closed. Option 3: do-less: only add one multi-machine paragraph. fails if: the user's all of the features and everything is read as the whole list, since other gaps would stay. Option 4: also run the cleanup, PII scrub and history reset in this task. fails if: it needs a gate on all other work, destructive grants and a fresh remote, none of which a lane can give. Choice 2 (80%): it answers the question asked, is verifiable, and is general.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_site_features.py first: parse the feature names from README.md (Features, Where you see it, Every harness) and the multi-machine and organization capabilities, and assert each has an anchor or heading on the built site and a row in the README; run it red and list the gaps  <- CURRENT
2. [ ] Close each gap on the site (site/pages.py, site/cards, site/index.html through site/build.py) and the README with real behaviour taken from the code and sampo help; say plainly where an organization-level feature does not exist rather than inventing one
3. [ ] Rebuild the site, run the site and readme tests, then sampo check; record the gap list and what was closed in the task log
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:07:45Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_site_claims test_site_landing test_readme` → ✗ exit 1 · not run class: test_site_build.Stories / not run class: test_site_build.Motion [ran] [world c30dcdb9a4] (2026-12-03T19:07:45Z)
- (ac 3) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:07:45Z)
- (ac 1) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:08:26Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_site_claims test_site_landing test_readme` → ✗ exit 1 · Ran 136 tests in 397.7s (54 jobs, 16 at a time; slowest: Rendered 104s, Landing 16s, CardsPage 15s; cpu 172.9 s; waited 383 s of 398 s wall for a slot (96%), 5171 s summed over jobs; left free slots to others: a priority run 33 s of 398 s wall); 5 more green in the cache / FAILED (1 classes: test_readme_figures.Check) [ran] [world c30dcdb9a4] (2026-12-03T19:08:26Z)
- (ac 3) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-03T19:08:26Z)
- (ac 1) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
- (ac 2) `python3 plugin/tests/run.py test_site_build test_site_claims test_site_landing test_readme` → ✗ exit 1 · Ran 137 tests in 515.3s (55 jobs, 16 at a time; slowest: Rendered 144s, Landing 20s, CardsPage 18s; cpu 167.8 s; waited 499 s of 515 s wall for a slot (97%), 5473 s summed over jobs; left free slots to others: a priority run 22 s of 515 s wall) / FAILED (1 classes: test_readme_figures.Check) [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
- (ac 3) `python3 plugin/tests/run.py test_site_features` → ✗ exit 1 · run.py: no test matches test_site_features [ran] [world c30dcdb9a4] (2026-12-04T00:54:23Z)
## Log
- 2026-11-09T17:17:59Z created
- 2026-12-04T00:54:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4097.builder.md
## Follow-ups captured
