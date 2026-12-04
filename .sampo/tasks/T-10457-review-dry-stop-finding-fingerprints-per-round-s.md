---
id: T-10457
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:34Z
updated: 2026-12-03T16:58:59Z
asked: derived
---
# Review dry-stop: finding fingerprints per round, stop after two rounds with no new finding
## Raw request
> Review dry-stop: finding fingerprints per round, stop after two rounds with no new finding
## Interpretation
Reading 1 (chosen): the lane pilot's review loop gets a deterministic dry-stop: each finding gets a fingerprint (lens plus whitespace- and case-normalized text), a per-tip round history records the keys seen, and two consecutive rounds that add no new key (a HIGH finding always counts as new) force a verdict at that round; a Haiku lens escalates to Sonnet only when its Haiku round adds no new key. Reading 2 (ruled out): reuse loop.py DRY_STOP, because that counts queue-loop yields, not review findings, and lanes.py _finding_key is a sha1 of lowercase text for the classifier cache with no lens or whitespace rule.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Round histories with repeated findings stop after two dry rounds; a new HIGH finding resets the count; the key function ignores whitespace and case only — verify with `python3 plugin/tests/run.py test_lanepilot -k ReviewDryStop`
## Non-goals
## Approach (options → choice → why)
Option 1: pure finding_key and dry_rounds helpers in lanepilot.py, called by the review round loop; likely outcome: non-converging loops end after two dry rounds, tests are cheap and pure. Option 2: use-what-exists: reuse lanes._finding_key and the _say_reported (file, text) dedupe; likely outcome: it lowercases only, ignores whitespace and lens, so reworded or reflowed repeats count as new and the loop never goes dry. Option 3: do-less: lower the tip cap; fails if: it cuts converging loops too and still ends by count, not by evidence. Option 4: persist the history in the ledger and key it across tips; fails if: more state and a ledger schema change for no gain over a per-tip history. Choice 1 (80%): a small pure function plus a history the loop already has data for, testable without a model.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Tests first in plugin/tests/test_lanepilot.py class ReviewDryStop: key equal across whitespace and case only, repeated-finding histories stop after two dry rounds, a new HIGH resets the count, a Haiku round with no new key escalates  <- CURRENT
2. [ ] Add finding_key and dry_rounds in plugin/lib/sampo/lanepilot.py and wire the stop into the review round loop (forced verdict at that round); align the dedupe in plugin/lib/sampo/lanes.py
3. [ ] Escalate a lens to Sonnet only when its Haiku round adds no new key; run sampo check --affected and close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k ReviewDryStop` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k ReviewDryStop [ran] [world c30dcdb9a4] (2026-12-03T16:58:59Z)
## Log
- 2026-12-03T16:58:34Z created
## Follow-ups captured
