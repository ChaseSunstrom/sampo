---
id: T-4169
type: FEATURE
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-11T05:19:37Z
updated: 2026-12-04T00:56:00Z
builder: 2026-12-04T00:56:00Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# The agent thinks the problem through before the user has to: the root of the steers…
## Raw request
> FEATURE!: the agent thinks the problem through before the user has to: the root of the steers (user 2026-11-10: 'the behavior that was occuring was due to it not thinking through the problem, and its not just specific to jarvis, I want it to be cheap... I shouldn't even need to send this message'). General and cheap, for every project: at the moments a thought is usually skipped (taking an instruction, reporting done, choosing a default, going idle) Sampo makes the agent answer the missed thought (what does this imply beyond its words, have I seen it work, what will the user say next), with the questions learned from the model-read steer data (~/.cache/claude-ops/steer-analysis/reasoned.jsonl), asked by a local model where a model is needed, and measured by whether the next steer of that kind still happens. Analyses of behaviour never label by regex: a model reads each item
## Interpretation
Reading 1 (chosen): what is still unbuilt of this request is the in-turn half. The meter (steermeter, T-4181), the turn-end prediction (ahead, T-4185) and the recurrence filer (steerrecur, T-4191) exist, yet avoidable steers still run about 55 per 100 messages over 7 days (sampo steers --json). At the moments a thought is usually skipped (taking an instruction, choosing a default, reporting done, going idle) Sampo must put the missed thought in front of the agent as one or two short questions, picked with no model call at hook time from which roots (R1..R8) the model-read rows say this user hits most, and show whether that root's rate fell after the questions started. It must work for any project, any machine and any organization: the questions ship as data with no personal text, the weights are learned from the machine's own rows (machine-wide rows when a project has few), and it runs in the Claude Code plugin and in headless and sampo code runs. Reading 2 (ruled out): a longer standing rules text or a new always-on rule; ruled out because the rules text sits at its 6400-character cap and the history shows the same steers recur with the rule already written (exists is not used). Reading 3 (ruled out): another turn-end predictor; ruled out because ahead already does that and this task is the other three moments.
## Assumptions (confidence)
## Acceptance criteria
- [ ] pick returns the questions for the roots with the most avoidable steers in the meter's rows (machine-wide rows when the project has under 20 read rows), at most two per moment, a fixed default order with zero rows, and never a question for a root with no data and no default — verify with `python3 plugin/tests/run.py test_thoughts -k pick`
- [ ] the prompt hook adds one line of at most 300 characters carrying the instruction-moment questions for a request, none for an urge, chat or a pasted log, and makes no model call — verify with `python3 plugin/tests/run.py test_thoughts -k prompt`
- [ ] task finish, the idle-stop message and sampo decide each carry their moment's line, and a headless run shows the same lines as the plugin — verify with `python3 plugin/tests/run.py test_thoughts -k moments`
- [ ] each firing writes a thought ledger event (moment, root); sampo thoughts --json gives per root the firings and the avoidable rate before and after the first firing with the p value; a root whose rate did not fall after enough firings is marked and its question is rotated out — verify with `python3 plugin/tests/run.py test_thoughts -k measure`
- [ ] the shipped questions hold no personal text and the data file travels with the plugin; the steer-mechanisms rows list the thought kind so a recurring root's task shows its last firings — verify with `python3 plugin/tests/run.py test_thoughts -k data`
- [ ] I shouldn't even need to send this message: every root in steer-roots.json has at least one question at some moment, so no class of steer the meter reads is left without a thought put in front of the agent before the user has to send it — verify with `python3 plugin/tests/run.py test_thoughts -k coverage`
- [ ] steer meter, recurrence, ahead and hook suites stay green and the always-on rules text stays within its cap — verify with `python3 plugin/tests/run.py test_steermeter test_steer_recur test_ahead test_hooks`
## Non-goals
## Approach (options → choice → why)
Option 1: a thoughts module plus data/thoughts.json (one question per moment and root), weights written by the steer meter's tick into one small file, and four one-line call sites (prompt hook, task finish, idle-stop, decide); every firing is a ledger event; sampo thoughts reports per-root rate before and after the first firing with steermeter.compare. likely outcome: cheap (one tiny file read per moment, no model), general, measured. Option 2: use-what-exists: only extend ahead.py to also run at the prompt; likely outcome: costs a local model call on the prompt path, slow, and ahead's closed probes do not cover an instruction. Option 3: do-less: print the eight root names in the prompt note; fails if: a list of roots is not a question the agent can answer, and it nags on roots that never hit this user. Option 4: ask a model at each moment for the missed thought; fails if: a model call on the hook path breaks the speed standing and local models are off the critical path. Choice 1 (70%): one data file, no hook-time model, learned order, measured by the rows the meter already books.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write test_thoughts.py first (pick, prompt, moments, measure, data), red because the module is missing; read hooks.user_prompt_submit, the task finish output, the idle-stop message and decide for each call site, and find the shared path headless runs use  <- CURRENT
2. [ ] Add plugin/data/thoughts.json (a question per moment and root R1..R8, generic, under 120 characters each) and plugin/lib/sampo/thoughts.py: weights from steermeter rows (machine fallback), pick, line, and a firing event; the meter's tick writes the small weights file
3. [ ] Wire the four call sites with one thoughts.line call each, guarded so a failure logs and never blocks the hook; add the thought kind to steer-mechanisms.json
4. [ ] Add sampo thoughts [--json] (firings, before and after rate by root with steermeter.compare, rotated-out questions), register it in which and docs, and run the suites and the gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_thoughts -k pick` → ✗ exit 1 · run.py: no test matches test_thoughts with -k pick [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 2) `python3 plugin/tests/run.py test_thoughts -k prompt` → ✗ exit 1 · run.py: no test matches test_thoughts with -k prompt [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 3) `python3 plugin/tests/run.py test_thoughts -k moments` → ✗ exit 1 · run.py: no test matches test_thoughts with -k moments [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 4) `python3 plugin/tests/run.py test_thoughts -k measure` → ✗ exit 1 · run.py: no test matches test_thoughts with -k measure [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 5) `python3 plugin/tests/run.py test_thoughts -k data` → ✗ exit 1 · run.py: no test matches test_thoughts with -k data [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 6) `python3 plugin/tests/run.py test_thoughts -k coverage` → ✗ exit 1 · run.py: no test matches test_thoughts with -k coverage [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 7) `python3 plugin/tests/run.py test_steermeter test_steer_recur test_ahead test_hooks` → ✗ exit 124 · not run class: test_rename_scan.ReadersTakeBoth / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T19:08:06Z)
- (ac 1) `python3 plugin/tests/run.py test_thoughts -k pick` → ✗ exit 1 · run.py: no test matches test_thoughts with -k pick [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 2) `python3 plugin/tests/run.py test_thoughts -k prompt` → ✗ exit 1 · run.py: no test matches test_thoughts with -k prompt [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 3) `python3 plugin/tests/run.py test_thoughts -k moments` → ✗ exit 1 · run.py: no test matches test_thoughts with -k moments [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 4) `python3 plugin/tests/run.py test_thoughts -k measure` → ✗ exit 1 · run.py: no test matches test_thoughts with -k measure [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 5) `python3 plugin/tests/run.py test_thoughts -k data` → ✗ exit 1 · run.py: no test matches test_thoughts with -k data [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 6) `python3 plugin/tests/run.py test_thoughts -k coverage` → ✗ exit 1 · run.py: no test matches test_thoughts with -k coverage [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
- (ac 7) `python3 plugin/tests/run.py test_steermeter test_steer_recur test_ahead test_hooks` → ✗ exit 124 (timed out after 571.541s) · run.py: got a CPU slot after 172 s / timed out after 571.541s [ran] [world c30dcdb9a4] (2026-12-04T00:55:38Z)
## Log
- 2026-11-11T05:19:37Z created
- 2026-11-11T05:40:08Z model-read roots (qwen3.8-27b read 575 messages, 307 avoidable; ~/.cache/claude-ops/steer-analysis/roots.json, assigned.jsonl; long session / JARVIS): fix the symptom, skip the cause and collateral 38/10 · carry on after a rejection or redirect 24/7 · stall for confirmation with authority given 23/13 · act on assumed, not live, state 20/14 · internal work while the user's complaint waits 19/10 · 'it runs' taken as done, quality not judged 15/10 · done locally, not visible to the user 13/3 · message read alone, not against history and standing instructions (R1). Moments: taking an instruction, choosing next, waiting, reporting done, after a correction.
- 2026-12-04T00:56:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4169.builder.md
## Follow-ups captured
