# Sampo system map

## December 25 · Keeping the project queue useful

* The prompt hook checks the recorded schedule before treating a message as
  friction. A recurring health check can mention stuck lanes without opening
  another improvement round. A direct complaint still takes the usual path.
* In a managed application, the scorecard continues to measure every row.
  Only shipping delays and lanes waiting for a merge can open scorecard
  tasks there. The automatic self-check reports usage forecasts, wasted
  turns and missed Sampo targets as alerts. The Sampo checkout keeps its
  repair tasks and escalation behavior.
* A lead who started in the main checkout and changed into a nested worktree
  gets a return path on a brief or confinement refusal. The hint uses the
  session's project and the linked worktree's main root. Lane workers and
  unattended sessions stay confined. No hook changes the working directory.
* A model substitution due to the default rule or a usage hold is visible to
  both the operator and the calling agent. The notice names the model family
  and the rule. Existing routing and budget settings still decide the model.

## December 21 · How the recovery checks fit together

* `serve._record_session` links builder usage to a session. The ledger
  records weighted input equivalents. `scripts/sampo_flow.py` adds the
  four unweighted components separately and matches usage to verified IDs.
  Cache creation at the one-hour rate is already part of cache writes.
* `hooks._bash_touches` checks `_incoming_sync_paths` for staged-only
  files in a linked worktree. An unchanged incoming path can be omitted
  only with fresh merge metadata, a single base, matching index, no
  recorded resolution and no later write. Uncertain paths still count.
* `backtest.cmd_backtest` can ask `replay.events` for compact per-call
  matches and byte counts. Other consumers still receive normal events.
  The four read cards are documented in the builder and role instructions.
* `lanepilot._first_round` calls `firstround.check` on eligible Sampo
  first reviews. The default is advisory. The explicit relay counts
  distinct trees per failed check and escalates at three. Neither route
  can approve a task. Independent review, tests and landing remain gates.

## December 21 · Worker exits and retry decisions

`scripts/sampo_flow.py` reports `worker_exits` alongside `launch_cohort`.
The former joins the latest launch to a single exit by task and session.
It lists unresolved task IDs with their recorded holds. A zero exit never
supplies verification. The latter measures independent delivery over the
interval. Read live process fields only in the runner's PID namespace.

The evidence CLI compares three persisted observations before repeating
a step or criterion. An unchanged command, tree, environment and failure
request a new diagnostic probe. A successful tool exit is still subject
to the ordinary evidence and closure checks.

## December 21 · Reading partial runs

A successful runner record with `partial: true` can contain `partial_jobs` and `n_partial`. These name jobs that reported skips or expected failures. A class can have multiple such tests and still count as one job. The index stores identifiers without skip text. Missing or oversized indexes require the original checks.

For a scope limited to the original briefs, set `RECORD` to the runner JSON and `SNAPSHOT` to a read-only Sampo project snapshot. Use the same task selection and environment as the original, supplying any missing prerequisites.

```sh
python3 scripts/sampo_queue_checks.py "$SNAPSHOT" --scope open --partial-record "$RECORD"
```

The `partial_retry` field identifies affected briefs and the methods still requested there. Add `--task ID` once per original brief to narrow the scope. Add `--run` to run one diagnostic retry after fresh discovery. For a failed job, use the separate `--failed-log` option instead. Its text parser checks both versions of the runner footer and keeps the precise job names when the summary groups failed methods by class. Neither option changes task state or combines old results into proof.

## December 21 · Queue diagnostics and review safeguards

Use a disposable Sampo checkout and read-only project snapshot. For example, set `SNAPSHOT` to that snapshot and `PROFILE` to a local runner's `.json.classes` sidecar from a representative full check.

```sh
python3 scripts/sampo_queue_checks.py "$SNAPSHOT" --scope open --batch-methods 700 --batch-cpu 20 --class-costs "$PROFILE"
```

The command prints a plan. Add `--run -j 1 --deadline 1200` for one diagnostic invocation. The class CPU budget estimates historical local cost once per distinct class. Startup, host conditions and code changes affect actual usage. Keep an independent runtime deadline. Class IDs from the profile only supply prices. Every command comes from current test discovery. Untimed, fully resolvable briefs can share methods. Missing measurements, per-command time limits and unsupported commands require separate review. An open task can be blocked or batched. This tool never authorizes a launch or completes a task.

In `lanepilot.py`, a configured local fix excludes automatic paid extra rounds and recovery. An unreadable profile holds that path. Standalone model card chains in `callcards.py` share the existing eight-attempt limit across nested steps, corrections and fallbacks. `auditrun.py` preserves missing prices across retries. `measure.py` suppresses unsupported dollar or token savings. Review sweeps publish progress under the project state directory. The scheduler respects the live lock and the owner enforces its own progress timeout. See [recovery decisions](../DECISIONS.md) for limits and recovery.

## December 21 · Private full-check admission

T-14734 checks the current session's actual kernel quota against the application watcher. For a full `python3 plugin/tests/run.py` gate that still needs to run, `sampo check` reports the observed ceiling and local slot estimate and exits with a wait refusal before launching any gate. A valid cached check and targeted checks stay available. Wait for the foreground rule to lift. A timeout stays incomplete. The guard covers the full suite with runner options such as `-j 1 --timeout 520 --deadline 1650`. Arbitrary shell wrappers are outside this check.

## December 21 · Private batch and capacity changes

**Sweep briefs.** Preview with `sampo batch --sweep old_name --to new_name --glob 'src/*.py' --json`. On the same focused task, append `--briefs --expect DIGEST` using the returned digest. Pass one entry to each builder, or request just one with `--only-shape HASH`. These are task instructions. No worker launches and no new task, grant or proof is recorded. Check the contracted behavior after the literal edits. Repeat the original preview with `--check-empty` on the integrated checkout. A selection with no tracked UTF-8 text or with any remaining site fails. Match-free text alone cannot prove a correct edit.

**Combined review.** For a live host with eligible member tips use `sampo lane train HOST --batch-union`. Give the reviewer the exact packet. A fresh combined review needs both unchanged header lines, its verdict and concrete evidence for the intent, edge and adversary lenses. Submit the same command with `--land-reviewed FILE` only after approval. Publication requires the current individual reviews, ordinary landing permission, the union check and unchanged source and review inputs. A new commit, criteria change or revised report requires another preview and review. Host completion remains a separate operation.

**CPU and deadlines.** Check `sampo cpu when` for foreground rules. Inspect the actual session's `cpu.max` and `cpu.stat` alongside host load. A full Sampo runner under an active rule receives a share within the configured budget. The CLI checks that a recorded quota matches the kernel limit before reporting it. An interruption gives no verified task credit. Recheck availability after the foreground application exits and the watcher completes its grace period.

## December 21 · Private sweep queue candidate

`cli.cmd_batch` sends explicit site actions to `edit.cmd_sweep`. A normal preview still returns groups, symbols and a digest. A queue pull skips that analysis. `edit._sweep_changes` scans tracked text for exact single-line replacements. A queue stores each site as a path and line number plus the before and expected after hashes. The state lives in `sweep-<digest>.json` under the same project state directory shared by local worktrees. Only the owner receives a new receipt. Reuse the same literal rule, destination and glob throughout.

For example, in an already focused fixture task with a matching scope and runnable checks, request work with `sampo batch --sweep old_name --to new_name --glob 'src/*.py' --claim-site --json`. Read `site`, `requires_edit` and `token`. Use the existing guarded editing tools only if the requested edit is outstanding. The replacement covers every literal occurrence on that one line and preserves its ending. Run `sampo task evidence TASK --run 'CHECK'` for each declared check, substituting the task ID and its command. Repeat the original request with `--settle-site TOKEN` in place of `--claim-site`. Use `--fail-site TOKEN` for a failed attempt. A receipt does not authorize a bulk write. Do not mix this mode with bulk apply.

`remaining` counts pending, leased, held and drifted sites. A null site can mean that other workers hold every remaining lease. After expiry the next pull can recover a claim. Inspect the changed checkout before dealing with drift. A third lost lease or failure holds the site for review. `verified` stays false in every response. The queue leaves the task, its acceptance boxes, review and landing to the ordinary gates. The queue does not coordinate separate machines.

