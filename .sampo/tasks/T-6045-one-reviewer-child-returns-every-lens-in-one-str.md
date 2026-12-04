---
id: T-6045
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-6044, T-6084]
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-12-03T12:49:19Z
asked: verbatim
batched_in: T-6695
---
# One reviewer child returns every lens in one structured reply over one cached diff (an…
## Raw request
> PERF: One reviewer child returns every lens in one structured reply over one cached diff (an adversary child stays separate when security-sensitive files are touched); ship only behind a kill test: both shapes on 20 past lanes, finding recall >= 90% of the per-lens shape at <= 50% of the tokens #FEATURE-typed-replies
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: the 20-lane comparison is recorded with recall and tokens for both shapes; the pilot uses the one-child shape only if it passed
## Interpretation
Each lens is one reviewer child today, each re-reading the same diff. Reading 1 (chosen): an opt-in one-child shape answers every lens in one structured reply ({"lenses": [REPLY per lens]}) over one diff read; an adversary child stays separate when the diff is sensitive; a cheap first pass for S lanes with no sensitive path runs that one child on the local model (auditrun.ask_local) or haiku and escalates to the sonnet shape only on a HIGH finding or an unparsed reply. No Claude-model benchmark runs are allowed (user, 2026-11-22), so the kill test is: (a) offline, the local one-child shape replays 20 past landed lanes whose per-lens findings are in the ledger, recall measured against those recorded findings; (b) live, eligible lanes alternate between the shapes and each arm records tokens and escaped defects (fix-round findings, train reds, follow-ups within 48 h). The pilot switches to the one-child shape for a class only when that class passed: recall >= 90% of the per-lens shape at <= 50% of the tokens. Reading 2: shadow-run both shapes on 20 lanes with sonnet; ruled out, that is a Claude benchmark run.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the one-child shape returns every asked lens in one structured reply; a lens missing or unparsed in it reruns as its own per-lens child; a sensitive diff keeps a separate adversary child — verify with `python3 plugin/tests/run.py test_audit_run -k OneChild`
- [ ] the local/haiku first pass on S lanes with no sensitive path escalates to the sonnet shape on a HIGH finding or an unparsed reply, and works with a stub local server — verify with `python3 plugin/tests/run.py test_lanepilot -k CheapFirstPass`
- [ ] sampo audit compare --replay 20 runs the local one-child shape on 20 past lanes with recorded findings and writes recall and tokens per shape to research; the live A/B records tokens and escaped defects per arm; the pilot uses the one-child shape for a lane class only when that class's recorded result passed — verify with `python3 plugin/tests/run.py test_audit_run -k ShapeCompare`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: REPLY_SCHEMA per lens wrapped in a lenses array, auditrun.parse_typed per entry with T-6084's exactly-one rule per lens, ask_local, the lane pilot's lens runner, the ledger's per-lens findings for the replay. Every lens missing from the reply or unparsed falls back to its own per-lens child (fail closed). fails if: one child drops a lens silently: a missing lens is a fallback, never an ok. 2) One child per lens with a shared cached prefix only. fails if: the diff read is still paid per lens in output and turns. 3) Do less: local S pass only. fails if: M lanes keep the 5x cost. Choice 1 (70%). Security: adversary review; the adversary lens never merges into the one child on a sensitive diff.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: OneChild, CheapFirstPass, ShapeCompare red on trunk (stub children and a stub local server; no real claude)  <- CURRENT
2. [ ] multi-lens reply schema and parser with per-lens fallback; cheap first pass for S lanes with escalation
3. [ ] replay compare (local only) and live A/B record; the pilot's per-class switch reads the recorded result
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T00:36:57Z set depends_on=['T-6043']
- 2026-11-23T00:42:13Z steer: include a cheap-model variant in the kill test: S-tier lanes with no sensitive paths reviewed by one Haiku or local child for all lenses, escalating to the Sonnet shape only on a HIGH finding or an unparsed reply
- 2026-11-23T01:03:46Z note: T-6043 added auditrun.ask_local (callcards._ask with REPLY_SCHEMA) but audit run has no local path yet; the S-lane local/Haiku first pass here should call it
- 2026-11-23T02:15:46Z set depends_on=['T-6044', 'T-6084']
- 2026-11-26T01:50:30Z batched into T-6695
- 2026-11-30T06:05:23Z data: Sonnet review spend USD 292.60, 47.5% of recorded USD 615.54 (mine 2026-11-30)
- 2026-12-03T12:49:19Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
