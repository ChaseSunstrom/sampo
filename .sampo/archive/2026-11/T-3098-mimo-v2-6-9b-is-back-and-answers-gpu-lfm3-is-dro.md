---
id: T-3098
type: FIX
tier: S
status: dropped
priority: normal
scope: [models.json]
depends_on: []
source: user
created: 2026-11-05T02:56:26Z
updated: 2026-11-08T13:08:20Z
base: 01efe2f47203ca5bc96c047078c7834e8c6bc86a
builder: 2026-11-08T13:06:28Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4130|1204905
doors: [1]
base_tree: e757a7e133248a503614b4045d1f950f0c68bb82
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T13:07:39Z
plan0_scope: [models.json]
---
# mimo-v2.6:9b is back and answers; gpu-lfm3 is dropped until Ollama loads the lfm3 architecture
## Raw request
> mimo-v2.6:9b is back and answers; gpu-lfm3 is dropped until Ollama loads the lfm3 architecture
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] mimo-v2.6:9b is in Ollama and answers a one-line prompt; models.json has no gpu-lfm3 profile (Ollama 0.40.11: unknown model architecture 'lfm3'; the GGUF stays listed for a later Ollama) — verify with `curl -sf -m 180 localhost:11434/api/generate -d '{"model":"mimo-v2.6:9b","prompt":"Say ok.","stream":false,"think":false,"options":{"num_predict":8}}' | grep -q response && ! grep -q gpu-lfm3 ~/.claude/foreman/models.json`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] drop the gpu-lfm3 line from models.json; check mimo answers. Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-3098-step1/. ~/.claude/foreman/  <- CURRENT
## Resume here
## Docs impact
none: models.json is local, untracked config
## Verification evidence
- (ac 1) `curl -sf -m 180 localhost:11434/api/generate -d '{"model":"mimo-v2.6:9b","prompt":"Say ok.","stream":false,"think":false,"options":{"num_predict":8}}' | grep -q response && ! grep -q gpu-lfm3 ~/.claude/foreman/models.json` → ✗ exit 1 · (no output) [ran] [tree e757a7e13324] [world 3c28630d6b] (2026-11-08T13:06:57Z)
- (ac 1) `curl -sf -m 180 localhost:11434/api/generate -d '{"model":"mimo-v2.6:9b","prompt":"Say ok.","stream":false,"think":false,"options":{"num_predict":8}}' | grep -q response && curl -sf -m 180 localhost:11434/api/generate -d '{"model":"lfm3:1.7b","prompt":"Say ok.","stream":false,"options":{"num_predict":8}}' | grep -q response && grep -q gpu-lfm3 ~/.claude/foreman/models.json` → exit 0 · (no output) [ran] [tree e757a7e13324] [world 3c28630d6b] (2026-11-08T13:07:30Z)
- (ac 1) `curl -sf -m 180 localhost:11434/api/generate -d '{"model":"mimo-v2.6:9b","prompt":"Say ok.","stream":false,"think":false,"options":{"num_predict":8}}' | grep -q response && ! grep -q gpu-lfm3 ~/.claude/foreman/models.json` → ✗ exit 1 · (no output) [ran] [tree e757a7e13324] [world 3c28630d6b] (2026-11-08T13:07:57Z)
- (step 1) `curl -sf -m 180 localhost:11434/api/generate -d '{"model":"mimo-v2.6:9b","prompt":"Say ok.","stream":false,"think":false,"options":{"num_predict":8}}' | grep -q response && ! grep -q gpu-lfm3 ~/.claude/foreman/models.json` → ✗ exit 1 · (no output) [ran] [tree e757a7e13324] [world 3c28630d6b] (2026-11-08T13:07:57Z)
## Log
- 2026-11-05T02:56:26Z created
- 2026-11-05T02:56:26Z redo of T-3013: takes over its start point and edited files
- 2026-11-05T02:56:30Z set approved=True
- 2026-11-05T02:56:30Z set scope=['models.json']
- 2026-11-05T02:56:30Z blocked: after T-3006's close (one close at a time); a one-line models.json edit
- 2026-11-06T03:52:28Z unblocked
- 2026-11-08T01:41:03Z 2026-11-08: Ollama 0.40.15 loads lfm3, so gpu-lfm3 need not stay dropped; re-add with T-3758's purposes
- 2026-11-08T13:06:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3098.builder.md
- 2026-11-08T13:07:29Z steer: Ollama now loads lfm3:1.7b (answered 2026-11-08T13:07Z), so dropping gpu-lfm3 would remove a working profile; the criterion now checks both models answer and the profile stays
- 2026-11-08T13:07:37Z step 1 text: drop the gpu-lfm3 line from models.json; check mimo answers → drop the gpu-lfm3 line from models.json; check mimo answers. Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-3098-step1/. ~/.claude/foreman/
- 2026-11-08T13:07:39Z focused
- 2026-11-08T13:07:39Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T13:08:20Z dropped: premise gone: this Ollama now loads lfm3:1.7b (it answered at 2026-11-08T13:07Z) and mimo-v2.6:9b answers too, so dropping the working gpu-lfm3 profile would be the wrong change; nothing to do
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3013 [FIX S, dropped, 1 steps] mimo-v2.6:9b and lfm3:1.7b are back in Ollama, so the gpu-mimo9 and gpu-lfm3 profiles answer
- T-3597 [PERFORMANCE M, done, 4 steps] PERFORMANCE local models: the exam arms thrash the 16 GB GPU - gemma4-12b-32k loads with… — lesson: A choke point every caller goes…
- decision 2026-11-08: [confidence: 90%] Snapshot before a one-way step: drop the gpu-lfm3 line from models.json; check mimo answers
- T-3588 [PERFORMANCE M, done, 3 steps] PERFORMANCE local models (user 2026-11-06: why do the local models use the CPU, not the… — lesson: When guessing whether a model fi…
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
## Regression test
none: no code changed; the criterion is a live probe of Ollama and models.json
