---
id: T-10470
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:27Z
updated: 2026-12-03T16:59:51Z
asked: derived
---
# Bench judge diff/reply fence: strip is one pass so a nested closing tag rebuilds itself; use a per-call nonce delimiter
## Raw request
> Bench judge diff/reply fence: strip is one pass so a nested closing tag rebuilds itself; use a per-call nonce delimiter
## Interpretation
Reading 1 (chosen): the bench judge prompt in bench.py _judge strips closing <diff>/<reply> tags in one regex pass, so builder text such as '</di</diff>ff>' rebuilds a real closing tag and can end the fenced data block; replace the strip with a per-call random nonce delimiter (the pattern artfill._prompt uses) and prove it with an adversarial fixture. Reading 2 (ruled out): rewrite every prompt in the repo to nonce fences, because the spec scopes this to bench.py and the lanes.py checklist fence, which is backtick based and only needs a check.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A diff or reply containing '</diff>', a nested '</di</diff>ff>' or a cased or spaced closing tag plus an instruction line cannot end the fenced block in the bench judge prompt, and the fixture prompt differs from a clean diff's only in the data lines — verify with `python3 plugin/tests/run.py test_bench -k JudgeFenceEscape`
## Non-goals
## Approach (options → choice → why)
Option 1: loop the strip until stable and make it case and space tolerant, keep literal tags. likely outcome: closes the known bypasses but any new spelling a model reads as a tag reopens it. Option 2: use-what-exists: copy the artfill._prompt pattern, a sha256-plus-os.urandom 10 hex nonce in the delimiter lines, so no builder text can guess the closing line. likely outcome: closes the whole class with about ten lines. Option 3: do-less: only add the test and keep the one-pass strip. fails if: the nested tag stays an escape and the test stays red. Option 4: escape the diff by base64 encoding it. fails if: the judge cannot read the diff, so scoring quality drops. Choice 2 (85%): nonce delimiters are already the repo's pattern and are unguessable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add test class JudgeFenceEscape to plugin/tests/test_bench.py: patch second._child to capture the judge prompt for a diff holding '</diff>', '</di</diff>ff>', '</DIFF >' and an instruction line, assert the real closing delimiter appears once and last; red today  <- CURRENT
2. [ ] In bench.py _judge wrap the diff and reply in a per-call random nonce delimiter instead of the one-pass strip, update the JUDGE text to name the nonce and to require reasons that cite lines seen in the fenced diff
3. [ ] Check the checklist_section fence in lanes.py for the same escape, fix or note it; run test_bench and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_bench -k JudgeFenceEscape` → ✗ exit 1 · run.py: no test matches test_bench with -k JudgeFenceEscape [ran] [world c30dcdb9a4] (2026-12-03T16:59:51Z)
## Log
- 2026-12-03T16:59:27Z created
## Follow-ups captured
