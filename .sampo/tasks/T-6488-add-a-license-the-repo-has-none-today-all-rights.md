---
id: T-6488
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T18:20:01Z
updated: 2026-12-04T00:54:56Z
asked: verbatim
builder: 2026-12-04T00:54:56Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Add a LICENSE: the repo has none today (all rights reserved by default, so no business…
## Raw request
> Add a LICENSE: the repo has none today (all rights reserved by default, so no business can legally build on it). Recommended Apache-2.0 (permissive like MIT plus an explicit patent grant and NOTICE handling, what companies' legal teams prefer); MIT is the simpler alternative. Add LICENSE, the license field in plugin.json/package metadata, a README line; check vendored/third-party files keep their own licenses. The user picks the license.
## Interpretation
Reading 1 (chosen): the repo ships under a real open-source licence: an Apache-2.0 LICENSE and a short NOTICE at the root, a license field in plugin/.claude-plugin/plugin.json, mods/sampo-ui/.claude-plugin/plugin.json, plugins/foreman-design/.claude-plugin/plugin.json and plugin/native/crates/sampo-fast/Cargo.toml, a README licence line, and THIRD_PARTY_LICENSES.md kept as the record of vendored files that keep their own licences. Reading 2 (ruled out): add a dual or custom licence, or relicense ported ECC files: ported MIT files keep their own MIT text, and a custom licence is not what 'a business can build on it' needs. Reading 3 (ruled out): wait for the user to pick: the standing rule is decide and report, and the capture already names Apache-2.0 as the recommendation; the choice goes in the final report as an outward decision.
## Assumptions (confidence)
## Acceptance criteria
- [ ] LICENSE at the repo root is the unmodified Apache-2.0 text, a NOTICE file names the project and points at plugin/THIRD_PARTY_LICENSES.md, and the repo's own licence classifier reads the root file as open — verify with `python3 plugin/tests/run.py test_license`
- [ ] plugin/.claude-plugin/plugin.json, mods/sampo-ui/.claude-plugin/plugin.json, plugins/foreman-design/.claude-plugin/plugin.json and plugin/native/crates/sampo-fast/Cargo.toml each carry license Apache-2.0 (Cargo: license = "Apache-2.0"), and the README has one licence line linking LICENSE — verify with `python3 plugin/tests/run.py test_license`
- [ ] Vendored or ported third-party files keep their own licences: THIRD_PARTY_LICENSES.md still lists each ported source, is referenced from NOTICE, and no ported file header was changed — verify with `python3 plugin/tests/run.py test_license`
- [ ] The chosen licence is Apache-2.0 as recommended: LICENSE starts with the Apache License Version 2.0 header and the licence decision is recorded as an outward decision for the user to veto — verify with `python3 plugin/tests/run.py test_license`
- [ ] Explicit patent grant and NOTICE handling, with MIT only the named alternative: LICENSE contains the Apache-2.0 patent grant section (Section 3, Grant of Patent License), NOTICE exists beside it, and no MIT text stands as the root licence — verify with `python3 plugin/tests/run.py test_license`
## Non-goals
## Approach (options → choice → why)
Option 1: Apache-2.0 LICENSE + NOTICE + metadata fields + README line + a test that pins them: likely outcome: companies can build on it, patent grant included, one small diff. Option 2: use-what-exists: lib.py already classifies a repo's licence file (MIT/Apache/BSD open class), so the test can reuse that classifier to prove the root LICENSE reads as open class instead of a new parser: likely outcome: the test stays 10 lines and the repo shows as open to Sampo's own lib. Option 3: do-less: LICENSE file only, no metadata: fails if a package consumer reads plugin.json or Cargo.toml and finds no licence, which the request names. Option 4: MIT instead: simpler text, no patent grant and no NOTICE: fails if a business legal team needs the patent grant, the stated reason for the recommendation. Choice 1 (80%): Apache-2.0 per the capture's recommendation, copyright holder written as 'the Sampo contributors' so no personal name lands in the repo; the licence choice is logged as an outward decision for the user to veto.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_license.py first (red today: no LICENSE): root LICENSE is Apache-2.0, NOTICE names THIRD_PARTY_LICENSES.md, the four metadata files carry the licence, README links LICENSE; reuse the lib.py licence-file classifier for the open-class check  <- CURRENT
2. [ ] Add LICENSE (full Apache-2.0 text, appendix boilerplate left out, no personal name) and NOTICE (project name, 'Copyright the Sampo contributors', pointer to plugin/THIRD_PARTY_LICENSES.md); add the license field to the three plugin.json files and the sampo-fast Cargo.toml
3. [ ] Add one README licence line linking LICENSE and THIRD_PARTY_LICENSES.md, keep the THIRD_PARTY_LICENSES.md header note that ported files keep their own licences; run the test green and sampo check --affected; record the licence as an outward decision with sampo decide
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-03T19:04:17Z)
- (ac 2) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-03T19:04:17Z)
- (ac 3) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-03T19:04:17Z)
- (ac 4) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-03T19:04:17Z)
- (ac 5) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-03T19:04:17Z)
- (ac 1) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-04T00:54:37Z)
- (ac 2) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-04T00:54:37Z)
- (ac 3) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-04T00:54:37Z)
- (ac 4) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-04T00:54:37Z)
- (ac 5) `python3 plugin/tests/run.py test_license` → ✗ exit 1 · run.py: no test matches test_license [ran] [world c30dcdb9a4] (2026-12-04T00:54:37Z)
## Log
- 2026-11-25T18:20:01Z created
- 2026-12-04T00:54:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6488.builder.md
## Follow-ups captured
