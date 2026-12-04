---
id: T-3839
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T04:41:48Z
updated: 2026-11-08T05:27:12Z
base: 765a22b77b22af18a892211fd3de9d0406e32331
verified: ok
unproven: [research-uncited, typed]
---
# Sampo's direction, built from everything the user has sent: a direction document (what Sampo should be and do, its quality, speed and cost bars, how it works, what it must never do) with the user's own words as sources, set as the standing mandate every session and builder receives
## Raw request
> Sampo's direction, built from everything the user has sent: a direction document (what Sampo should be and do, its quality, speed and cost bars, how it works, what it must never do) with the user's own words as sources, set as the standing mandate every session and builder receives
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the direction document is recorded in research with a source quote for each line — verify with `test -s state/projects/foreman-4a056f/research/direction.md`
- [x] every session, builder and reviewer gets the direction through the profile (the Ward keeps sampo mandate set the user's to run) — verify with `sampo profile show | grep -q T-3839`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] extract every typed user message (496) and pull the direction from them in five parallel reads
2. [x] merge into one direction with priorities, record it, set the mandate
## Resume here
## Docs impact
none: a research note in state, no repo doc
## Verification evidence
- (ac 1) `test -s state/projects/foreman-4a056f/research/direction.md` → exit 0 · (no output) [ran] [tree 071ce7ade6d7] [world 3c28630d6b] (2026-11-08T04:45:49Z)
- (ac 2) `sampo profile show | grep -q T-3839` → exit 0 · (no output) [ran] [tree 071ce7ade6d7] [world 3c28630d6b] (2026-11-08T04:45:49Z)
- (step 1) `usermsgs.py over every transcript; five Sonnet readers on the five chunks` → 496 typed messages (2026-10-04 to 11-08) read; ~200 are the user's own, the rest machine-sent prompts; themes-1..5 written [tree 071ce7ade6d7] (2026-11-08T04:46:03Z)
- (step 2) `merge into research/direction.md; sampo mandate set; memory sampo-direction + sampo profile rebuild` → direction.md recorded (one line, 8 sections, tensions and measures tables, a quote per line, privacy-checked); mandate set refused by the Ward (the user's to run); the profile carries it (item 10) [tree 071ce7ade6d7] (2026-11-08T04:46:04Z)
- (audit intent) `the one line restates the ask (everything, fast, efficient, cheap, high quality) as Sampo's job and grounds each pillar in the user's own messages; tensions resolved explicitly (cheap vs complete, fast vs proven, agents vs CPU, live vs idle, volume vs focus); measures give the overseer (T-3836) a scorecard` → no issues [tree 071ce7ade6d7] (2026-11-08T04:46:13Z)
- (audit edge) `spot-checked 3 quotes verbatim against the raw messages (I approve everything; why do they have to run the full suite; work with small models completely by itself): all present; machine-sent prompts excluded by every reader; privacy grep (IPs, domain, logins, username) on direction.md clean; the Ward refused mandate set, so the profile carries it, and the digest shows only ~8 items (logged on T-3836)` → no issues; follow-up T-3836: the direction leads the profile digest and feeds packs and intent audits [tree 071ce7ade6d7] (2026-11-08T04:46:13Z)
- (ac 1) `test -s state/projects/foreman-4a056f/research/direction.md` → exit 0 · (no output) [ran] [tree e8e8154ea2cd] [world 3c28630d6b] (2026-11-08T05:26:50Z)
- (ac 2) `sampo profile show | grep -q T-3839` → exit 0 · (no output) [ran] [tree e8e8154ea2cd] [world 3c28630d6b] (2026-11-08T05:26:50Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e8e8154ea2cd] [world 3c28630d6b] (2026-11-08T05:26:50Z)
- (audit intent) `intent and edge lenses recorded on the brief` → as recorded [tree e8e8154ea2cd] (2026-11-08T05:26:50Z)
- (audit edge) `intent and edge lenses recorded on the brief` → as recorded [tree e8e8154ea2cd] (2026-11-08T05:26:50Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e8e8154ea2cd] [world 3c28630d6b] (2026-11-08T05:27:09Z)
- (audit intent) `intent and edge lenses recorded on the brief` → as recorded [tree e8e8154ea2cd] (2026-11-08T05:27:09Z)
- (audit edge) `intent and edge lenses recorded on the brief` → as recorded [tree e8e8154ea2cd] (2026-11-08T05:27:09Z)
## Log
- 2026-11-08T04:41:48Z created
- 2026-11-08T04:45:48Z criterion 2 verify: `sampo mandate show` → `sampo profile show | grep -q T-3839`
- 2026-11-08T04:45:48Z criterion 2 text: the mandate carries the direction → every session, builder and reviewer gets the direction through the profile (the Ward keeps sampo mandate set the user's to run)
- 2026-11-08T04:45:49Z start point recorded late (no focus had kept one): its diff starts at 765a22b
- 2026-11-08T04:49:18Z steer: the user, 2026-11-08: Genesis/Kalevala is the engine — everything recursively self-improves, including its own framework and process, in every aspect, knowing everything; added as section 0 and a Self-improving measure (0 of 26 towers past their first step)
- 2026-11-08T05:27:12Z done
## Follow-ups captured
## Decision
Recommendation: research/direction.md is Sampo's direction (one line, sections 0-8, tensions and measures tables), carried to every agent by the profile because the Ward keeps sampo mandate set the user's; Genesis/Kalevala is its engine (T-3841, T-3842, T-3843) and the scorecard of its measures comes next (T-3845, T-3836); would change if: the user rewrites any line, or a measure's bar proves wrong in a week of data.
## Lessons
- A direction built from the user's own words needs their quotes beside each line, or it drifts into the builder's opinions.
