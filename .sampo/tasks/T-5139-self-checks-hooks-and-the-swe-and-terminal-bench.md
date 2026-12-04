---
id: T-5139
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/benchtb.py, plugin/tests/test_purpose_hook_jobs.py]
depends_on: [T-5135, T-5119]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:51:11Z
parent: T-4316
big_key: h3c
big_sig: d29b0395
harness_plan: big
batched_in: T-6776
---
# Self-checks, hooks and the SWE and terminal benches name their model jobs
## Raw request
> Child h3c of T-4316 (Hands): Self-checks, hooks and the SWE and terminal benches name their model jobs
## Interpretation
T-4316's Design, the interfaces this child touches:
- note: in flight (relied on, never re-planned): T-4838 card author and grow (its lane rewrites callcards.py and cli.py; its parts T-4919 and T-4920 are merged); T-3486 re-measure gate (callcards.py); T-3010 verifier-guided search (vsearch.py, and a heavy rewrite of smith.py and louhi.py); T-4313 children edit smith.py; T-4314 the yardstick (yardstick.py, yardrun.py, cli.py, measure.py; slices T-5006 and T-5009); T-5005 sampo measure (measure.py, cli.py); T-3923 macros reach Sampo Code and sampo mcp (mcp.py, hooks.py, smith.py); T-3311 art cards with slices T-4994 (artfill.py) and T-4995 (artkit.py, art-abstract, art-landscape, test_art_card_pair), its live A/B, eight more cards and night growth stay T-3311 steps 3 to 5; T-4996 and T-4997 SVG technique cards and the local arm gate (T-3112); T-3855 category skills routing; T-4915 small-model brief skill.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a complete stub that records each call, the selfaware and hooks model calls send their job's purpose and pick through moonscale's picker for it, the SWE and terminal bench runs send code, and none goes to a profile whose avoid names its purpose — verify with `python3 plugin/tests/run.py test_purpose_hook_jobs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first with stub profiles and a recording complete  <- CURRENT
2. [ ] purpose at each call site
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-19T06:18:30Z set depends_on=['T-5135', 'T-5119']
- 2026-11-26T01:51:11Z batched into T-6776
## Follow-ups captured
