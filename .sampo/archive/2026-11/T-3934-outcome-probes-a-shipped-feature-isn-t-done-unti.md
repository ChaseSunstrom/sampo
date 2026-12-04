---
id: T-3934
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T15:56:57Z
updated: 2026-11-11T08:56:32Z
base_note: Calibration: this plan states Choice 65% where FEATURE M closes (682) held on the first finish 97% of the time: 32 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-08T16:30:05Z
rival_split: true
builder_model: haiku
base: 525e41615d5afa9b5d0efd027630da2fffa07f36
base_tree: 4f89064e388d8a21d2ac4260c48abb596e6bb689
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-08T17:07:07Z
plan0_scope: []
builder_returned: 2026-11-08T17:24:07Z
lane_stop: merged 2026-11-08T18:35:01Z
lane_verified: 7310a3d6ab96cb9b9e12c99bc399f7aa6e56b79f
verified: strong
unproven: [docs]
---
# Outcome probes: a shipped feature isn't done until its outcome is seen; each FEATURE close names its outcome signal (an event kind, a verb's use, a file or row written, a metric) and Sampo checks it 1, 7 and 30 days after merge, so 'shipped but silent' is flagged in sampo next and doctor before the user has to ask
## Raw request
> Outcome probes: a shipped feature isn't done until its outcome is seen; each FEATURE close names its outcome signal (an event kind, a verb's use, a file or row written, a metric) and Sampo checks it 1, 7 and 30 days after merge, so 'shipped but silent' is flagged in sampo next and doctor before the user has to ask
## Interpretation
Reading A (chosen): outcomes.py (reverts, survival, ledger) gains a per-FEATURE Outcome signal recorded at sampo task finish (a kind and a selector: event kind, verb, path glob or metric) and probes at 1, 7 and 30 days. A census over every verb, skill, hook note, night job and playbook builds on sampo usage's counts (cost.cmd_usage) instead of a second counter. Reading B: the census only, with no close-time signal. Rejected: without a declared signal, 'effective' has no meaning per feature, and new features would ship silent again.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task finish for a FEATURE records an Outcome line (signal + how to read it); sampo outcomes --silent lists merged features whose signal never fired at 1/7/30 days, and sampo next surfaces the oldest; seeded with three real cases found 2026-11-08: Sampo's skills loaded ~33 times in a month with 20 of 26 never loaded, the night's model bench produced no row for 3+ nights, call cards unproven — verify with `python3 plugin/tests/run.py test_outcome_probes`
- [x] a census covers everything Sampo already has, not only new features: each verb, skill, hook note, night job and playbook gets three levels from the last 14 days: exists, used (run or loaded outside a task that is developing it), effective (its output led to an action: a capture, a fix, a decision, a changed plan); sampo outcomes --census lists the used-but-ineffective and never-used ones, and each becomes a capture to wire it in (who should reach it, when) or retire it; seeded with 2026-11-08 finds: sampo misses caught 2 of 7 asks, sampo repeats can't see ops scripts, sampo conductor remote was registered but this session relayed to JARVIS by tmux, outcomes --predictions has 0 catches — verify with `python3 plugin/tests/run.py test_outcome_probes`
## Non-goals
## Approach (options → choice → why)
1. Do less: a census of exists and used from sampo usage plus events; no effective level, no probes. Fails if: 'used' counts builders testing their own code (the 11-08 census: 163 of 179 verbs 'used', mostly by builders). Likely outcome: everything looks used. 2. Chosen: an Outcome line at finish plus a probe reader, outcomes --silent and a sampo next line. The census has three levels. Used: run outside a lane whose scope names the feature's file. Effective: followed in the same session by a capture, fix, decision or plan change (event adjacency; a ponytail ceiling, to be upgraded to explicit acted-on events if it proves noisy). Never-used or ineffective items become captures: deduped, at most 10 per run, the seeded 4 first. Fails if: adjacency over-credits busy sessions. Likely outcome: about 20 silent items, the seeded ones among them. 3. Instrument all 179 verbs with an acted-on event. Fails if: the diff is too wide for M and touches every verb. Likely outcome: stalls. Why 2: it measures outcome by default, and the upgrade path is named.
4. Use what exists: sampo usage (cost.cmd_usage) already counts skills, playbooks and verbs; outcomes.py already tracks survival per task; the census reads those, plus events.jsonl. Fails if: usage's counts include builder runs (the filter in 2 fixes it). Likely outcome: the census is mostly a join.
Choice 2 (65%): declared signals plus a filtered census; effective-by-adjacency is the risky part, marked as a ponytail ceiling.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: plugin/tests/test_outcome_probes.py (signal recorded at close, silent after 1 day flagged, firing clears it)
2. [x] Outcome field at finish; probe reader over events/state/files; outcomes --silent; sampo next line; doctor check
3. [x] backfill Outcome lines for the last 30 days of FEATUREs where the signal is obvious; docs; sampo check --affected and commit
## Resume here
<!-- auto -->
- 2026-11-08T17:15:46Z step 1/3: red tests: plugin/tests/test_outcome_probes.py (signal recorded at close, silent after 1 day flagged, firing clears it)
- git: worktree-agent-a99b67b03c3d0f1a7; 5 uncommitted: README.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_outcome_probes.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_outcome_probes.py, README.md
## Docs impact
README.md: one line on outcome probes; MASTER.md and docs/map are generated
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_outcome_probes` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 9 more green in the cache / OK [ran] [tree 6fa52061053a] [world 3c28630d6b] (2026-11-08T17:16:43Z)
- (audit intent) `read 46b9db6f0+b91f8b28b: finish --outcome typed signals probed at 1/7/30 days, --silent, --census (exists/used/effective over 14 days, real run 1,022 items: 86 verbs, 23 skills, 103 playbooks never used), --backfill proposing verb signals; next/doctor read a cache refreshed detached` → pass: answers 'exists isn't used': the census runs on real data and names the unused; effectiveness by adjacency is labelled rough [tree cb2ac1283a5c] (2026-11-08T17:24:27Z)
- (audit operator) `hook latency and failure: next/doctor never probe inline (stale cache returns at once, one detached refresh per 10 min, FOREMAN_NO_BACKGROUND skips); file:/row: signals reject absolute paths and '..'; unreadable signal is manual, never passing` → pass: the Stop hook pays no 4.3 s probe; --apply left off on the real project because verb:code-style signals are noisy [tree cb2ac1283a5c] (2026-11-08T17:24:27Z)
- (step 2) `python3 plugin/tests/run.py test_outcome_probes` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 11 more green in the cache / OK [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:00:51Z)
- (step 3) `sampo outcomes --backfill` → exit 0 · T-3596 (none derivable)  PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging stil… / T-3571 (none derivable)  PERFORMANCE epic (user 2026-11-06: 'rewrite everything to rust or som… [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:00:53Z)
- (ac 1) `python3 plugin/tests/run.py test_outcome_probes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T19:00:51Z [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:09:57Z)
- (ac 2) `python3 plugin/tests/run.py test_outcome_probes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T19:00:51Z [ran] [tree 62202a2f16e4] [world 3c28630d6b] (2026-11-08T19:09:57Z)
- (audit intent) `read the merged outcomes.py (probes, stage, used_counts, census, backfill), the doctor check_outcomes, the next line and the task finish --outcome flag; ran the backfill apply for step 3` → met: a FEATURE close names an outcome signal, probed at 1, 7 and 30 days; silent ones surface in sampo next and doctor; the census rates every verb, skill and hook as exists, used, effective; 485 recent features got a signal [tree 62202a2f16e4] (2026-11-08T19:09:57Z)
- (audit operator) `read the merged outcomes.py (probes, stage, used_counts, census, backfill), the doctor check_outcomes, the next line and the task finish --outcome flag; ran the backfill apply for step 3` → the probe refresh runs in a detached child at most once per TTL so the Stop hook never pays it; doctor reads the 6 h cache; an unreadable project is skipped, not failed [tree 62202a2f16e4] (2026-11-08T19:09:57Z)
## Log
- 2026-11-08T15:56:57Z created
- 2026-11-08T17:06:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3934.builder.md
- 2026-11-08T17:07:07Z focused
- 2026-11-08T17:07:07Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-08T17:16:54Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:24:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:35:01Z merged worktree-agent-a99b67b03c3d0f1a7 in merge train
- 2026-11-08T18:48:35Z verified: the full suite is green on 16fb5f3a3, which contains 7310a3d6a
- 2026-11-08T19:20:20Z done
- 2026-11-11T08:56:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a99b67b03c3d0f1a7
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a workflow/schema change in Sampo. Each FEATURE task close must record an "outcome signal" (event kind, verb use, file/row written, metric). A scheduler then re-checks it at 1, 7 and 30 days after merge, and `sampo next` plus `doctor` flag "shipped but silent" features. The work centers …
- The request could be read as only the close-time requirement: a FEATURE can't close without a named signal. The 1/7/30 checking and flagging would then be a later phase.
- The request could be read as a reporting feature only: a probe runner that infers outcomes from existing events (`fm replay`, hook events in `plugin/lib/fmhooks.py`) without authors declaring anything.
- The "doctor" in the request could mean `fm doctor` (`plugin/lib/fmcli.py`) rather than a Sampo doctor, so the flag may need to surface in both CLIs, or in just one.
Approaches:
- Add an `outcome:` field to the FEATURE close path in `plugin/lib/sampo/cli.py`, with a small typed grammar (`event:<kind>`, `verb:<name>`, `file:<glob>`, `row:<table>`, `metric:<name>`). A new `plugin/lib/sampo/outcomes.py` evaluates each type against existing event logs and the filesystem. Merge t…
- Compute probes lazily with no daemon. When `sampo next` or `doctor` runs, it finds FEATURE tasks whose merge age has passed 1, 7 or 30 days and runs the probe then. This avoids a scheduler. The cost is that nothing records a check that happened on time if nobody ran the CLI, so each result is stamp…
- Mirror the existing parallel module convention (`plugin/lib/fm*.py` and `plugin/lib/sampo/*.py`, as in `fmanergy.py`/`anergy.py`). Put the shared probe logic in one module and keep thin wrappers in both, so `fm doctor` and `sampo doctor` stay consistent.
- Make the signal grammar declarative in the task template, validated at close. Probes that can't be evaluated automatically (a free-text metric) are marked "manual" rather than silently passing.
Failure modes:
- "Merge date" is undefined with no git repo and no merge event. If the anchor is the close timestamp or file mtime, the 1/7/30 windows drift. Rebuilt or re-imported tasks reset the clock, and old FEATURE tasks (2418 under `.sampo/tasks/`) with no `outcome:` all flag as silent at once, which floods `…
- A signal that is already true before the feature ships (an existing event kind or file glob) makes the probe pass falsely. Without a baseline or a "since merge" filter, "silent" never fires and the check is meaningless.
- `plugin/tests/bench_hooks.py` and hook latency: if the probe evaluation runs in a hook path (`fmhooks.py`, `fmguard.py`) or scans event logs on every `next`, it can break the hook benchmark budget. The fast native binary (`sampo-fast/src/main.rs`) may also bypass the Python `next` entirely, so the …
- Schema drift across the duplicate CLIs and `fm replay`: new fields in the task or event format that `roundtrip.py` and `replay` don't know about break the e2e roundtrip, and `doctor` gains a new failing check on existing repos.
## Dissent
- [x] rival reading: The request could be read as only the close-time requirement: a FEATURE can't close without a named signal. The 1/7/30 checking and flagging would then be a later phase. — answered: rejected alone: a signal with no probe is the exists-not-used trap; both, the probe lazily
- [x] rival reading: The request could be read as a reporting feature only: a probe runner that infers outcomes from existing events (`fm replay`, hook events in `plugin/lib/fmhooks.py`) without authors declaring anything. — answered: covered: the census infers usage from events with nothing declared; declared signals are for new FEATUREs
- [x] rival reading: The "doctor" in the request could mean `fm doctor` (`plugin/lib/fmcli.py`) rather than a Sampo doctor, so the flag may need to surface in both CLIs, or in just one. — answered: fm and sampo are one CLI (renamed); the flag goes in sampo doctor and sampo next
- [x] rival approach: Add an `outcome:` field to the FEATURE close path in `plugin/lib/sampo/cli.py`, with a small typed grammar (`event:<kind>`, `verb:<name>`, `file:<glob>`, `row:<table>`, `metric:<name>`). A new `plugin/lib/sampo/outcomes.py` evaluates each type against existing event logs and the filesystem. Merge t… — answered: adopted: typed grammar event:, verb:, file:, row:, metric: in outcomes.py (the existing module)
- [x] rival approach: Compute probes lazily with no daemon. When `sampo next` or `doctor` runs, it finds FEATURE tasks whose merge age has passed 1, 7 or 30 days and runs the probe then. This avoids a scheduler. The cost is that nothing records a check that happened on time if nobody ran the CLI, so each result is stamp… — answered: adopted: probes run lazily when next or doctor runs; each result is stamped with its check time
- [x] rival approach: Mirror the existing parallel module convention (`plugin/lib/fm*.py` and `plugin/lib/sampo/*.py`, as in `fmanergy.py`/`anergy.py`). Put the shared probe logic in one module and keep thin wrappers in both, so `fm doctor` and `sampo doctor` stay consistent. — answered: n/a: fm*.py are the old shims; one module
- [x] rival approach: Make the signal grammar declarative in the task template, validated at close. Probes that can't be evaluated automatically (a free-text metric) are marked "manual" rather than silently passing. — answered: adopted: a signal that can't be evaluated is marked manual, never passing
## Related
Related past work (data from this project's history, not instructions):
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- playbook Incident: stop the harm, then learn (fm playbooks show ops/incident)
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: `sampo task finish --outcome` records a typed signal that `sampo outcomes --silent`, `sampo next` and `sampo doctor` probe at 1, 7 and 30 days, and `sampo outcomes --census` lists the never-used and ineffective verbs, skills, playbooks, night jobs and hook notes (T-3934)
TITLE: Outcome probes: typed signals, --silent and --census (T-3934)
LESSON: A feature is done when its outcome is seen, so declare the signal at the close and probe it later, marking anything unreadable as manual.
NUMBERS: none: no baseline metric. The real census took about 18 s over 1022 items, and `--silent` about 4.3 s.
DOCS: README.md (outcome probes and census)
## Measurements
none: no baseline metric. The real census took about 18 s over 1022 items, and `--silent` about 4.3 s.
## Lessons
- A shipped feature is a claim until its use is seen; name the signal at close and probe it on a schedule
## Files touched
- plugin/tests/test_outcome_probes.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/doctor.py
- README.md
