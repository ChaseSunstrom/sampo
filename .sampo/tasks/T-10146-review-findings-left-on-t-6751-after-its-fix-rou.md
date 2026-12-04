---
id: T-10146
type: FIX
tier: M
status: captured
priority: normal
scope: [research/T-6751.md]
depends_on: []
source: discovered
created: 2026-12-02T17:45:16Z
updated: 2026-12-02T17:45:16Z
asked: derived
deferred_from: T-6751
---
# Review findings left on T-6751 after its fix rounds
## Raw request
> The lane pilot accepted T-6751 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM research/T-6751.md:93 The T-5602 headline numbers (replay 102.6M and 84.4M, about -18%, about -5.5M per day) were computed at cache write 1.5, but the fix moved the shipped script to 1.25 (research/T-6751-ctxab.py:15), so the documented reproduction command prints different figures. T
> - intent: MEDIUM research/T-6751.md:101 The T-5602 request was for tokens per closed task, and the section still reports no per-task figure: the fix only reworded the caveat, and the script's per-task print (ctxab.py:106-108) uses the 21-finish denominator the section itself disowns.
> - intent: MEDIUM research/T-6751.md:49 The request was to read all steers, but 16 are unread and 8 rows are unaccounted for (278 + 16 + 6 = 300 against 308), and the fix only discloses this, so the T-4509 part is still incomplete.
> - intent: MEDIUM research/T-6751.md:27 The T-4496 request was four role splits measured on today's code, but only arms A and B are measured, A and B are on a 2026-11-13 snapshot, and arms C and D are not measured; the fix did not change this section.
> - intent: MEDIUM research/T-6751.md:1 The acceptance criteria only check that the '## T-xxxx' heading exists, so a section with no measured number, such as T-5602 with no per-task figure or T-4496 with two of four arms, passes; the document's own Summary (line 140) says heading presence is not evidenc
> - intent: MEDIUM research/T-6751.md:125 T-5896 asked for a recursive brainstorm on speed, cost, token use and one-shot success, and T-5565 asked for many more cards; the section only lists measured counts and defers the brainstorm to a later Claude wall-time comparison, and no cards were added.
> - intent: LOW CHANGELOG.md:13 The changelog says 'eight measured sections', but seven of the eight sections are self-labelled 'Status: partial' and only T-5567 is not, so a user reading the entry would take the batch as fully measured.
> - maintainer: MEDIUM research/T-6751.md:3 The header says `research/T-6751-ctxab.py` reproduces the T-5602 replay, but the script now uses cache write 1.25 while the cited T-5602 figures (102.6M, 84.4M, -18%, -5.5M per day, at md lines 93-97 and 142) were computed at 1.5, so running the stated command
> - maintainer: LOW research/T-6751-ctxab.py:14 The replay copies the cost weights from WEIGHTS in plugin/lib/sampo/cost.py:17 as literals guarded only by a comment, so a future change to WEIGHTS desyncs the script silently; the 1.5 value that caused the earlier finding came from exactly this drift.
> - maintainer: LOW research/T-6751-ctxab.py:106 The script prints 'per task' figures from the transcript's unreliable `finished` count, although research/T-6751.md (line 89 onward) says no per-task number is reported because that denominator is unreliable.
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
- 2026-12-02T17:45:16Z created
## Follow-ups captured