## December 20 · Close and proof path

The close runs the acceptance commands, records results and checks linked tests in `plugin/lib/sampo/cli.py`. For a required hunk proof, `_ablate` selects tests and `task_prove_hunks` checks an unchanged control in a scratch tree, then reverses edits one at a time. A failed control blocks proof. The runner rechecks the first failure on a reversal. Its completed failed class and an interrupted class have different meanings. Later checks and the close still own the final decision.

In the private T-14728 follow-up the caller derives bounded literal names for automatic reversals only. `plugin/tests/run.py` orders existing jobs after cache selection and splitting. Current-input known failures retain priority. Child tests cannot inherit the hints. Under T-4600 the `proof` step in `close_steps` and `sampo.outcomes.gate_report` measures this whole phase separately from `affected`. Historical rows have no separate proof measurement.

## December 18 UTC · Application CPU controls

The cpu.py watcher samples processes every four seconds. The shared cpu.json stores rules, applied limits, prior settings and actual service stops. A private lock coordinates samples, caps, idle settings and rule edits. An edit during a scan invalidates that scan. Only restoration and changed status need durable writes. The ordinary last-sighting clock stays in the watcher. A restart with caps gets one 15-second grace period.

On the repair branch, sampo cpu when APP PCT accepts --pin auto or --pin off and --pause-unit sampo-jeff.service or --pause-unit none. Existing rules retain their settings on a percent-only edit. Pinning defaults off. A matching rule can request the upper half of physical cores with sibling threads, restricted to the unit's current allocation. If topology or prior allocation is unreadable, the quota still applies and the JSON status counts unpinned units. The watcher changes whole systemd units. Only use a rule where all programs sharing the target scope can be capped. Existing default model-service behavior is preserved. No unrelated service is accepted for restoration.

Use sampo cpu when list --json for rules and failed updates, sampo cpu when off to restore prior masks, quotas and stopped services, and sampo cpu lifted to check recorded caps. A service that was inactive stays inactive. No CPU rule or live service was changed during verification.

## December 18 UTC · Staged delivery path through 8e1bc1ab9b

* The status line reads a cached dependency summary. `lane new --gating --dry --json` previews a single eligible dependency root on the already checked-out landing branch. A pause blocks it. Creation rechecks task state, holds, configuration identity, branch and default-branch ancestry under the binding guard.
* Scope and audit use `lanes._reviewed_train_change` only for a unique, explicitly titled two-parent task merge delivered as the direct second parent of its wrapper. The nonempty changes at the reviewed fork, task merge and first-parent delivery must match path, mode and both object IDs. A conflict edit, unrelated file or trailing train commit prevents substitution.
* `_verified_member` requires a verifying task, explicit integration and strict proof settings, accepted and reviewed tip, no open changes request, clean checkouts and the task's published whole-suite verdict. The exact original cover and current HEAD must both have standing full passes under the current command and environment. The host's green cannot supply the member verdict. The existing native completion checks still apply.
* Live branches must be contained. For a verified member, `_only_train_amends` compares at most 64 additional single-parent reflog commits against the exact lane contributions. Each requires an identical parent and tree. A different parent, extra edit, malformed read or unproved history stays held. Branch removal still checks the default branch.
* `_merge_range` preserves the source of an earlier accepted landing through a tree-neutral history join. A duplicate title alone is insufficient. Incremental reads that cannot locate the first parent of such a join require full reconstruction.

## December 18 UTC · Repair branch through 079890a751

* lanes._all_review_waits checks fresh branch tips, the pilot's existing gate key, pending result and review state before automatic land. watchdog._start consults it after the pause and cooldown checks. The census format and manual land remain unchanged. overrun.queue always scans on final stop confirmation.
* cli._tests_linked requests only test links on a cold map miss. The full project map and the short read use map._test_links. Reviews that require change history still load it.
* serve._runner_fix consults recall.fix_pointer on a fresh direct session. At most 40 recently verified candidates are read. The launch event records the pointer decision on successful dispatch. A conflicting terminal session identity marks the join untrusted. solving.report reports missing inputs alongside outcomes.
* sync.cmd_sync checks enablement before migration or export. The mirror excludes the two process identity fields. Explicit imports can still recover existing conflicts. Setup journals stay local. Sandbox suggestions use ledger evidence across ports without adding permissions.

## December 18 UTC · Dispatch, local models and evidence

* serve._run_pool shares time, spend and token bounds with the outer run loop. A deadline stops new work and lets active jobs finish. A planning halt no longer reserves an urgent slot. The runner checks only a dated orphan summary during selection. The single background reader includes archived ownership and does not authorize checkout or approval.
* The optional FOREMAN_WORKSET=embed path pairs screened base failures with complete, numbered lines checked against the Git blob. The normal first Read remains available. A repeated range in the same session can shrink once after a matching full response. The next request can read it again. A change of file, brief, owner, sensitivity or session invalidates the shortcut. Read counts are unknown without transcripts. The per-class guard switches off embedding after at least 20 embedded examples with a first-pass deficit above five percentage points against a nonempty plain comparison.
* moonscale.order_by_depth compares only existing eligible unpriced endpoints. An unknown GPU queue keeps prior ordering. The optional foreground server needs operator use, an enabled local model, one free GPU turn, RAM and VRAM headroom and confirmed full offload. It binds only to 127.0.0.1. It has not been run on this hardware. Profile edits are serialized with other configuration writes. No server or automatic model call was enabled.

## December 18 UTC · Local-only builder admission

On this repair branch SAMPO_LOCAL_ONLY=1 or FOREMAN_LOCAL_ONLY=1 restricts model calls to compatible keyless, unpriced loopback profiles and stops CLI fallback. The regular session queue uses agent CLIs. The restricted path for a small coding task is a configured profile, a local lane brief and a direct code builder. Selection uses the existing purpose and score ordering. The dispatcher checks the saved model name and profile again before launching. The model client's local_only, _require_local and _open_probe functions recheck the destination. The same restriction reaches the idea and shadow children. A stopped local builder leaves its lane for review without an automatic handoff.

The restrictions do not force a local service on. On this machine local-models-off was present, dated 2026-11-28. The configuration had 20 profiles, including 13 loopback chat entries matching serve._code_profile. A configured name proves neither that weights are loaded nor that the service is Basalt. No service setting was changed. The model client cannot determine whether a local server itself uses an upstream. Keep independent review, verified return and publication gates in place.

## December 18 UTC · Builder admission and publication

Use the live manifest, brief and source digest. Prepare the native plan, criteria, exact paths and dedicated worktree first. After focus, run `python3 -B scripts/sampo_lanes.py --check-builder T-ID path1 path2` from Sampo, substituting the real task and files. Repeat the flag for each new independent builder in that batch. Use a nonzero exit to hold dispatch before a model call. The screen is for fresh starts only. It requires an active, exclusive owner on the current build and tree, no listed dependency or batch, explicit goal, unchecked criteria with commands and disjoint exact scopes. It checks for dirty lanes and changing inputs. It never evaluates the commands. It rejected an already-built T-13679 in 0.28 seconds and a captured T-11517 in 0.27 seconds. All 87 lane and flow tests passed.

This screen is advisory. It does not reserve work, assess whether a command proves the goal, enforce local model routing or prevent publication. Keep native checks and the independent diff review. Compare each returned tip, correction and acceptance command against the original brief. Use a temporary directory outside Git for checks that depend on repository discovery. The coordinator may supervise up to four builders and two reviewers on independent work and reduce width when host or review capacity falls. Use only one publisher. Start a fresh scheduler trial at two only after the boundaries below are tested.

