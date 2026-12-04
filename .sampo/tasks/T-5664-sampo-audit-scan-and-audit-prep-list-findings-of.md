---
id: T-5664
type: FEATURE
tier: L
status: captured
priority: normal
scope: [plugin/lib/sampo/map.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6818
---
# `sampo audit scan` and `audit prep` list findings of the authored read cards that match…
## Raw request
> FEATURE: `sampo audit scan` and `audit prep` list findings of the authored read cards that match the changed files (md-broken-anchors, json-duplicate-keys, svg-audit, py-unused-imports and the rest) inside the same bounded pre-audit block @plugin/lib/sampo/map.py
> CONTEXT: (C51, saving 3) 36 authored cards (34 read) sit in state/callcards/cards and no gate or audit references callcards; map.pre_audit (map.py:1000) is the one mechanical block both verbs print (cli.py:8383, :8527); steer checks already run at night (core.py:7484); sampo ask cannot be resolved from steers (cli.py:5682: the user's own reply grants), decisions with a default go through sampo decide --ask. Tier hint: M.
> DONE-WHEN: a diff adding a markdown file with a broken anchor makes `sampo audit scan` print one md-broken-anchors line with file and line, and exit 1 :: python3 plugin/tests/run.py test_audit -k card_findings
> DONE-WHEN: cards run only on changed files and a clean diff prints no card line :: python3 plugin/tests/run.py test_audit -k card_findings_bounded
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:08:45Z created
- 2026-11-22T22:27:11Z follow-ups settled: f-7fb523bf captured T-6010
- 2026-11-26T01:51:35Z batched into T-6818
## Follow-ups captured
- [captured T-6010] FEATURE: Detect test, lint and build commands from nested manifests (a monorepo's web/package.json, crates/x/Cargo.toml, go.mod in a subfolder): from brainstorm-catalogue-20261122 cluster G2; map.py checks exact tracked paths so only root manifests… (f-7fb523bf followup) — whole text: audits/T-5664.finding-7fb523bf.md
- [ ] FEATURE: map.py:261 json.load(open(path)) leaves the file open, so every test run prints ResourceWarnings; read it with a with-block (and sweep the class: grep json.load(open( across plugin/lib) (f-428e2bc1 discovered)
- [ ] FEATURE: ResourceWarning: unclosed map.json in map.py:261 during test_lanepilot (f-bf9b24ae discovered)
