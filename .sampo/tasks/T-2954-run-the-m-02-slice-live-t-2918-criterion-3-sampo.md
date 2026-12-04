---
id: T-2954
type: RESEARCH
tier: S
status: blocked
priority: normal
scope: [bench/moonshot/m02-slice-result.json, plugin/lib/sampo/regen.py, plugin/lib/sampo/moons.py, plugin/tests/test_regen.py]
depends_on: []
source: discovered
created: 2026-11-04T10:28:00Z
updated: 2026-11-27T14:14:55Z
review_freed: 2026-11-22T13:22:27Z
plan_verify: [python3 -m pytest plugin/tests/test_regen.py -q, python3 -I plugin/bin/sampo moons regen --help]
base: cb54c0e0bd8508918519b9388b1a9596cf20c01e
base_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-27T13:55:43Z
plan0_scope: [bench/moonshot/m02-slice-result.json, plugin/lib/sampo/regen.py, plugin/lib/sampo/moons.py, plugin/tests/test_regen.py]
builder_model: haiku
paused_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
---
# Run the M-02 slice live (T-2918 criterion 3): sampo moons regen --slice over every leaf…
## Raw request
> Run the M-02 slice live (T-2918 criterion 3): sampo moons regen --slice over every leaf module under 260 lines with its own test file, on the local 27B with Haiku as the second approach, once the 10k moons funnel frees the endpoint; file bench/moonshot/m02-slice-result.json with ran true and the M-02 stage line (Advanced at 2+ round trips), replacing the placeholder
## Interpretation
Reading 1 (taken): run moons regen --slice live on the local 27B (Haiku second) over every leaf module under 260 lines with its own test file, filing bench/moonshot/m02-slice-result.json with ran true and the M-02 stage line, so M-02 has a real result instead of the placeholder. Reading 2 (ruled out): a dry run or a sample: the criterion asks for the live slice.
## Assumptions (confidence)
## Acceptance criteria
- [ ] bench/moonshot/m02-slice-result.json reads ran true with every eligible leaf's outcome, and the moonshot catalogue's M-02 has its stage line (Advanced at 2+ round trips, else the blocker) — verify with `python3 -c "import json; d=json.load(open('bench/moonshot/m02-slice-result.json')); assert d['ran'] is True, d"`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sampo genesis moonshot regen --slice as built (T-2918), run when the 27B endpoint is free: likely outcome: a filed result and a stage line. 2) on Haiku only: fails if: the slice is meant to test the local model first. 3) do less: a handful of leaves: fails if: the criterion names every leaf. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] run the slice on the 27B when its endpoint is free; file the result and the stage line  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-04T10:28:00Z created
- 2026-11-05T01:20:00Z planned: it has criteria and steps
- 2026-11-05T01:20:00Z set approved=True
- 2026-11-05T01:20:00Z blocked: needs the 27B endpoint free: T-3006's reasoning arms hold it now and T-2878's Jarvis lane follows; runs between them
- 2026-11-22T13:22:31Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T12:24:49Z planning pass: scope bench/moonshot/m02-slice-result.json, plugin/lib/sampo/regen.py, plugin/lib/sampo/moons.py, plugin/tests/test_regen.py
- 2026-11-27T13:55:38Z lane: ~/.claude/foreman.lanes/T-2954 on foreman/T-2954
- 2026-11-27T13:55:43Z focused
- 2026-11-27T13:55:43Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-27T14:12:55Z blocked: Not finished: the 27B (jarvis, qwen3.8-27b) answered the first leaf (anergy.py) after ~14 min and failed its checks, and Haiku failed too (no python fence; a hashlib import). At that rate 67 leaves take ~16 h on a busy endpoint, which the brief's 'when its endpoint is free' rules out. Run stopped (exit 143); bench/moonshot/m02-slice-result.json restored to the placeholder (ran false), so no partial result is filed. Follow-up: regen sets ran true before any module runs (captured under T-5135).
- 2026-11-27T14:14:55Z lane removed: ~/.claude/foreman.lanes/T-2954
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2918 [FEATURE M, done, 4 steps] M-02 slice: sampo regen PATH deletes one of Sampo's own modules in a throwaway worktree and regrows it on the local 27B from its intent…
- T-6635 [FEATURE M, planned, 3 steps] Batch: Local GPU sits at 2-4% while the genera…; Sampo can add and serve local model pro…; Finish T-3744's second half:…
- decision 2026-11-04: Gen-4's Mission 8 spikes M-02's slice (sampo regen on Sampo's own leaf modules, the local 27B first, Haiku second) rather than M-26's kill test
- T-5378 [SECURITY M, blocked, 2 steps] Consent readers fail closed under a state override (slice A of T-5372)
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_bench_family.py, plugin/tests/test_bench_tbench.py, plugin/tests/test_board_posture.py, plugin/tests/test_budget…
## Preflight
Changed in scope since this was planned (2026-11-04): plugin/lib/sampo/regen.py, plugin/tests/test_regen.py; re-ground the plan against them before editing