The design review identified ten ways a running scheduler could trigger publication or follow-on effects. Examples include serve._integrate_lane, the merge pool, pilot sweeps, train._publish_wave, fast-forward, hand close, post-merge reversal, re-exec carrying lanes, release and deployment hooks. Some require additional policy. The roles parser alone cannot stop those paths. The local route in models._resolve can select cloud when local is unavailable. Permission to use a local model does not enforce local-only operation. Prefer a bounded worker entry with a fixed list of fresh lane IDs, no main checkout write authority and no publisher loop. Test denial of other projects, paid fallback and unapproved egress with fake services. Preserve all spending controls. Keep the old stopped processes paused. See the private coordination file sched/design.md and the local code for the path list.

## December 18 UTC · Runner boundary

In plugin/lib/sampo/roles.py, parse_roles accepts integer caps but apply_roles rejects build=0 and land=0. In serve.py, the single-task and money-limited routes force one worker. The parallel path can involve a pilot or direct integration. The train marks intended merges, checks ownership under a publication lock and then fast-forwards. In lanes.py the explicit integration branch requires first-parent task identity and its own receipt. See [the hand-close analysis](LANE_REVIEW.md) for the consequences of nested merges and folded dependencies.

## December 18 UTC · Local evidence and intake

* `cli.cmd_check` selects [check deliverable](check-deliverable.md) before ordinary project gates. `deliverable.py` uses the Office readers and local CSV and note files. It returns 0 for success, 1 for failed checks and 2 for invalid inputs. Choosing this check still requires a task contract.
* `work.workspace` creates the task directory under the configured state root. On Linux it pins the parent descriptor while creating the child. `inside` tests containment at the time it is called. A path returned to another tool is not a permanent write capability.
* `connectors.cmd` discovers [connect listen](connect-inbound.md) on demand. The loopback receiver checks signatures, request bounds and private replay receipts under the project lock before `cli._create`. Its tasks start captured. No listener starts on installation.
* `wired._default_trees` builds the automatic paths from the same parse as the full graph. `_project` copies only ancestors affected by filtering. The next invocation reads the source files again.

## December 18 UTC · Start, completion and reporting on fec85cdc27

* On the first start of a boot, hooks._heal_note calls py.heal. If Git cannot trust a clean index, the fallback checks real paths, including skipped files. One missing top-level directory is remembered only within this call. Recovery still checks the index lock, original path, blob and file identity before replacement.
* The lead reads targets.turn_waste_causes and selfcheck.turn_waste_fix. Multiple refusals may share a turn. The cause total controls ranking. An unchanged derived capture with the same cause and leading label can carry the new measurement without another brief.
* For a FEATURE, train._close_refusals and wired.safe_gaps use the same planning fields and ambiguity rules. wired._lane_rows checks a new declarative command by its literal NAME, independently of its handler.
* live.report separates the local display from the submitted session identity. In factory.serve.install_units a named HTTPS endpoint defaults to the agent alone. The explicit local proxy mode also manages a loopback hub. factory.machines.Machines.report can confirm stored live fields and usage IDs to the reporting machine. See [Factory](factory.md) for compatibility and [the source review](factory-security.md) for trust boundaries.

## December 17 UTC · Review, retries and observable state on the recovery branch

A local task has distinct observations at intake, assignment, return, merge, close and verification. A previous commit subject only proposes a match. A clean Git trial, current return, matching review, passing criterion, linked pass and post-merge command receipt are separate facts. Consult the private indexes described in [the lane review](LANE_REVIEW.md) for the frozen recovery snapshot.

* serve._batch reloads the selected owner before dispatch. Closed or archived heads cannot be reused by serial fallback. A rolling fill may select another eligible brief.
* lanes.lane_trailers reads the lane's own Git directory. The eligible task and its declared batch constrain inherited titles and change lines. During verification, lanes._pm_behind_settle restores the exact merge including prior exclusions before the next check after a retry or cached parent verdict.
* cli._finish_change checks proposed documentation impact on a temporary brief before paying for verification. The final close reads the actual persisted state. The scope and the named documents stay separate.
* smith.unfinished inspects regular journal and lock descriptors without blocking on a FIFO. scripts/sampo_paused.py flushes and syncs the replacement record before publishing it. A failed write removes the temporary file.
* targets.py and measure.py use an aligned observation window and full ledger counts. watch._station_snapshot handles the train and operator gauges independently when an intervening poll omits a reading.
* serve._notify_args checks the local declaration before connector discovery. gateway._route checks the expected connector, and perms.update_notify manages exact notification allows across an update. Local tests use only disposable targets.

## December 17 UTC · Close checks, retry ownership and model evidence

A finish invokes the criterion runner in cli._task_finish_body before cli._close_affected. For ordinary strict integration, cli._linked_inputs fingerprints the checkout and environment and core._stamped_runs reads a bounded set of native receipts. cli._linked_receipt checks every stage. Reuse ends after 900 seconds, any missing or altered evidence, a later conflicting check or changed inputs. An oversized set can reuse its own fresh shape result and still records the linked obligation for a full run.

The queue's retry selector in serve.py consults train.retry_refusal_held before consuming a retry slot. A live writer in an owned process group prevents review handoff. pilotsig._finish_group handles the final group check and ideas._reap closes inherited reader pipes after a timed-out drain. Detached sessions need separate observation.

callcards.py reports the responding model and paired grades. cardauthor.py checks observable generated outputs and intentional refusals. scorecard.fix_round counts distinct reviewed tasks with blocking findings or revision requests over seven days. It provides a diagnostic and does not open a new queue item.

## December 17 UTC · Planning, supervision and waits

The planner reserves metered capacity before dispatch and records omitted IDs before another attempt. A repair may use a stronger model on the same explicitly unmetered endpoint if the whole answer fits. The verifier retains the per-record wait for a release and now bounds cumulative waiting across a pass. Later runs pick up pending records.

`sampo say` accepts an explicit local recipient with one of five request types. The recipients are resolved when queued. Builders, the runner and pilots have separate observations. The command neither grants a decision nor launches a model. `sampo watch --timeline` projects recent activity from bounded tails. Use `--zoom stage` for grouped counts or `--until` with a UTC timestamp for a cutoff. Each source is limited to 256 KiB and 1,500 recent complete lines per log. A lane is grouped by task. Unattributed events remain machine-wide.

The sandbox records up to 64 network decisions per job. `sampo sandbox learn --json` summarizes observed public endpoints from recent records without DNS queries or permission changes. `scripts/sampo_selfcheck.py` runs private fixture diagnostics on a clean, trusted linked checkout. It cannot issue a production receipt.

## December 17 UTC · Verification, queue reads and review retries

* The verifier checks available space on state, scratch and checkout filesystems before allocation. During verification commands the default stop handlers unwind child processes and release ownership. Hard termination can still leave scratch behind.
* A strict whole run can emit linked_suite_pass. The verifier pins the original deferrals, revision, tree and environment and checks the runner's own record and actual supplementary commands. The ledger compares the precise predecessor attached to each deferral. A later rerun, different command or outstanding plugin test keeps its own obligation. This event conveys no whole-project check or release authority.
* Pilot sweeps, hooks and train dispatch consult the same exception budget. The resolver checks the review request, lane, worker and commit at each delayed write. A new commit still needs review. A spent request retains its alert.
* Lead queue and inbox views can request limited output. `sampo task evidence T-1234 --ac 1,3` uses the stored commands of a single task with distinct explicit criteria, up to 16 at once. It checks the brief and checkout again, records each result separately and stops at a failed or incomplete result. Decisions and approvals stay separate.

## December 17 UTC · Batch evidence and worker handoffs

* A strict native suite runs against one revision and environment. lanes._pm_cover and the delivery record determine which obligations it can settle. A late extra can reuse a delivered same-revision suite. cli._shape_proof may skip repeated shape work while all additional and linked checks retain independent obligations.
* A resuming builder keeps its return until launch. A return ticket binds task, worker, checkout and tip through retries. scripts/sampo_flow.py reports counts and IDs by recorded cause. scripts/sampo_lanes.py --stale inspects the wider historical bindings without assigning a worker.
* Batch membership uses up to 20 outcomes over 14 days with five required and a fallback of four. A bisection defeats a later success for that host. New bisections persist on the host. A compatibility scan covers only the last 2 MiB of the old ledger. Group size leaves simultaneous worker limits unchanged.

