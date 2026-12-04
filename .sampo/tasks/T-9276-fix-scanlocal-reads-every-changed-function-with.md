---
id: T-9276
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6817]
source: user
created: 2026-12-01T06:03:57Z
updated: 2026-12-04T00:56:23Z
asked: verbatim
builder: 2026-12-04T00:56:23Z
builder_model: haiku
big_base: a8ff96d61d6c66678ae84d81ad722f325a8f2d6e
stacked_on: T-6817
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# FIX: scanlocal reads every changed function with no overall deadline: a 30-function diff…
## Raw request
> FIX: scanlocal reads every changed function with no overall deadline: a 30-function diff on a slow local model can take up to an hour (T-5650 review, edge LOW). Give scan --local a total deadline (the T-5728 _ask deadline).
## Interpretation
Reading 1 (chosen): `sampo audit scan --local` (scanlocal.scan) asks the local model once per changed function with only a per-call timeout (120 s), so a 30-function diff on a slow model runs up to an hour; give scan one total deadline (a time.monotonic() end, as moonscale._ask deadline from T-5728), after which no further function is sent and the report says the read stopped early. Reading 2 (ruled out): lower the per-call timeout, because a slow model still gets 30 calls and the total stays unbounded; and the request names the total deadline.
## Assumptions (confidence)
## Acceptance criteria
- [ ] scanlocal.scan stops asking the model once its total deadline has passed, keeps the findings so far and names the early stop in its note — verify with `python3 plugin/tests/run.py test_audit -k scan_local_deadline`
- [ ] a call gets at most the time left before the deadline, and a deadline already past asks no model — verify with `python3 plugin/tests/run.py test_audit -k scan_local_left`
## Non-goals
## Approach (options → choice → why)
Option 1: scan() takes deadline_s (default 300, env override) and computes end = time.monotonic() + deadline_s; each call gets timeout=min(timeout, end - now); once now >= end the loop stops and the note says how many functions were read of how many; likely outcome: bounded wall time, partial findings kept. Option 2: use-what-exists: pass a deadline into moonscale._ask like T-5728; likely outcome: scan does not go through _ask (it calls models.complete directly), so it would change the model choice path and the sensitive loopback rule. Option 3: do-less: only lower the per-call timeout; fails if: 30 slow calls still run for 30 times the timeout. Option 4: run the calls in parallel threads; fails if: a local model serves one call at a time, so there is no speedup and the CPU cap is hit. Choice 1 (80%): smallest change, same semantics as T-5728 (one wall-clock end, each call gets what is left), keeps findings gathered so far.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests test_scan_local_deadline and test_scan_local_left in plugin/tests/test_audit.py with a fake models.complete and a patched time.monotonic  <- CURRENT
2. [ ] In plugin/lib/sampo/scanlocal.py add a total deadline to scan(): end = monotonic + total; per call timeout = min(timeout, left); stop and note 'read N of M functions before the deadline' when it passes; wire the default (300 s, SAMPO_SCAN_LOCAL_DEADLINE) in the cli caller
3. [ ] Run python3 plugin/tests/run.py test_audit, add a CHANGELOG line, and record evidence
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T06:03:57Z created
- 2026-12-03T19:10:50Z set depends_on=['T-6817']
- 2026-12-04T00:56:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9276.builder.md
## Follow-ups captured
