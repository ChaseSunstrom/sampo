---
id: T-6469
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T17:36:14Z
updated: 2026-12-03T18:58:32Z
asked: derived
rival_at: 2026-12-03T18:30:06Z
rival_split: true
builder: 2026-12-03T18:30:48Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-80
lane_branch: worktree-wf_9d2a4fda-4f5-80
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:45:48Z
plan0_scope: []
lane_started: 2026-12-03T18:46:04Z
reviewed_tip: 4e3f1459af25ee5a9c4a73e3981f0213a3811170
ptier: normal
ptier_why: claimed M; 214 changed lines; no linked test for plugin/lib/sampo/workset.py
accepted_tip: 4e3f1459af25ee5a9c4a73e3981f0213a3811170
accepted_at: 1796324312.1
---
# The builder's working-set note (T-6062) is dropped on 80 of 85 lanes, so builders…
## Raw request
> FIX: the builder's working-set note (T-6062) is dropped on 80 of 85 lanes, so builders re-explore from scratch (explore share 100%): 53 'the note names nothing' (Haiku answers with no tools and empty lists), 25 'the reply is not a JSON object' (strict json.loads; fenced replies refused). Fix in workset.py: tolerate a fenced/embedded JSON object in _parse, list each scope file's defs in _prompt so Haiku can name some, and fall back to static() when a model's note is dropped (today only a missing reply falls back). Done when a replay of the last 80 dropped lanes' prompts yields a valid note on most
## Interpretation
Reading 1 (chosen): in plugin/lib/sampo/workset.py the explorer's note is dropped on most lanes, so builders explore from scratch. Three causes, one fix each: _parse is strict json.loads (a fenced or prose-wrapped reply is refused), the prompt's per-file def listing is thin (top-level defs only, cut at 700 chars, so a model names nothing), and explore() drops the lane whenever a model's note fails validation while only a missing reply falls back to static(). Fix: _parse reads the first JSON object in a fenced or embedded reply; _prompt lists every scope file's defs (methods too, within the PROMPT_MAX budget); a dropped model note falls back to static(), and the source records which fall happened. Reading 2 (ruled out): keep the T-6062 rule that a wrong note is dropped whole and never replaced, and only loosen _parse: it leaves the 53 empty-note drops, the larger share, untouched. Also ruled out: a new model call per drop, because the rule that a model answered wrongly is not asked again stays, and static() is free and mechanical.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A reply wrapped in a code fence or in prose is parsed to its first JSON object and yields a valid note, a reply with no object is still refused — verify with `python3 plugin/tests/run.py test_lane_brief -k fenced_reply`
- [ ] A model note naming nothing or failing validation falls back to the static note (source static, the model's spent tokens kept, the drop reason in fell), and when static finds nothing the lane is dropped as before — verify with `python3 plugin/tests/run.py test_lane_brief -k dropped_note_falls_back`
- [ ] The explorer prompt lists every def of each scope file, methods included, inside PROMPT_MAX, so the listing names real symbols — verify with `python3 plugin/tests/run.py test_lane_brief -k prompt_lists_all_defs`
- [ ] A replay of canned replies shaped like the 80 dropped lanes (empty lists, fenced JSON, prose, a wrong path) over a fixture repo yields a valid note on most of them — verify with `python3 plugin/tests/run.py test_lane_brief -k dropped_replay`
## Non-goals
## Approach (options → choice → why)
Option 1: three edits in workset.py: _parse takes the first balanced JSON object from a fenced or embedded reply; _prompt lists all defs of each scope file (methods as Class.method, line ranges, within the char budget); explore() falls back to static() when validate rejects the model note, recording source static and the dropped reason in fell. likely outcome: most of the 78 drops yield a valid note at no extra model cost; static is grep-based so it may name fewer ranges than a good model note. Option 2: use-what-exists: reuse T-7054's first-JSON-object extractor from the plan/reply parsers if one exists in the tree instead of a new regex, and reuse lanes._defs for the listing. likely outcome: less new code, same effect; folded into option 1. Option 3: do-less: only tolerate fences in _parse. fails if: the 53 empty-note drops stay, the larger share, so the explore share stays near 100%. Option 4: ask a second model (Haiku) again after a drop. fails if: it spends tokens on every drop and breaks the T-6062 rule that a model that answered wrongly is not re-asked; static() is free. Choice 1 (80%): it fixes all three named causes with no new spend; option 2's reuse is applied inside it. The test test_an_invalid_note_is_dropped_not_repaired_not_replaced and test_a_reply_that_is_not_json_is_dropped encode the old drop rule and are rewritten to the new one (static fallback, tokens still kept).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/agents/fm-builder.md, plugin/lib/sampo/core.py; past FIXes T-7363.
## Execution prompt
## Steps
1. [ ] Write the four failing tests in plugin/tests/test_lane_brief.py (class WorkingSet): fenced_reply, dropped_note_falls_back, prompt_lists_all_defs, dropped_replay; rewrite the two old tests that assert a drop is never replaced.  <- CURRENT
2. [ ] workset.py: _parse reads the first JSON object from a fenced or embedded reply; _prompt lists all defs of each scope file within PROMPT_MAX.
3. [ ] workset.py explore(): when validate rejects a model's note, fall back to static(), keep the tokens and the drop reason (fell), set source static; update the module docstring's drop rule and any docs naming it.
4. [ ] Run the four criteria, test_lane_brief whole, and sampo check --affected; finish with the audit.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k fenced_reply` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k fenced_reply [ran] [world c30dcdb9a4] (2026-12-03T18:30:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_brief -k dropped_note_falls_back` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k dropped_note_falls_back [ran] [world c30dcdb9a4] (2026-12-03T18:30:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_brief -k prompt_lists_all_defs` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k prompt_lists_all_defs [ran] [world c30dcdb9a4] (2026-12-03T18:30:36Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_brief -k dropped_replay` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k dropped_replay [ran] [world c30dcdb9a4] (2026-12-03T18:30:36Z)
- `python3 plugin/tests/run.py test_lane_brief -k fenced_reply` → ✗ exit 1 · Ran 1 tests in 7.8s (1 jobs, 16 at a time; slowest: WorkingSet 0s; cpu 6.9 s) / FAILED (1 classes: test_lane_brief.WorkingSet) (start tree + this task's tests) [ran] [tree 6e7773db6233] [world c30dcdb9a4] (2026-12-03T18:58:19Z)
- `python3 plugin/tests/run.py test_lane_brief -k fenced_reply` → exit 0 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: WorkingSet 0s; cpu 1.5 s) / OK [ran] [tree 6e7773db6233] [world c30dcdb9a4] (2026-12-03T18:58:19Z)
- (audit intent) `builder self-review at tip 4e3f1459af; lead check: trunk merged (already up to date), criteria re-run in the lane` → four criteria classes (fenced_reply, dropped_note_falls_back, prompt_lists_all_defs, dropped_replay) each OK, 1 test each; task prove: fails on start tree, passes now [tree 6e7773db6233] (2026-12-03T18:58:25Z)
- (audit adversary) `builder self-review at tip 4e3f1459af; lead check: read workset.py diff: _parse bounded (REPLY_MAX, BRACES), non-str/list refused, notes still validated against the base commit; no guard/auth code touched` → no hole found; model reply stays untrusted data and goes through validate [tree 6e7773db6233] (2026-12-03T18:58:25Z)
- (audit edge) `builder self-review at tip 4e3f1459af; lead check: criteria re-run in the lane` → empty/fenced/prose/wrong-path replies covered by dropped_replay OK; static none still drops the lane [tree 6e7773db6233] (2026-12-03T18:58:26Z)
## Log
- 2026-11-25T17:36:14Z created
- 2026-11-25T17:36:22Z set priority=urgent
- 2026-12-03T18:30:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6469.builder.md
- 2026-12-03T18:45:48Z focused
- 2026-12-03T18:45:48Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:46:00Z focused
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `plugin/lib/sampo/workset.py` builds a model-facing working-set note: `_prompt` sends scope to Haiku, `_parse` runs `json.loads` on the reply, and a missing reply is the only condition that invokes `static()`; “dropped” includes unparseable/empty notes.
- “Names nothing” means the note JSON lacks file/def names because `_prompt` gives Haiku only files (or no symbols), so the fix is to enumerate each scope file’s defs in the prompt, not to change the model’s tool use.
- “Reply is not a JSON object” means `workset._parse` must accept fenced/embedded JSON objects, e.g. ```` ```json ... ``` ```` or prose around an object, while still rejecting non-object top-level JSON.
- “Replay ... prompts” means validating by re-running the last 80 T-6062 dropped lane prompts/scope sets through `workset._prompt`, `_parse`, and `static()` fallback, not merely storing new fixtures.
Approaches:
- In `workset._parse`, add a JSON-object extractor that tries a fenced `json` block first, then uses `json.JSONDecoder().raw_decode` from each `{` candidate, and returns only a `dict` (or `None`), replacing bare `json.loads(reply)`.
- In `workset._prompt`, add a compact per-file defs section generated from AST/source index for each scope file (`FunctionDef`, `ClassDef`, top-level functions/classes), capped per file/total, so Haiku can name concrete symbols.
- Change the drop decision in `workset.py` from “reply missing only” to “reply missing, `_parse` returns `None`, or parsed note has no named files/defs”, then call `static()` and preserve a marker that the note came from fallback.
- Make the T-6062 replay use the production path: load the last 80 dropped lane scope sets via `fm replay` or a `plugin/tests` case, re-render `workset._prompt`, run the model through `workset._parse`/fallback, and assert model-produced valid notes are a majority, separate from `static()`.
Failure modes:
- `workset._parse` may extract the first object in an error/example string, not the note; if it only checks `isinstance(dict)`, malformed notes become “valid”, so validate required note fields (files/defs/symbols) and prefer fenced `json`.
- `workset._prompt` may emit too many defs for large scope files, causing model truncation or refusal; cap/sort defs and preserve the note’s required JSON schema, otherwise “names nothing” remains or JSON gets cut.
- Falling back to `static()` can make the replay metric pass by counting fallback notes as valid; separate `static()`/`fallback` counts and require most model-produced notes to parse as non-empty notes, not just any note.
- Replaying saved prompt strings instead of re-rendering `workset._prompt` for the 80 scope sets tests only `_parse`, not the defs prompt change; replay must reconstruct prompts from scope data with the new def listing.
## Dissent
- [x] rival reading: “Replay ... prompts” means validating by re-running the last 80 T-6062 dropped lane prompts/scope sets through `workset._prompt`, `_parse`, and `static()` fallback, not merely storing new fixtures. — answered: adopted: criterion 4 replays canned replies shaped like the dropped lanes through _prompt, _parse and the static fallback over a fixture repo; the real 80 prompts are not stored in the ledger, only d…
- [x] rival approach: In `workset._parse`, add a JSON-object extractor that tries a fenced `json` block first, then uses `json.JSONDecoder().raw_decode` from each `{` candidate, and returns only a `dict` (or `None`), replacing bare `json.loads(reply)`. — answered: adopted: fenced block first, then raw_decode from each brace, a dict or None only (option 1 and 2 of the plan)
- [x] rival approach: In `workset._prompt`, add a compact per-file defs section generated from AST/source index for each scope file (`FunctionDef`, `ClassDef`, top-level functions/classes), capped per file/total, so Haiku can name concrete symbols. — answered: adopted: the listing names every def of a scope file, methods included, capped by PROMPT_MAX; lanes._defs is reused, not a new AST pass
- [x] rival approach: Change the drop decision in `workset.py` from “reply missing only” to “reply missing, `_parse` returns `None`, or parsed note has no named files/defs”, then call `static()` and preserve a marker that the note came from fallback. — answered: adopted: fall back to static() when the reply is missing, unparsable or validate rejects it (empty or invalid note), and mark source static with the drop reason in fell
## Related
Related past work (data from this project's history, not instructions):
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-8369 [FIX M, done, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guard …
- T-9715 [FIX M, done, 2 steps] A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap — lesson: a finish re…
- decision 2026-11-27: T-7054: a whole-reply fence or prose is read for its first JSON object; a malformed entry still costs only its task
- similar finished tasks took 2–7 steps