## December 17 UTC · Ownership during integration

* The strict verifier can own an older merge while running the suite on a newer revision. The merge file records run_at, the attempt, PID and process start. The runner claim also has a heartbeat. The sweep can recognize the same active verification while preserving individual acceptance checks. The claim has no evidentiary value until the runner finishes.
* serve._next_retry skips unchanged laneless refusals. train.close_landed verifies the merge and checkout under the task claim after releasing the shared land lock. A later change to the task, branch or retained checkout can still stop it.
* The metric for verified delivery now requires the current done state, strong close and completed linked checks. The separate strong_closes counter lets operators see the difference. A batch receipt is distinct from acceptance and closure.
* docs/NO_PROSE.md inventories instruction sources and enforcement. A cached negative search in callcards.py can only avoid a repeated lookup on an unchanged, complete inventory. A positive offer still requires a fresh match.

## December 17 UTC · Recovery and publication

* A raw inbox request, a returned branch, a task close and a post-merge verification record are four distinct things. scripts/sampo_flow.py uses runway.Deliveries and the live task status to reconcile old events. A historical lane command can print done while the task is still verifying.
* scripts/sampo_reconcile.py --inbox-recovery reads only Sampo's request metadata and Git objects. It reports possible matching commits and new test names. The normal plan, acceptance, review and close gates remain authoritative. Each proof has to survive later work.
* lanes.py groups post-merge checks by effective requirements. An interrupted receipt is reusable only for the same verified inputs. An extra check can fail while a separate standard-only prefix qualifies. The scheduler must hold conflicting or timed-out work. Use the runner that owns the claim for publication.
* core.py maintains versioned metadata indexes. The prior reporter can keep updating the old paths without displacing the current indexes. watch.py distinguishes event time, sample time and publication time and limits raw reads to 20,000 lines plus a byte cap. The time-window optimization assumes chronological logs.

## December 17 UTC · How work reaches an accurate verdict

* Intake classifies outside the project lock. cli._apply_placed checks an open join target again while filing and saves its step and log together. A proposed join can become a separate capture. The new brief, JSON response and ledger reflect the result. The earlier near-repeat fold remains log-only.
* pilotsig.resolve publishes the worker PID and its file reservation. A child that runs first may wait once for publication and recheck the claim. Overlapping paths and unresolved ownership remain blocking conditions.
* cli.cmd_audit prepares reviews, lanepilot._brief_text supplies evidence and auditrun._embed compares complete diffs. A local review receives one full copy when the evidence is identical apart from abbreviated Git index IDs. Partial or different copies remain available.
* cli._proof_snapshot pins changed paths with _OwnView. For a single named change predating the start, core.reverse_early_change reconstructs an isolated comparison in a temporary index. A required close can stop at the first surviving reversal. An explicit audit remains exhaustive within its budget. No task rating replaces the full merged-tree verdict.

## December 17 UTC · How work moves after a batch split

* A task owns its acceptance criteria, steps and evidence. An open batch owns scheduling of its bound members. core.open_deps reads their outstanding external waits. core.wait_cycle follows only the reachable task and host graph before task set, replanning from a capture or a missing-symbol lane can add a wait. Existing damaged queues are visible through scripts/sampo_flow.py --batches. scripts/sampo_unblock.py prepares detached copies and stores a reversible per-file journal under operator-held locks.
* For released work the old host retains batch_verify and dependencies. cli._proof_required checks independent completion and original checks. cli._settle_batch can credit current batch members only. The original host can still verify after its last member leaves.
* plugin/tests/run.py reports partial success in its aggregate footer. lanes.real_run reads it before automatic closure. core.run_result retains partial status even if more output follows. Strict task finish and recorded proof reuse reject incomplete results.
* Timer checks in night.py call update.auto_tick only for eligible installed releases. session.refresh previews a local command. Explicit delivery uses an owner-checked idle Stop, a durable pending record and one pane. These controls are separate from dispatch. An explicitly configured local exam author is selected in louhi.py. Grading and promotion remain separate in rune.py and placebench.py.

## December 17 UTC · From a resumed worker to a verified batch

* In plugin/lib/sampo/serve.py, _launch_lane_session records worker PID and process start identity with resume acknowledgement while dispatch still owns the lock. The pilot sweep uses an atomic timestamp. If persistence fails, a local per-project timer throttles retries until the next sweep interval.
* In lanes.py, _brief_gate and _resume_capacity share _trainable. Parked conflicts and review holds do not occupy the train backlog. A missing brief or unreadable checkout still counts conservatively. Actual landing verifies the review again. In cli.py, affected uses the lane's own base unless the caller supplies a comparison revision.
* pilotsig.resolve reserves incoming file hashes for live conflict workers. A detached worker checks the reservation again before counting an attempt. pilotsig._served and train._review_ask use the builder's current launch. Retrying after an exception remains bounded by commit. All original acceptance, review and publication checks remain in force.
* A verifier can share a complete uncached result including extra checks only at the identical Git commit with the same ordered command list. _pm_probe_wait also examines later batch members. A claim or record change between planning and publication invalidates that member. The final write still compares the record under lock. overrun.tick confirms a suspected stall before terminating a registered verifier.
* targets.py shows the seven-day train rate and historical exact proof coverage separately. cost.py checks usage counters and consults a valid session clock when a message clock fails. bench.py samples Claude Code once per authorized comparison or soak. The site reports missing and mixed releases explicitly.
* After a local integration, scripts/sampo_warm.py can precompile changed tracked modules under plugin/lib. The previous commit selects the files. With --apply, the helper verifies the working sources and emits checked-hash Python bytecode. The CLI can read those files even with bytecode writes disabled. This cache is independent of task verification.

## December 17 UTC · Crash recovery after verification

A verifier in plugin/lib/sampo/lanes.py writes the verdict and a receipt_pending marker together. The marker holds the publisher identity and a unique delivery token. The lane_verified event carries the token alongside the merge and task. The publisher clears its own marker after the event. If it dies, _pm_recover_receipts checks the ledger before changing a record. It clears an acknowledged marker or returns the unchanged, unacknowledged work to verification. A replacement decision or a live publisher takes precedence. pm_ensure can wake a worker when this is the final outstanding operation. Legacy greens have no token and are outside this repair.

Run `python3 scripts/test_sampo_receipts.py` on Linux to exercise a fresh batch and a process exit on disposable history. The test uses synthetic checks. It does not examine, authorize or update a live task. Verify a real task against its own return, review, acceptance, merged revision and outstanding commands.

## December 17 UTC · Planning and verification ownership

* The planner in serve.py supplies at most four brief, redacted goals for unresolved consolidated members. It checks the old drop record in both directions. The ordinary fill writer checks existing criteria, numbered evidence, current ownership and the original inputs before writing. The scope estimator, test ownership classifier and file gate share core._verify_scope. Only module names expand wildcards.
* lanes._pm_claim gives each individual or group claim an attempt ID. A late release must still match the process, ticks, task and target. Individual results recheck both identity and obligations inside the post-merge lock. A changed obligation keeps the newer checks and returns the record to pending. Matching a review still requires the correct task, branch and revision.
* Detached workers can request a shared memory.high through cpu.py. It is off by default. The parent and child read the same normalized environment, doctor reports the proposed target and a worker without a suitable delegated controller runs normally. There was no live controller test.
* The placement cache incorporates the grader version. The comparison path in louhi.py checks the target before saving a run, and bench.py points Sampo cases at the frozen project map in their own archive. Neither mechanism grants production adoption.

## December 17 UTC · Parallel acceptance and feedback

