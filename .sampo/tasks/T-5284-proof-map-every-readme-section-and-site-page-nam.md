---
id: T-5284
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/proofs.json, plugin/tests/test_face_proofs.py]
depends_on: [T-5282, T-5283, T-5032, T-5035, T-5039]
source: user
created: 2026-11-19T06:13:26Z
updated: 2026-11-26T01:51:09Z
parent: T-4331
big_key: c1
big_sig: 53451a6a
harness_plan: big
batched_in: T-6772
---
# Proof map: every README section and site page names the tests that prove it
## Raw request
> Child c1 of T-4331 (The face): Proof map: every README section and site page names the tests that prove it
## Interpretation
T-4331's Design, the interfaces this child touches:
- interface: docs/proofs.json is one JSON object with two keys, readme and site; readme maps each README.md ## heading and each <summary><b>title</b></summary> title to a list of proof ids; site maps each built page to a list of proof ids, keyed by its path in the build without .html: features/SLUG for each site/pages.py PAGES slug, plus the page kinds in PAGE_KINDS (index, features/index, genesis/index, cards, and stories/* and gallery/* once each for the generated case studies and the copied playbook examples)
## Assumptions (confidence)
## Acceptance criteria
- [ ] every README section and every built site page has an entry in docs/proofs.json naming at least one test that exists; a missing entry, an entry for a gone section or page, or an unknown test fails naming it — verify with `python3 plugin/tests/run.py test_face_proofs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write plugin/tests/test_face_proofs.py first, red on an empty map: read README.md ## headings and summary titles, the site keys from site/pages.py PAGES slugs (features/SLUG) plus test_site_commands.PAGE_KINDS, and resolve each proof id with ast under plugin/tests; seed a gone section, a missing page and a made-up test id to see each fail by name  <- CURRENT
2. [ ] fill docs/proofs.json by reading each section and page against the tests that pin its claims (test_readme_claims, test_site_claims, test_recordings, test_docexamples, test_site_commands, test_face_media, test_docs, test_site, test_readme_figures, test_readme_diagrams and the per-page site tests)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:26Z created
- 2026-11-19T06:19:58Z set depends_on=['T-5282', 'T-5283', 'T-5032', 'T-5035', 'T-5039']
- 2026-11-26T01:51:09Z batched into T-6772
## Follow-ups captured
