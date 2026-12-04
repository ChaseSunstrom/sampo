---
id: T-8845
type: FIX
tier: S
status: planned
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T14:14:57Z
updated: 2026-12-03T07:56:41Z
asked: derived
builder: 2026-12-03T07:56:41Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Verify moonscale _locals excludes the generator under test from the judges (moonscale.py…
## Raw request
> Verify moonscale _locals excludes the generator under test from the judges (moonscale.py ~618-624 unverified; a generator may judge its own moons)
## Interpretation
Reading 1 (chosen): verify and, since it is false, fix it: moonscale._locals (plugin/lib/sampo/moonscale.py:619) returns every usable local profile with no exclusion, and _judge (line 1433) calls _ask for kill/tier/novelty with no knowledge of the model that wrote the batch, so a local generator judges its own moons. Judges prefer a model other than the writer when another local model is usable; with only the writer usable it still judges (the funnel must not stall). Reading 2 (ruled out): forbid self-judging outright or change bench_writers, whose judges are pinned to the writer under test by design (its docstring says its own judges judge) and which goes through _ask's named profile, not _locals ordering; and the Haiku fallback, which is paid and unchanged.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a funnel judge call for a batch written by local model A asks local model B first when both are usable, and still asks A when A is the only usable local model — verify with `python3 plugin/tests/run.py test_moons_scale -k JudgeNotWriter`
- [ ] bench_writers still pins each stage's judges to the writer under test (the existing bench tests stay green) — verify with `python3 plugin/tests/run.py test_moons_scale -k Writers`
## Non-goals
## Approach (options → choice → why)
Option 1: add an avoid set to _ask (names of the models that wrote the batch, with a +think or +nothink suffix stripped), reorder the local candidates so avoided ones come last, and have _judge pass avoid from the batch rows' model field; likely outcome: with two local profiles the second judges the first's moons, with one it still judges, bench pins (named) unchanged. Option 2: use-what-exists: moonheld.py (T-5180) already re-judges a sample of kept moons on a model outside the keepers; likely outcome: measures the hold rate afterwards but the funnel's own verdicts still come from the writer, so the bar is still lax. Option 3: do-less: only document that the generator may judge itself; fails if the user wants the claim checked, since the funnel keeps inflating its kept count. Option 4: filter the avoided names inside _locals itself; fails if _locals is used by night_ready, _judged slots and grow writers (lines 640, 703, 771), which must still see the writer. Choice 1 (80%): smallest change at the one call site that judges, keeps every other _locals caller as is, and falls back to the writer so nothing stalls.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_moons_scale.py, new class JudgeNotWriter(_Moons): mock moonscale._locals to [A, B] and models.complete to record the profile name; _ask(p, 's', 'p', avoid={'A'}) must call B first (red today: _ask takes no avoid); with only [A] it still calls A; an avoid name like 'A+think' is matched as A  <- CURRENT
2. [ ] In plugin/lib/sampo/moonscale.py add an avoid=() parameter to _ask; build cands() so the profiles named in avoid (compared after stripping a +think or +nothink suffix) are yielded after the others, the named bench profile still first
3. [ ] In _judge pass avoid={model name of each row in batch} to _ask; add a test that _judge on a batch of rows whose model is 'A' calls _ask with avoid containing 'A'
4. [ ] Run python3 plugin/tests/run.py test_moons_scale for the whole file, fix regressions, then finish with the audit noting the bench_writers pin is kept by design
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_moons_scale -k JudgeNotWriter` → ✗ exit 1 · run.py: no test matches test_moons_scale with -k JudgeNotWriter [ran] [world c30dcdb9a4] (2026-12-03T07:55:58Z)
## Log
- 2026-11-30T14:14:57Z created
- 2026-12-03T07:56:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8845.builder.md
## Follow-ups captured