* After repo-shape checks, the long acceptance pool in plugin/lib/sampo/train.py takes a numbered slot and a task-specific file lock. A batch can reserve up to seven additional waiting peers with nonblocking locks. A covered ticket yields the slot to an uncovered waiter and retains its place for fallback. Kernel lock release handles process exit. The stored attempt identity guards green, retry and discard writes.
* The command `python3 scripts/sampo_flow.py --batches` identifies circular waits and lists outside_roots by distinct dependent units. Run `python3 scripts/sampo_queue_checks.py <Sampo-state> --scope cycle-roots` on a disposable checkout for the deduplicated test plan. Selectors must agree with runner discovery. No task text is executed as a shell command. These scripts neither approve nor dispatch work.
* Cached test runs record recent flakes. plugin/lib/sampo/runflakes.py reads a bounded seven-day window, and the train holds a disputed result when its isolated probe and combined result disagree. A hold requires investigation. It supplies no green proof.
* plugin/lib/sampo/live.py collects one task snapshot for a Factory report. The report cache checks registry membership and visibility. Steward's labeler builds local examples from task outcomes and explicit duplicate targets. The offline exam preserves latency and counts for a single-label majority diagnostic while withholding the accuracy comparison.

## December 17 UTC · Following a task onto the build

* `python3 scripts/sampo_flow.py --trees` reports `unmerged_now` from two reads of task refs against a pinned build. It cross-checks the open index and shows acceptance discrepancies without printing private review text. A moving branch set invalidates that sample. The older cache inventory is a separate observation.
* The pilot and train check reviews in plugin/lib/sampo/lanepilot.py, train.py and lanes.py. Scheduling reuses one decision for unchanged evidence for up to 30 seconds. The publisher checks the latest brief again. A conflict blocks the affected input. The publisher controls the final branch update under the train and publication locks.
* The runner splits slow classes according to timing history and available workers. Shared test fixtures can stay intact. A tested merge remains in postmerge until the full proof requirements are satisfied. `run.require-proof` checks the environment, exact tree, command, completeness and standing history. The configured integration branch also checks the task-specific merge identity and current lane. These checks serve different purposes.

## December 17 UTC · Delivery evidence

* Run `python3 scripts/sampo_reconcile.py` from a Sampo checkout. This reads the open briefs, cached lane heads and local Git objects. It compares the fork, recorded start and branch paths, simulates merges privately and flags changes during collection. A subject match, clean merge or matching files cannot establish acceptance. Confirm the current tip and ownership before acting.
* A cached clean lane may still hold ignored output. From the integration checkout, `plugin/bin/fm lane preflight T-N` checks the current gaps. A precheck runs the task criteria in the lane. Review and acceptance apply to a particular revision. The train owns publication while its lock is held.
* A live train may have no front test run. Read its postmerge record before counting a delivery. In selfgate.py the base cache reserves the initial replay and shares signed results only while the inputs still agree. Each bounded worker gets its own private state. Both the current tree and merged candidate still undergo their own required checks.
* In cli.py, hunk proof reads the owned paths and the credited parent for repairs predating a clean start. A class selection for a deferred large run can supply mutation evidence only when all changed linked test modules are represented. The later full check remains due.

## December 17 UTC · Live handoffs and CPU sharing

The earlier map is a dated snapshot. Use foreman/build and the actual process revisions for live work. The scheduler can replace itself without replacing existing children. A queued return in serve._run_pool travels with the assignment, original owner and revision. A busy in-place resume is bounded. A branch that lacks an exit stamp remains unreviewed until the scheduler can establish its state. The background plan reader in concerns.py loads briefs outside the writer lock.

* Read `python3 scripts/sampo_flow.py --steps --tests --contracts --inbox --batches`. In merge_cache_now, clean_stage shows the last recorded handoff for each clean entry. Check the task's reviewed and accepted SHA against Git. Read postmerge_now separately. The display grants no approvals.
* core.run_command shares test CPU slots. A plain check delegates admission to each actual check. A genuinely nested runner keeps the parent slot, defaults to a single job and avoids re-acquiring its own slot. New top-level checks use the pool, subject to host and operator limits. plugin/tests/run.py still discovers all modules on broad requests.
* task finish can prove individual changes on changed linked tests when a successful repository check deferred the exact large suite. The complete linked suite is still due. In live mode a close sweep may rely on individual checks while a live verifier owes that exact tip. Three identical interruptions cause a hold. An interruption provides no evidence against the code.
* scripts/sampo_trial.py keeps failure artifacts from disposable trials in a new private folder per failed batch. Files above 20 MiB and symbolic links are skipped. The report names missing sessions, lost launches, malformed rows and whether the ledger was saved. There is no automatic retry or production credit.

## Original snapshot · December 14 UTC

The working checkout was foreman/build at 244425adf7. MASTER.md and docs/map/guide-1.md describe the lifecycle. SAMPO.md names Smith (execution), Rune (prompt evolution), Louhi (exam), Moons (campaign) and Ward (guard). MOONSHOT.md puts experiments behind the generation gate. DESIGN.md prioritizes visibility of running and blocked work.

* The tmux lead is an interactive Claude client. plugin/bin/sampo run is a separate Python scheduler in plugin/lib/sampo/serve.py. It picks briefs, plans missing scope, assigns builder worktrees, watches progress, hands live PIDs and holds to a replacement process and retries held work. lanepilot reviews, train integrates and the CLI closes. smith.py also has a journaled single-request loop. orchestrator/ manages inference separately.
* state/projects/foreman-4a056f holds live task Markdown, indexes, meta.json, ledger.jsonl, decisions, audits, train and postmerge records. .sampo is a versioned snapshot. Context comes from rules, task brief, next action, plan checks, retained lane and bounded resume note. Claude stores transcripts separately. Playbooks and decisions survive sessions.
* Claude CLI uses hosted Opus 5.5 in the sampled lead, Haiku for draft plans and optional tier overrides for workers. models.json includes a two-slot remote Qwen 27B endpoint. local-models-off has been set since Nov 27. The local RTX 5070 Ti has 16 GB. No assumption of free inference.
* Hooks, MCP, Bash and CLI adapters expose tools. workers.py supports remote tests. plugin/tests/run.py shares CPU slots. Tool and hook timing lives in state/events.jsonl, spend in state/spend.jsonl and queue samples in state/logs/run-foreman-4a056f.jsonl. State includes run.lock, run.width and heartbeat-run.json.
* Lane commits undergo audit, affected checks and integration. A merge can await close. Criteria evidence, gate_passed, finish and later sentinel reverify are distinct. Never count a merge alone as proof.

## Repaired paths

The queue records requested model, tier, criteria count and recovery state at launch. The two routing paths now share the escalation rule in lanes.py. The existing run.adaptive and run.require-proof markers are specific to the Sampo state directory. The former enables the compressed planning file list as well as harder-work routing. The latter controls linked completion evidence and compatible full-run reuse. An unchanged planning refusal persists as a brief fingerprint and bounded count. scripts/sampo_pipeline.py adds an offline window report to the existing live status view. See [the pipeline review](PIPELINE.md).

## Current operational boundaries

* A separate keeper can keep the runner alive. A delayed pilot helper can start work even if the interactive lead is stopped. scripts/sampo_paused.py inspects the same-boot saved process set and recognizes additional live launchers before restoration.
* Ordinary single-worker launches use run_serial. Parallel worktrees use run_lane. Both write run_session. A hashed worker key joins the launch and receipt when available. budget.py reads the final envelope or, on a missing result, the matching project transcript. A planner call can serve several tasks and carries one group receipt.
* lanes.py caches the current review round per task in cache/review-rounds.json. The append-only ledger and its archives remain authoritative. The verifier batches ancestry and revert reads. Proof records and ownership checks remain per merge.
* scripts/sampo_flow.py --steps reports delivery, work in progress, launch cohort, tool failures, costs and missing usage. scripts/sampo_quality.py checks historical failures and repairs. scripts/sampo_trial.py exercises disposable CLI fixtures with a stub worker.

## Where test results go

