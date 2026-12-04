---
id: T-5290
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/tests/test_out_redact.py]
depends_on: [T-5033, T-5286]
source: user
created: 2026-11-19T06:13:37Z
updated: 2026-12-01T04:24:13Z
parent: T-4333
big_key: outroute
big_sig: 09221f25
harness_plan: big
batched_in: T-6793
---
# Task-text --out writers route through redact_local
## Raw request
> Child outroute of T-4333 (Inventories as tests): Task-text --out writers route through redact_local
## Interpretation
T-4333's Design, the interfaces this child touches:
- none names its files: read T-4333's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a handoff written with --out, a title card written with --out and an eval case folder written with --out carry no home path and no private term from the task text, and an unreadable private-terms list refuses each --out write instead of writing raw text — verify with `python3 plugin/tests/run.py test_out_redact`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write plugin/tests/test_out_redact.py first: a task whose title, steps and evidence hold a home-shaped path and a private term (the helpers private-term setup), then sampo handoff --out, the title card and evals add --out; each file is free of both, and an unreadable list refuses (red before the fix)  <- CURRENT
2. [ ] route each write through c.redact_local strictly when the target is an --out path: the cli handoff text, cli.write_card title card and the cost.eval_case files; the default state-folder writes may stay lenient
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:37Z created
- 2026-11-19T06:19:58Z set depends_on=['T-5033', 'T-5286']
- 2026-11-26T01:51:20Z batched into T-6793
- 2026-11-29T07:51:49Z follow-ups settled: f-c2738f64 x
- 2026-11-29T10:26:48Z follow-ups settled: f-d9528012 x
## Follow-ups captured
- [ ] FIX: A builder's commit that carries git conflict markers (<<<<<<< / >>>>>>> lines) in tracked files is refused at commit time (guard on git commit in a lane, or lane start/return check), with the files named: T-5706's WIP merge commit swept ma… (f-a4fd6212 discovered) — whole text: audits/T-5290.finding-a4fd6212.md
- [ ] FEATURE: a `;`/glob/stem-boundary test set for test_seen_terminal (none exists); cost.py:406 and cost.py:3100 share the `;` split (f-a7ddc529 discovered)
- [ ] FIX: sampo run's pool starts a worker on a task that still carries builder meta from an earlier lane brief, so task finish is refused in its lane and finished work stays active and unmerged (met on T-5084; serve.py _run_pool start vs cli.py cmd… (f-f07b349e discovered) — whole text: audits/T-5290.finding-f07b349e.md
- [ ] FIX: FIX: Remove the 5-hour usage window from Claude Code paths: budget.py (WINDOWS five_hour, subagent_pause, the 90% cap halving, the 5-hour note), hooks.py (subagent pause at 5-hour window, ~9285 lean note), watch.py (five_hour read at ~191-… (f-47203c23 followup) — whole text: audits/T-5290.finding-47203c23.md
- [ ] FIX: close gates in cli.py (scope, sensitive, docs, ptier at task_base callers ~2944-4930) diff from task_base, so a lane that merged trunk may be judged on trunk's changes; T-7292 moved the accept speed gate to core.lane_base; sweep the rest o… (f-fcedc6f1 discovered) — whole text: audits/T-5290.finding-fcedc6f1.md
- [ ] FIX: lane pilot reviews files this lane never changed: the 13:16-13:19 verdicts at tip 4fd122b0f cite ANDON.md, cost.py, louhi.py, rune.py, test_cost.py (absent from git diff db29d0bb2..4fd122b0f, which touches 8 T-3935 files only), so changes-… (f-108a9edf discovered) — whole text: audits/T-5290.finding-108a9edf.md
- [ ] FIX: FIX: task_base callers outside the close gates still diff trunk's files for a lane that merged trunk: prove --hunks/--vacuous/--same (cli.py 3764, 4086, 4109), prove.py:826, miss.py:91, split.py:131, map.py:794, objections.py:71, find.py:7… (f-7ae42118 discovered) — whole text: audits/T-5290.finding-7ae42118.md
- [x] FIX: the lead's whole-file leases from a focus outlive its work and block runner workers: at 01:45 2026-11-29 session e43fecc5 (the lead) still held whole-file leases on core.py, cli.py, serve.py, second.py and 3 test files under T-7608 (a task… (f-c2738f64 discovered) — whole text: audits/T-5290.finding-c2738f64.md
- [x] FIX: since T-7390 (lane new stamps base before focus) cli.py ~5737 first_focus = not meta.get('base') is False for every lane task, so a lane's first focus skips outcomes.record_stated, base_note and _preflight; key first focus on plan0_at like… (f-d9528012 discovered) — whole text: audits/T-5290.finding-d9528012.md
- [ ] FIX: _OwnView.files treats a failed git listing as an empty diff, so a baseline red in a test the baseline changed is forgiven (cli.py _OwnView.files ~9161 via map.changed ~1079; _baseline_forgiven fails closed only on None). Repro: make git di… (f-417a8677 discovered) — whole text: audits/T-5290.finding-417a8677.md
- [ ] FIX: task_root's rev-parse on a guessed lane branch returns '' on a 2 s timeout, so it falls back to p.root and evidence runs in the main checkout (cli.py task_root ~3909). Found by T-7922 audit (edge, LOW, plausible) (f-f3311d24 discovered)
- [ ] FIX: fm cost --days 1 crashes: cost.py:1024 retry_windows does 'key in failing' with a list key (TypeError: unhashable type: 'list'); a run-cache row's key arrives as a JSON list, not a tuple. Make retry_windows normalise keys to tuples, test w… (f-c3b40114 discovered) — whole text: audits/T-5290.finding-c3b40114.md
- [ ] FIX: under full autonomy sampo decide --ask --urgent (cli.py ~6876) still tells the model to ask the user now with AskUserQuestion: check autonomy before the urgent return; also ideas.py ~1020/1026 and core.py ~9717 and cli.py ~6938 ask via Ask… (f-12fc6868 discovered) — whole text: audits/T-5290.finding-12fc6868.md
- [ ] FIX: _gate_order (cli.py ~8304) filters on not r.get('affected'), so an affected-only row is treated as no run; check it against the whole-check rule (f-7748b12b discovered)
- [ ] FIX: FIX: full-autonomy prompts still tell the agent to ask mid-run with AskUserQuestion: cli.py:6876 (urgent ask), cli.py:6938, ideas.py:1020 and 1026, hooks.py:9050-9052; under the user's 'never interrupt mid-run' rule, decide with the defaul… (f-cd0184c2 discovered) — whole text: audits/T-5290.finding-cd0184c2.md
- [ ] FIX: test_train has 3 failures already on main HEAD bd3f3c2a07: CloseKnownRed x2 (forkcli fm check timeouts at 65 s) and ExcuseSitesKnownRed (cli.py _no_target_smoke excuse site, from T-8380 merge) (f-9dfce33d discovered)
- [ ] FIX: test_train ExcuseSitesKnownRed fails on main: cli.py _no_target_smoke (line ~2093) excuses a red without asking the lane's own tests and is not in ALLOW; failing on base 809a96a9dc too (f-26da102c discovered)
- [ ] FIX: test_train ExcuseSitesKnownRed red on trunk: cli.py _no_target_smoke excuses a red without consulting the lane's own tests (foreman/build, reproduced 2026-11-30) (f-bdcda8b5 discovered)
- [ ] FIX: task prove's red-run cap with no changed test file is a flat 120 s (cli.py, zero tests → max(1,0)): a code-only --run suite that passes after 120 s is recorded red (false proof). Same as HEAD; decide whether to scale by the suite's files o… (f-1dc6e909 discovered) — whole text: audits/T-5290.finding-1dc6e909.md
- [ ] FIX: a deleted tracked file is stamped with the task's newest edit (cli.py _task_view seen_gone), so a scope reason logged after that edit covers a deletion that happened later; stamp each deletion with the time it was first observed (f-d8fa98df discovered)
- [ ] FIX: lane brief scope misses the file that defines a criterion's CLI option: T-9071's criterion named 'sampo cost --native-record' but cli.py (the cost subcommand's argparse) was out of scope, so the builder stopped with an andon after 8 min. B… (f-957df46a discovered) — whole text: audits/T-5290.finding-957df46a.md
- [ ] FIX: wardhead attack() captures one task per attacker family, but the --ward-head help promises each rule miss captured as a task (wardhead.py ~711, cli.py ~13549): capture per miss, or correct the help (f-a52a2549 discovered)
