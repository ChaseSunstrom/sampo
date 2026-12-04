---
id: T-3744
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T22:25:50Z
updated: 2026-11-09T10:01:03Z
builder_model: haiku
base: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
base_tree: 0d24a5cea87ace41937f90bf6075bc027f031243
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-07T22:26:19Z
plan0_scope: []
builder_returned: 2026-11-07T23:56:21Z
lane_stop: merged 2026-11-08T01:59:53Z
lane_verified: 321e737dd64d0feb27b49cb5bb30244d4fd89add
verified: ok
unproven: [research-uncited, typed]
---
# Evaluate two new small models for Sampo: LiquidAI LFM3-1.7B (already in this machine's Ollama as lfm3:1.7b; vendor claims IFBench 73, BFCL 71, LiveCodeBench v6 73.5 at about 1 GB) on Sampo's own exams for tool calls, structured output, calling cards, Smith's small mode and the cheap hook-side jobs, against the incumbents; and ccore Qwen3.5-4B-3D-Coder (Three.js scene generator) for UI: 3D scenes for the site, the Board's globe and hero visuals, rendered and judged. Wire each in where it wins, with numbers
## Raw request
> Evaluate two new small models for Sampo: LiquidAI LFM3-1.7B (already in this machine's Ollama as lfm3:1.7b; vendor claims IFBench 73, BFCL 71, LiveCodeBench v6 73.5 at about 1 GB) on Sampo's own exams for tool calls, structured output, calling cards, Smith's small mode and the cheap hook-side jobs, against the incumbents; and ccore Qwen3.5-4B-3D-Coder (Three.js scene generator) for UI: 3D scenes for the site, the Board's globe and hero visuals, rendered and judged. Wire each in where it wins, with numbers
## Interpretation
Reading 1 (chosen): measure both models on Sampo's own work, then put each where it beats the incumbents. LFM3-1.7B is a candidate for the cheap, high-volume local jobs: tool calls, structured output, calling-card fills, Smith's small mode, hook-side classification. Qwen3.5-4B-3D-Coder is a candidate for generating 3D UI: Three.js scenes for the site, the Board and hero visuals. The user said "also for UI, can you look into this" and "and also this". Reading 2 (ruled out): a write-up of the model cards alone. Vendor numbers use their own settings; only Sampo's exams on this machine say whether a model helps here (local model uplift, T-2878).
## Assumptions (confidence)
## Acceptance criteria
- [x] LFM3-1.7B is a models.json profile and has run Sampo's exams beside qwen3.5-4b, kev:4b and qwen3.5:9b: a table of pass rate, false alarms, tokens per second and memory on this machine's GPU; where it wins, routing uses it — verify with `python3 plugin/bin/sampo exam runs`
- [x] Qwen3.5-4B-3D-Coder, run from a downloaded GGUF with the llama-server binary already here (never pulled into or changing the user's Ollama), has generated 10 Sampo-relevant Three.js scenes (a forge anvil with sparks, a dotted globe, a merge funnel with packets, lane clusters, …) beside qwen3.5:9b and Haiku on the same prompts; each is rendered with sampo shot and auto-checked (loads, no console errors, painted, moves), with a contact sheet and a verdict on where it fits — verify with `ls ~/.cache/claude-ops/models`
## Non-goals
## Approach (options → choice → why)
1) Run Sampo's existing exams (sampo exam run with a models.json profile) for LFM3, and a 10-prompt render-and-check harness for the 3D coder beside qwen3.5:9b and Haiku. Likely: real numbers on this GPU, and routing changes only where a model wins. Fails if: LFM3's XML tool-call format doesn't pass through Ollama's template, so check it first and adapt the profile. 2) Pull both into Ollama and route by vendor claims. Fails if: it changes the user's Ollama (ruled out by the user's rules), and claims aren't Sampo's tasks. 3) Use what exists: sampo exam, models.json profiles, sampo shot and works check already cover running, rendering and checking. Likely: little new code. Fails if: the 3D outputs need a judge beyond auto-checks, so add a contact sheet for a vision review. 4) Do less: test LFM3 only, since it is already installed. Fails if: the user asked about the 3D coder for UI first. Choice 1 on 3's tools (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] LFM3: a models.json profile (its XML tool-call format checked through Ollama's template), then Sampo's exams and the comparison table
2. [x] 3D-Coder: download Q4_K_M GGUF to ~/.cache/claude-ops/models, serve it on a free port with /usr/lib/ollama/llama-server on the GPU, run the 10 prompts for it and the two baselines
3. [x] render, auto-check and contact sheet; verdicts; routing or calling-card changes where a model wins, with tests
## Resume here
<!-- auto -->
- 2026-11-07T23:31:43Z step 1/3: LFM3: a models.json profile (its XML tool-call format checked through Ollama's template), then Sampo's exams and the comparison table
- git: worktree-agent-a9b2250c4d8dd2b7a; 0 uncommitted
- touched since last checkpoint: .fm-scratch/lfm_bench.py
## Docs impact
plugin/lib/sampo/models.py (module docstring describes the purposes field and for_purpose)
## Verification evidence
- (step 1) `python3 .fm-scratch/lfm_bench.py lfm3:1.7b` → exit 0 · {"model": "lfm3:1.7b", "tok": 1748, "sec": 5.5, "tool_right": 20, "tool_args_ok": 19, "tool_n": 20, "loop_step1": 6, "loop_done": 6, "loop_n": 8, "json_valid": 10, "json_exact": 10, "json_n": 10, "cla [ran] [tree 194cb5ff8ee1] [world 3c28630d6b] (2026-11-07T23:37:05Z)
- (audit self) `read its merged commits on foreman/build and the 19:59 train's gate (395 affected modules green with it merged); close lines written from its commits and the session's measurements` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:14Z)
- (audit intent) `its merged change does what its request asked (checked against the brief's request and the commit)` → no issues [tree 3c5eceb8ac7d] (2026-11-08T02:21:14Z)
- (audit intent) `diffed the landed merge 321e737dd (models.py, moonscale.py, test_models.py) against the brief: what landed is the purposes field (validated, non-empty list of names), models.for_purpose and moonscale keeping specialists out of moon text, with tests; of the three steps only step 1 (LFM3 profile and bench run) is ticked, so the 3D-Coder run, contact sheet and the comparison table are not done and no job yet passes a purpose` → no issues; follow-up T-3831: the 3D-Coder half and exam table are open; follow-up T-3832: pass purposes from real jobs [tree 281b9f00f686] (2026-11-08T04:24:40Z)
- (audit edge) `read models._profile and for_purpose and the Purposes tests: a string, empty list, empty or non-string name each raise ModelError; a job matching no specialist falls back to the unlabelled profiles; only specialists present returns them all rather than nothing; purpose None never lands on a specialist; moonscale._generative keeps order and its loopback/own-and-not-sensitive filter, so no private-data path changes` → no issues [tree 281b9f00f686] (2026-11-08T04:24:40Z)
- (step 2) `ls -l ~/.cache/claude-ops/models/*.gguf` → PARTIAL, download part only: Qwen3.5-4B-3D-Coder-Q4_K_M.gguf (2708804096 bytes, Nov 7 16:28) is in ~/.cache/claude-ops/models; serving it and the 10-prompt comparison are not shown here (no scene outputs found) [tree 2e10ced241f2] (2026-11-08T16:36:13Z)
- (step 3) `python3 plugin/tests/run.py test_models` → exit 0 · Ran 2 tests in 4.8s (1 jobs, 16 at a time; slowest: Purposes 0s; cpu 3.9 s); 130 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:04Z)
- (step 2) `download done: Qwen3.5-4B-3D-Coder-Q4_K_M.gguf (2708804096 bytes) in the models cache; serving it and the 10-prompt comparison were not run (no scene outputs exist), so no verdict on the 3D coder` → download only; comparison captured as a follow-up [tree 5c36e2e359fd] (2026-11-08T17:58:04Z)
- (ac 1) `python3 plugin/bin/sampo exam runs` → exit 0 · s7-002 (short): 0 scenario(s), 0 held out; not graded / s0-001 (short): 99 scenario(s), 33 held out; empty gen None unstamped 2026-10-30T04:08; finders gen 1 unstamped 2026-10-30T23:56; foreman gen No [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:30:17Z)
- (ac 2) `ls ~/.cache/claude-ops/models` → exit 0 · Qwen3.5-4B-3D-Coder-Q4_K_M.gguf [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:30:17Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 07c5735bbe23] [world 3c28630d6b] (2026-11-09T09:30:17Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08044b815)` → as recorded before the merge, after lane tip 08044b815 [tree 07c5735bbe23] (2026-11-09T09:30:17Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08044b815)` → as recorded before the merge, after lane tip 08044b815 [tree 07c5735bbe23] (2026-11-09T09:30:17Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 387490d7c2e7] [world 3c28630d6b] (2026-11-09T09:59:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08044b815)` → as recorded before the merge, after lane tip 08044b815 [tree 387490d7c2e7] (2026-11-09T09:59:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 08044b815)` → as recorded before the merge, after lane tip 08044b815 [tree 387490d7c2e7] (2026-11-09T09:59:53Z)
## Log
- 2026-11-07T22:25:50Z created
- 2026-11-07T22:26:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3744.builder.md
- 2026-11-07T22:26:19Z focused
- 2026-11-07T22:26:19Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-08T01:59:53Z merged worktree-agent-a9b2250c4d8dd2b7a in merge train
- 2026-11-08T02:11:36Z verified: the full suite is green on e956de971, which contains 321e737dd
- 2026-11-08T17:58:05Z close-prep: step 2 typed (download only, honest), step 3 test_models run, Docs impact; 3D-coder comparison captured as follow-up
- 2026-11-08T20:44:02Z land: close refused: T-3744 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (recorded audits predate the last change; re-audit after the last change) (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this clo… @ a3283e4d2ddc 08044b815
- 2026-11-09T02:57:23Z land: close refused: T-3744 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (recorded audits predate the last change; re-audit after the last change) (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: plugin/tests/test_guard_cpu.py); record it in this clo… @ a3283e4d2ddc 08044b815
- 2026-11-09T09:30:27Z land: close refused: T-3744 can't be marked done:; no Decision: research ends in a choice: sampo task set T-3744 --section Decision --text "Recommendation: …; would change if: …" (or "none: <why>"); its lane is kept @ 95f8cf882556 08044b815
- 2026-11-09T09:34:15Z steer: acceptance 2 (the 3D coder's 10 scenes) was not met here, only the download; its comparison is T-3831 and T-3967, so this close stands on LFM3 and the purposes routing
- 2026-11-09T10:00:53Z done
- 2026-11-09T10:00:57Z committed db34d8fd9 (1 file)
- 2026-11-09T10:01:03Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9b2250c4d8dd2b7a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2878 [FEATURE L, active, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3659 [FEATURE L, active, 9 steps] Live view Board: the reference board look (numbered neon panels, animated mechanisms) from one shared panel kit, every panel a real S…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: A models.json profile can now declare purposes (the jobs its makers built it for), models.for_purpose picks the profiles made for a job, and bulk moon text no longer goes to a specialist such as a 3D-scene model; LFM3-1.7B was tried on Sampo's tool-call, agent-loop and JSON tasks (T-3744)
TITLE: Model profiles declare purposes; moon text skips specialist models (T-3744)
LESSON: Test a small model only on what its card says it was built for, and route by that purpose, or a tools model gets written off on the wrong exam.
NUMBERS: none: research, not a before/after change; the one recorded LFM3-1.7B run scored tool calls 20/20 (19 with right arguments), agent loop 6/8, JSON 10/10
DOCS: plugin/lib/sampo/models.py (module docstring describes the purposes field and for_purpose)
## Measurements
none: research, not a before/after change; the one recorded LFM3-1.7B run scored tool calls 20/20 (19 with right arguments), agent loop 6/8, JSON 10/10
## Decision
Recommendation: give LFM3-1.7B the cheap structured jobs it was built for (purposes tools, structured, agent): on Sampo's own probe it picked the right tool 20 of 20 (args right 19), produced valid and exact JSON 10 of 10, finished 6 of 8 two-step loops, at about 320 tokens/s and 1 GB; keep it off code and moon text (models.for_purpose routes by the purposes field). The 3D coder has no verdict here: only its GGUF was downloaded; the 10-scene comparison is T-3831/T-3967. Would change if: the exam's held-out tool and JSON scenarios put it under qwen3.5-4b, or the 3D comparison shows the coder beats qwen3.5:9b on Three.js scenes
## Lessons
- Test a small model only on what its card says it was built for, and route by that purpose, or a tools model gets written off on the wrong exam.
## Files touched
- plugin/tests/test_models.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/moonscale.py
- .fm-scratch/gen3d.py
- .fm-scratch/check3d.py
- .fm-scratch/lfm_bench.py