* Smith calls Run._criterion_evidence in plugin/lib/sampo/smith.py. The CLI owns project state. cli._repeat_runs applies worker limits to the criterion command via core._run_bash, including the Cargo path. The recorder emits a machine receipt after writing evidence. An invalid or missing receipt blocks the task. A recorded failure can inform a repair.
* plugin/tests/run.py handles test admission, shared CPU slots, cached results and deadlines. A caller's deadline includes admission. Results distinguish failed and unstarted jobs. Under the selected cache directory, sampo/run-cache holds a rotating CPU journal keyed by the common Git directory, shared by Sampo worktrees.
* scripts/sampo_flow.py --tests adds cost and wait counters by origin. scripts/sampo_pipeline.py counts Smith outcomes in the per-task code/*.events.jsonl files. Neither consumes credentials or starts a worker. The steward labels command reads the existing archived outcomes, with optional lens and use filters.

## Landing and proof, December 15 UTC

A check, a landing, a delivery and removal of a worktree have separate consequences.

* In plugin/lib/sampo/cli.py the done mutation chooses task_verifying or task_done from lanes.close_status. A verifying lane retains evidence and its working files. Only a delivery can publish the deferred commit marker or trigger outcome and child credit.
* In train.py, close_landed and _close check the landing before speculative tests or drafting. _close checks status again after task finish. A close may return success after saving verification evidence. That exit code alone does not authorize the commit phase. Sibling changelog races receive one new dry check of the index.
* In lanes.py, landing_wait reads an optional project-local run.integration-branch. Sampo integrates on foreman/build while main remains the default. The override applies only to delivery. It needs a matching standing merge and a green postmerge record. With run.require-proof it also needs a matching, current whole-suite pass covering the merge. _done_unmerged and cleanup still protect work absent from main.
* An unchanged audit refusal is recorded up to three times. The state under the project's audits/attempts directory stores a digest and count per task and gate. The third refusal emits close_audit_held. A different audit, reason or tip gets a new budget. Automatic preparation cannot grant approval.
* Smith rechecks the promised regression on the before-work snapshot and binds credit to the current command, file contents and modes. Under run.require-proof, each declared proof must reproduce a failure. The runner's complete test footer survives clipping. An interrupted run supplies no positive verdict.
* scripts/sampo_flow.py --trees reports landing_now from the open index, task log markers, refs and postmerge rows. It only reads state. The comparison uses the two Sampo branch names and gives no permission to close or remove work.

## Postmerge proof and feedback

* A runner in lanes._pm_pass owns the oldest pending record. The record's run_at identifies the revision being probed, which may be newer. Release uses that tree to wait for an existing verification. The normal proof store is postmerge/.full.json, bounded to the latest 50 receipts. A complete receipt contains the resolved SHA and tree, command, environment fingerprint and observation time. A reused receipt keeps its source and original time.
* run.integration-branch together with run.require-proof selects whole-batch verification on the committed head. Ordinary projects keep the existing partial and sweep policy. Interrupted strict batches stay pending. The oldest record carries probe_hold, including the retry deadline, head, reason and attempts. The verifier publishes postmerge_probe_retry or postmerge_probe_stalled. Read them with the project ledger or see probe_holds in scripts/sampo_flow.py.
* The runner's first failed invocation carries a run ID. Before cleanup, lanes._pm_first_run reads that specific result and stores bounded test names and exception lines. These are diagnostics. Control flow still uses test status and normal attribution. A resumed worker receives up to 800 characters of the matching failure excerpt.
* The parallel session completion path is serve._run_pool.ended, then land_later and _integrate. Verifying with strong evidence is eligible for review after a successful exit in the assigned lane. When a configured train is required, the direct fast-forward path will not replace it. A direct close still uses the normal task finish and the final status in the brief determines delivery.

## Local inference and scratch as of December 15

* The normal Claude builder inherits its copied environment from serve._session_env. Planning and review use ideas.child_env and the pilot uses ideas.sanitize_env. breaker.child_context applies the alternate-route context setting. breaker.unmetered_model separately controls the planning cap. A private address alone grants no exemption.
* Self-gate and proof copies use core.scratch_tree or core.scratch_dir. Default storage is the private project folder under the cache home. A sidecar lock protects a live copy. Where storage cannot be secured the existing fallback may use temporary storage. Archive and free-space checks remain necessary.
* scripts/sampo_local_eval.py is a separate loopback-only evaluation client. Ollama serves installed weights on demand. The local Basalt 0.7.3 binary and Qwen4 weights were available, with no persistent server running. The temporary test service used a single slot on the RTX 5070 Ti. See LOCAL_EVAL.md. The service was stopped after the trial.

## Small model repair and reservations

In plugin/lib/sampo/smith.py the verification loop records the failure signature and attempt number. On the second identical failure, auto_repair may admit a single search for a small local model. The search event records this before the first candidate check and replay_search restores it. The final verification still runs in the working tree. Explicit search counts take priority. The generator can supply a new proposal or the checker can test two compatible edits together. A failed proposal stays out of the conversation except for its criterion numbers.

In plugin/lib/sampo/budget.py paid evaluation, Moons generation and decline review use reserve or reserve_group. Their common directory under the Sampo state directory is spend-reservations/paid. Admission is serialized briefly. Each child holds a separate locked entry until its result is recorded. The host-wide ledger limits the day, this process limits the command and optional group limits apply across projects or within one. A direct check alone reserves no capacity.

## December 16 UTC · Operator controls and checks

* A lead can read one bounded handoff through `sampo task show ID --lead-brief`. The CLI refuses unsafe command text and overlong output. It preserves the recorded criteria and steps. The planning worker can recover a final JSON object only through the ordinary plan and scope gates. A present plan file takes priority. A single same-conversation correction requires an unmetered direct profile, sufficient context, time and another admitted attempt.
* Python and native agent hooks check a default 10 GiB available-memory floor and a one-minute load ceiling of three per CPU. On Linux they also defer new subagents when full memory stalls exceed 10% over ten seconds. Missing pressure data leaves the other checks active. The operator knobs are `SAMPO_SPAWN_MEM_GB`, `SAMPO_SPAWN_LOAD_PER_CPU` and `SAMPO_MEM_PSI_BAR`. These checks leave existing jobs and the configured builder count alone.
* `sampo budget set` accepts optional project-specific task spending and launch limits. It uses recorded run.build starts for the task, including interrupted sessions. An unknown price blocks another attempt under a dollar cap. Limits affect admission, so a single in-flight run can cross the cumulative threshold. Existing daily and run limits remain in force. `sampo budget lift DATE --day USD --run USD --because WHY` raises those two until the date, when the stored caps return by themselves; `sampo budget lift off` ends it early.
* A full-gate override of zero clears the override. A live batch already landed still owes its postmerge checks. A narrow train cannot discard another runner's selected tests without a matching gate. Slow or unmatched linked commands are never automatically launched a second time.

## December 16 UTC · Publication and measurement boundaries

* In train.py the publication lock coordinates the final proof reads with changelog writers and short branch advances. It stays outside model inference and the long affected suite. A child wave targets big/PARENT with its own checked ref update. Only the final integration can supply trunk evidence.
* The worker pool in workers.py and the local CPU slot in plugin/tests/run.py share a small-run admission budget. Memory checks keep their own time limit. An admission stop reports incomplete and never launches without a permit.
* The cost command joins load_briefs with indexed current and archived events. The historical Claude label denotes the complement of the bounded local attempt log. Use ordered delivery proof for verified throughput.
* From a disposable checkout, scripts/sampo_queue_checks.py SNAPSHOT --scope all reads the open queue and inbox together. It reports the selected, unsupported and unresolved criteria for each ID. Only --run executes rediscovered runner selectors. It writes no task proofs.

## December 16 UTC · Paths recovered from retained work

* Models tagged through modelcard.py use explicit job names from smith.py, models.py and local text callers. A profile exclusion is enforced before cache access. The direct run-plan and workset paths check it before recording an attempted call. docs/hands.md describes the optional tag interface.
* A plain task handoff goes to the existing queue writer. serve._launch_session consumes the matching metadata only after spawn. The request is scoped to the process lifetime and a unique request ID.
* core.no_such_tests checks literal Sampo runner modules. core.first_failures reads the exact run or the console fallback. release.py and train.py use it to explain failures. train._train_times records start, express members and end even for a train that merged nothing.
* control.py records the ledger offset and move in the atomic pin. An authorized writer can finish an interrupted append under lock. watchdog.py requires the matching completed promotion. Read paths never repair the ledger.

## December 16 UTC · Dispatch, experiments and operator signals

* The code under plugin/lib/sampo serves the CLI. In serve.py, SAMPO_RUN_BATCH=1 opts eligible small same-kind and same-priority tasks into shared dispatch after a scope check. The controller charges each requested task to the cap. lanes.py revalidates the individual contracts, changes and proofs before releasing or crediting a member. cli.py exposes observed costs in lane throughput --json. Resume stays with the same serial checkout, model and scope.
* models.py protects optional measurements with an exclusive GPU turn. [smaller.py](SMALLER.md) probes only local chat profiles, checks serving against held-out outcomes, and uses louhi.run_agent for matched Smith trials. The report reads the repository's research/gap.jsonl and project state research/models. The note and smaller_report event live in project state. It does not change the routing defaults.
* Smith can take bounded Python examples from the separate planner and generate a test the worker cannot overwrite. It requires the expected first red before giving the remaining step to the local model. Louhi keeps the independent grade. localruns.py and lane local --stats summarize matched search prefixes, excluding incomplete observations.
* selfcheck.py and steward_stall.py reuse the active brief list. watchdog.py and lanepilot.py distinguish polls from faults. holdscore.py looks one hour past a concern stop. The project measures are avoidable-steers, avoidable-steers-change, false-holds and ignored-holds. The terminal board uses watch.py totals before limiting the number of displayed links.
* In an isolated Sampo worktree use scripts/sampo_lanes.py --replayed --build FULL_COMMIT for an ancestry check. It returns commit pairs and counts, never task completion. The --scope all option on scripts/sampo_queue_checks.py unifies inbox and queue verification selections.

## December 16 UTC · Queue, model and CPU paths

* For a disposable checkout and a read-only Sampo project snapshot, `scripts/sampo_queue_checks.py PROJECT --scope open` discovers named unittest checks including those on worker-held and batched tasks. Discovery imports tests. Only explicit `--run` requests diagnostic execution. Preserve each task's actual command, deadline, ownership, tree and evidence requirements at the acceptance gate.
* `sampo.cpu` and `sampo.cpuforecast` attribute observed CPU to surfaces under a common hours and agent window. Hook timings include process CPU. Asynchronous rows use rotated `cpu.jsonl` files in state. Display sampling is one in ten. `SAMPO_VERB_ID` links outer and child work without saving the CLI arguments. The test runner also tracks spawns and per-class CPU. Budget baselines are in `plugin/data/cpu_budget.json`. `sampo cpu forecast --hours 24 --agents 100 --max 10 --json` reports scope and estimates. `sampo measure cpu-at-100 --window 1 --max 10` needs measured activity.
* The affected-check backtest uses recorded train failure revisions and disposable Git trees. It replays selection only. `sampo check --affected --backtest DAYS` distinguishes covered, missed, and indeterminate cases. Close, sentinel and train retain first failures including those that pass on rerun.
* Purpose routing screens incompatible model profiles before measuring fit or calling a model. Reasoning slots and code execution can have different pins. Card differential trials use a separate explicit generator. The held-out cards report requires paired references within the same project and run. Any extra audit lens remains additive. Steward background work runs in private state and honors opt-outs.
* Smith's local second opinions live in `sampo.council` and `sampo.councilrisk`. The CLI report reads the project ledger. Optional opinions require 8 GiB of available host RAM and honor a higher operator floor. Guard, parse, keep and proof checks stay mandatory. Task hand-offs use `sampo.handover`, project-local links, exact bus recipients and per-delivery receipts. The runner takes a hand only after successful launch. Task closure remains the source of the final outcome.

## December 16 UTC · Combined checks and publication

* In a disposable Sampo checkout with a read-only project snapshot, select the three recovered batches together with `python3 scripts/sampo_queue_checks.py PROJECT --scope open --task T-6772 --task T-6773 --task T-6787 --require-all`. This prints the selection. Add `--run` to exercise the union with two workers. The tool checks runner discovery and preserves deadlines in its report. Individual acceptance commands and deadlines still apply at close. A shared diagnostic cannot close a task.
* [Live publication](live-at-once.md) describes what train.py runs in front, what lanes.py owes behind and how release.py validates the code tree. The smoke ref alone cannot authorize a tool. A broken completion handler refuses the close.
* big.py checks accepted milestone merges when a GIANT closes. foldpage.py, foldpropose.py and foldapply.py separate suggestions from acceptance and application. deferral.py reads conditions and reviews due work. [The Board guide](panels.md) describes the panel kit. The adapter is available to callers. Existing HTTP and browser views remain in place.
* The operator's `sampo safe` writes private checkpoint refs only after file checks. `sampo safe off` releases this project's reboot hold without clearing an independent pause. recover.py scopes the boot note to the project being resumed. These commands do not resume the maintenance hold.

## December 16 UTC · From a runnable check to fresh evidence

* In a disposable checkout with the Sampo project mounted read-only, use `python3 scripts/sampo_queue_checks.py PROJECT --scope open --task T-6782 --task T-6789 --task T-6796 --require-all --run -j 2`. This is a common test run. It leaves assignment and completion untouched. A literal low-priority prefix lowers the combined run. Interactive and machine-specific requirements stay separate.
* `sampo lane why-waiting` groups the last day's recorded launch limits. The reason labels omit command output. Telemetry can be dropped on contention. `sampo next` shares the same merge scan with three checks, leaving the builder-slot read independent.
* A close checks newly added public functions and commands on the task's own changes. wired.py reads the AST and attempts a smaller graph proof before the complete graph. Existing opt-in declarations and logged waivers remain visible. A missing verdict on a relevant change blocks closure. Smith reports how many passing tests remained passing and which exemptions applied.
* The modern Board uses project-scoped images, checks current visibility before cache reuse and suspends streams and polling on hidden tabs. Forge and detailed views remain available. live.py shares one listing within a snapshot. The browser keeps no persistent copy of the served image.
* The generation driver owns its milestone tasks. An unfinished tick resumes before a later round runs. A saved plan digest and new grades protect generation closure. The review summarizes recorded results. The compact vectors have their own lock and offset table. The original JSONL survives conversion. The timer may launch one idle local fill only after its pressure, eligibility and cooldown checks.
* A new install defaults to the sampo directory. An existing foreman installation stays in place. Changing the installation home is a separate operator action. No installed path was changed during this repair.

## December 16 UTC · Priority, receipts and checks

* The driver shares a slot decision between admission and dispatch. Priority tasks are protected during adoption, planning and interrupted folds. Train and acceptance records supply the two express measures. Missing labels leave priority latency unknown.
* A supervised local handoff uses its validated run identity for proof and leases. Task mail keeps its original address. Detached machine work discards inherited session IDs. The plugin fingerprint persists across polls at the same commit. New batches record each independently verified member.
* Comparison preflight and skipped test writing avoid unnecessary starts. Routing uses one historical read and withholds a cheaper probe when reversion history is unavailable. Integration recovery requires a matching staged candidate and rechecks the branch and control pin.

## December 16 UTC · Checks and recovery through eaf156b3d1

* The lane dashboard in lanes.py reports missing finished tips, comparison uncertainty, holds and the verified rate. serve.py derives scopes for eligible large builder tasks under the existing approval checks. train.py and cli.py check retained worktrees before a close and archive eligible untracked ANDON notes. A missing lane field alone proves nothing.
* core.py distinguishes soft pause deadlines, user holds and reboot checkpoints. A timed local pause can lift on the first read after expiry. A busy lock, invalid record, emergency flag or separate checkpoint still holds. The boot manifest for this maintenance session is separate.
* cli.py budgets literal Sampo suite, mod and shape stages independently on default affected runs. One automatic retry after load falls gets a new run ID and repeats only the interrupted stage. The release gate remains independent. Stamped local runner records supply diagnostics directly.
* yardrun.py pins cached benchmark tasks. yardstick.py and measure.py compare eligible matched results. Pilot dispositions and council selection keep uncertain reviews bounded. The active model fallback path in modelup.py respects explicit pins. No provider defaults were changed.
* The test harness in helpers.py isolates the account home. The test_inventories, test_private_sinks and test_state_writes selections reuse the original test classes. e2e_reads.py maps offline probes without invoking the installer or the live host.

## December 16 UTC · Shared checks, local decisions and recovery

* The Board and terminal share the panel feed. Smith consumes the same panel spans, cells and scrolling model. The offline TSX host tests dispatch only.
* The offline Steward exam uses chronological holdouts. Shared evaluation is optional and holds one source out at a time. A measured win, a matching model and exam and a separate current decision are required for eligible intake use. Duplication and triage remain in shadow. Ranking every lead leaves dispatch order intact.
* `sampo select` compares pinned Git candidates with bounded checks and up to four declared examples. Structured examples go through the command guard after decoding. Frozen inputs and current tips must match. A tie can leave no leader. Existing proof and review gates still apply.
* `sampo lane stuck --json` explains returned lanes. `sampo lane recover ID --dry` previews one lane. Three recorded rework events can route to the existing replan ladder. Another landing request may join an exact in-flight train only while its lock and tips still match. It is still awaiting verification.
* From a disposable checkout with an isolated home and a read-only project snapshot, use `python3 scripts/sampo_queue_checks.py SNAPSHOT --scope open --task T-0001 --require-all --failed-log RUNNER_LOG`. Repeat the task option for the original cohort. A dry selection reports all approved methods plus retry IDs and affected briefs. Add `--run` only for a diagnostic. Unmatched jobs, partial logs, skipped controls or incomplete named selections cannot authorize a strict retry. Compare the original and current selections separately before trusting unchanged coverage.
* The opt-in compact hook keeps private same-session saves. `sampo out ID --lines 10-20` and `sampo out ID --grep WORD` use a checked descriptor and redact before selecting any text. Search is bounded and results are limited to 40 lines. Output retrieval is local to the CLI.

## December 16 UTC · Evidence and cost paths through 9b01d18225

* `scripts/sampo_queue_checks.py` can compare the current selection with a saved diagnostic using `--compare-plan PRIOR.json`. `--new-only` selects newly requested methods. The current tree supplies every runnable name. The prior file supplies no commands. Keep separate records when revisions differ.
* `train._map_holds` preserves lane order and the first raised exception in that order. Prefetch runs its full review holds before scheduling a child. `SAMPO_HOLD_JOBS` controls both paths, default four, range one to sixteen. Prefetch serializes under CPU pressure, and cancellation blocks pending checks. Each later child still checks the pause.
* `sampo solving --replay` streams complete ledger lines and reports aggregate overlap with a verified prior fix actually shown in the first observed brief. The source must already have valid proof, remain on the same verification generation and have usable file lists. A 30-path list can be truncated and is excluded. The previous and latest 14 days each use a common complete cohort for all three medians.
* `pilotsig._locked` caps acquisition failures at three and rejects retry after entry. `serve` rechecks the applicable resume budget while it owns the dispatch locks. A hollow return must wait for pilot proof at the requested head. The last in-pool retry uses the existing escalation route. No new hosted model was enabled.
* `lanes.close_archive_kind` is reused during selection, claim and removal. Only a proved merged, done, stale, idle and eligible set can be preserved. Ignored files stay in private audit storage. Other stale untracked work keeps the existing archive reference. Neither path is a general cleanup command.

## December 16 UTC · Controls through c865bf0f37

* scripts/sampo_queue_checks.py accepts --batch-methods N in a disposable checkout. Pair --compare-plan FILE and --newly-covered to select newly complete briefs and any complete subsets that need no extra methods. The second discovery checks the exact union before execution. Command-specific limits still require separate runs.
* An explicit sampo cost --per-lane --save-baseline calibrates builder allowances. SAMPO_LANE_TOKEN_BUDGET=1 adds a session allowance to a brief when available and sends affected native reads to the Python hook. Private builder-meters files retain reply digests and weighted counts. The hook warns once at 80%, holds exploration at 100%, and leaves tests and handoff commands subject to normal controls. At the hold it saves the lane's work as builder-meters/T-N-*.diff, whole files up to 1 MiB, and the lane_token_limit event names the file. The lane_token_limit event feeds cost reports and guarded recovery. Explicit task unblock or merge clears the route.
* The default working set remains pointers. FOREMAN_WORKSET=embed adds screened base excerpts within 24,000 bytes including labels and truncation notices. Sensitive or unknown project status suppresses optional excerpts. One diagnosis for sustained unused capacity is filed by default, with up to three attempts per idle streak; SAMPO_CAPTURE_IDLE=0 turns it off.
* Manual held reruns use the acceptance slots. Nested tests inherit the caller's root paths but use private runner caches. A fix-cost reservation in lanepilot.py precedes a paid repair. A known charge is replayable by stable ID. An interrupted charge of unknown amount blocks another paid attempt.
* Local gate channels, gate test and gate digest provide readiness or aggregated decisions. A read-only scan --gate uses saved findings. It does not launch any scanner. Verification of a damage acknowledgment requires a confirmed write and an intact link, with an independent prior receipt for a short torn tail.

## December 16 UTC · Queue and integration paths through 03b31491f9

* In `plugin/lib/sampo/serve.py`, `_batch` checks landing membership before one commitment-aware ordering. It only short-circuits definite missing plans. The planner still sees incomplete requests. `_runnable_waiting` is an estimate before lane checks. The pool samples it at most once per code-check interval at an unchanged cap. Changes to the cap are still read on every wake.
* `_contract_data` apportions the existing 1,200 and 2,500 character limits across folded requests, with later asks shown separately. `_same_contract` compares ordered step numbers and text, function ownership, explicit dependencies, batch binding and driver at dispatch. Activity and progress markers can change. Smith and the plugin hook use `core.consent_allow`.
* `batch --plan-lanes` previews groups with overlap and prerequisite constraints. `batch --sweep` previews literal sibling edits on tracked files. Applying requires a matching digest and ordinary active task checks in `edit.py`. Both leave proof and review to the usual gates.
* `train.last_land` separates local merge time from the first successful publication after a train. `lane_live` is an observation, never a closure receipt. `callcards.Session` shares the model call ceiling with nested fallback attempts. Steward includes bounded raw text on request and ignores buckets absent from training.
* Factory's organization settings use the registered schema and revision-checked writes. An assigned contributor can offer one structured proposal. A separate authorized browser session sees a diff and can approve or undo it. Current membership, token ancestry and pins are rechecked. The live Board releases drawing buffers when shared images are in use.
* `plugin/tests/bench_pipeline.py` exercises disposable metadata, real CLI calls and Git readback. Its optional comparison is a pre-merge check. `exam hard run --replay` rechecks a recorded session under isolation. The result is explicitly unmeasured and excluded from grades.

## December 16 UTC · Ownership, review and recall through f888f740cf

The full JSON state report shares its post-reconciliation task list with the counts in `foldpage.snapshot`. The fold population includes captured and planned records across lanes, unlike the visible queue and inbox. An open batch holds its members via `core.batched`. Missing and closed hosts release them. Fold proposals are drafts. Applying a built verdict checks the current brief, citation, file content and explicit reader mark before dropping the source. The queue's normal verified completion path remains separate.

`intake --smith-sequence` accepts two to eight ordered, individually checked S/M requests. They remain captured until planned. `code --sequence` takes distinct planned task IDs, a free loopback profile and a shared deadline. The parent keeps one run lock. Each child receives its own verified local handoff, session and lane (`serve.CodeLane`), and each lane is stacked on the step before (`stacked_on`), so a later step sees earlier work that has not landed. The parent takes a step only when its lane holds a new commit and a passing run on record for exactly those files, and stops at the first that does not: that task is given back as it was, its unfinished work on its branch. The review and the land close the built steps, in order. `sampo run --failover code` and `sampo code --task` typed in the main checkout use the same lane, since a plain checkout is refused by the confinement.

Bulk recall in `recall.nearest_done` excludes held-out tasks before indexing requested stems. It counts a term at most once per finished brief. A match is a lead for review. The card retry drain attempts each eligible request once per invocation. The writer receives bounded text while its queue record keeps the full request identity.
