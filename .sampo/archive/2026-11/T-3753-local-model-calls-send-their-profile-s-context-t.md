---
id: T-3753
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T22:48:33Z
updated: 2026-11-09T10:01:30Z
base: 337e074b7d2a77f7595cef6a238ffda60d010a4e
base_tree: 9c950c4038c90842c4148ad40cfb81b041937506
lane_stop: merged 2026-11-08T00:52:31Z
lane_verified: 4d3cb0cb23de9353d1ba6111d8514206ad4119d9
verified: strong
---
# Local model calls send their profile's context: the native Ollama /api/chat body Sampo builds sets options.num_ctx from the profile's declared context, so prompts stop being cut at Ollama's 2048/4096 default (a SWE-bench run on gpu-qwen9 had its 8.6k-token first prompt truncated at 2048, 2026-11-07); a profile's own options.num_ctx still wins; no Ollama model is created or changed
## Raw request
> Local model calls send their profile's context: the native Ollama /api/chat body Sampo builds sets options.num_ctx from the profile's declared context, so prompts stop being cut at Ollama's 2048/4096 default (a SWE-bench run on gpu-qwen9 had its 8.6k-token first prompt truncated at 2048, 2026-11-07); a profile's own options.num_ctx still wins; no Ollama model is created or changed
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] _ollama_body for a profile declaring context 32768 sends options.num_ctx 32768, a profile body's own num_ctx wins, a profile with no context sends none — verify with `python3 plugin/tests/run.py test_models`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_models
2. [x] _ollama_body sets num_ctx from the profile context
## Resume here
## Docs impact
## Verification evidence
- (audit self) `test-first: the new test failed without the fix and passes with it; test_models 98 OK; num_ctx only for an int context > 0, a body option wins` → no issues [tree 673f04ab6c3f] (2026-11-07T22:51:06Z)
- `python3 plugin/tests/run.py test_models` → ✗ exit 1 · Ran 100 tests in 253.6s (18 jobs, 16 at a time; slowest: Bench 28s, RunRoute 11s, OpenAIShape 4s) / FAILED (2 classes: test_models.OllamaThreads, test_models.Purposes) (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:03:00Z)
- `python3 plugin/tests/run.py test_models` → exit 0 · Ran 11 tests in 120.9s (4 jobs, 16 at a time; slowest: Bench 21s, RunRoute 7s, ExtractJson 4s; cpu 9.3 s); 96 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:03:00Z)
- `python3 plugin/tests/run.py test_models.OllamaThreads` → ✗ exit 1 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: OllamaThreads 0s) / FAILED (1 classes: test_models.OllamaThreads) (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:43Z)
- `python3 plugin/tests/run.py test_models.OllamaThreads` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 5 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:43Z)
- (step 1) `python3 plugin/tests/run.py test_models.OllamaThreads` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 5 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:50Z)
- (step 2) `python3 plugin/tests/run.py test_models.OllamaThreads` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 5 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:53Z)
- (audit self) `read git diff 4d3cb0cb2^1 4d3cb0cb2 (models._native context arg, complete() passes profile.get('context'), test_a_profile_context_is_sent_as_num_ctx): num_ctx only for an int >0 (bool/str/0 ignored via type() is int), a body options num_ctx still wins as it is merged last; /v1 path unchanged` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:53Z)
- (audit adversary) `read the merged diff (4d3cb0cb2): models._native puts num_ctx in the Ollama options only when the profile's context is a positive int (type check, not a truthy value), and a profile body's own options still win; tried a string, a bool (type is int, so True is refused), 0 and a negative (all left out)` → held: the value goes into the JSON body of the existing POST to the same configured host, nothing new is fetched, run or logged; the key still travels only in the header _post already set; a huge num_ctx is the profile owner's own setting and at worst makes that host refuse or slow the call [tree 07c5735bbe23] (2026-11-09T09:33:17Z)
- (ac 1) `python3 plugin/tests/run.py test_models` → exit 0 · Ran 14 tests in 4.6s (4 jobs, 16 at a time; slowest: Bench 2s, RunRoute 1s, Extras 0s; cpu 5.4 s); 99 more green in the cache / OK [ran] [tree 1ddfcaebc5f1] [world 3c28630d6b] (2026-11-09T10:01:16Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 1ddfcaebc5f1] [world 3c28630d6b] (2026-11-09T10:01:16Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6716d8bf9)` → as recorded before the merge, after lane tip 6716d8bf9 [tree 1ddfcaebc5f1] (2026-11-09T10:01:16Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6716d8bf9)` → as recorded before the merge, after lane tip 6716d8bf9 [tree 1ddfcaebc5f1] (2026-11-09T10:01:16Z)
## Log
- 2026-11-07T22:48:33Z created
- 2026-11-07T22:48:38Z lane: ~/.claude/foreman.lanes/T-3753 on foreman/T-3753
- 2026-11-08T00:52:31Z merged foreman/T-3753 in merge train
- 2026-11-08T00:57:33Z verified: the full suite is green on 4d3cb0cb2, which contains 4d3cb0cb2
- 2026-11-08T17:55:53Z close-prep: prove recorded (red on start tree, green now, test_models.OllamaThreads), evidence steps 1-2, fresh self audit
- 2026-11-08T20:45:21Z land: close refused: T-3753 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 1010d0d6094d 6716d8bf9
- 2026-11-09T02:57:26Z land: close refused: T-3753 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 1010d0d6094d 6716d8bf9
- 2026-11-09T09:30:31Z land: close refused: T-3753 not finished, nothing ran:; audit missing: adversary (security-sensitive: exec(, fetch(, http.client, sha1(, shell=True); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 1010d0d6094d 6716d8bf9
- 2026-11-09T10:01:22Z done
- 2026-11-09T10:01:25Z committed b88d583d5 (1 file)
- 2026-11-09T10:01:30Z lane removed: ~/.claude/foreman.lanes/T-3753
## Follow-ups captured
## Close fields
CHANGELOG: Local model calls send their profile's context as num_ctx, so Ollama stops cutting prompts at its 2048/4096 default; a profile's own num_ctx still wins and no Ollama model is created or changed (T-3753)
TITLE: Local model calls send their context (T-3753)
LESSON: A served model's default context is a silent ceiling: send the context you mean with every call rather than trusting the server's default.
## Lessons
- A served model's default context is a silent ceiling: send the context you mean with every call rather than trusting the server's default.
