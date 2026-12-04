---
id: T-6353
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py]
depends_on: [T-7466]
source: discovered
created: 2026-11-25T09:22:58Z
updated: 2026-12-03T05:14:44Z
asked: derived
---
# Pilot applies the round cap itself: past 3 reviews with only MEDIUM/LOW findings, accept the lane and file one follow-up carrying them
## Raw request
> Pilot applies the round cap itself: past 3 reviews with only MEDIUM/LOW findings, accept the lane and file one follow-up carrying them
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose 4th review returns only MEDIUM/LOW findings (no HIGH, no adversary security finding) is accepted by the pilot with intent+lens audits naming the follow-up, and one FIX task depending on it holds every open finding; a HIGH or security finding still ends changes_asked — verify with `python3 plugin/tests/run.py test_lanepilot -k RoundCap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: RoundCap red on trunk (4th review MEDIUM-only ends changes_asked today)  <- CURRENT
2. [ ] pilot counts reviews per lane from its pilot_done ledger events; at the cap with no HIGH/security finding it records the audits, accepts, files one follow-up (or logs onto an open one depending on the lane) and says so in pilot_done; decision 2026-11-25 is the rule; docs/map line
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k RoundCap` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k RoundCap [ran] [world c30dcdb9a4] (2026-11-25T09:47:56Z)
## Log
- 2026-11-25T09:22:58Z created
- 2026-11-25T23:49:48Z lane: ~/.claude/foreman.lanes/T-6353 on foreman/T-6353
- 2026-11-25T23:54:24Z lane removed: ~/.claude/foreman.lanes/T-6353
- 2026-11-25T23:54:27Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T20:50:10Z unblocked: folded into the T-7385+T-7373+T-6353 lanepilot batch (review-pilot unblock); its old block was a run with no progress, not a design question
- 2026-11-27T20:50:31Z set depends_on=['T-7466']
- 2026-11-27T20:50:32Z steer: waits on batch T-7466 (T-7385+T-7373, same lanepilot.py hand-off code); it had evidence, so it could not join the batch
## Follow-ups captured
- [ ] FIX: test_pm_reopen AncestorExitCodes fails on HEAD: lanepilot.py:281 reads git merge-base --is-ancestor's exit code as a truth value (added by T-6496) (f-1830c3c2 discovered)
- [ ] FEATURE: Lane pilot diff reads: the DIFF_CAP check runs after the whole diff is read into memory (lanepilot.py _sensitive, and the same post-read cap at 208 and 294); stream or size the diff before reading (f-60302f2d discovered)
- [ ] FEATURE: Lane pilot judge trusts the fix session's decline text: an UPHELD verdict accepts the lane (lanepilot.py ~3046-3060) (f-ebdae06d discovered)
- [ ] FEATURE: Unlanded work left in T-8276's lane after its merge: plugin/lib/sampo/lanepilot.py (lane pilot --retry --dry now previews and returns without clearing the stamp) and plugin/tests/test_lanepilot.py (test_retry_with_dry_previews_and_keeps_th… (f-f4b6ca07 discovered) — whole text: audits/T-6353.finding-f4b6ca07.md
