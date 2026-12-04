---
id: T-8900
type: FEATURE
tier: L
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-04T00:58:02Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
rival_at: 2026-12-04T00:58:02Z
rival_split: true
---
# Per-remote concurrency cap for pushes and remote calls
## Raw request
> FEATURE: Per-remote concurrency cap for pushes and remote calls
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: serve.py:2112 runs a thread pool with no per-remote limit; several pushes or API calls to one host at once trip rate limits. @plugin/lib/sampo/serve.py
> DONE-WHEN: concurrent operations against one remote never exceed its cap while other remotes proceed :: python3 plugin/tests/run.py test_serve -k remote_cap
## Interpretation
Reading 1 (chosen): a per-remote concurrency cap on every network git call Sampo makes (push, fetch, pull, ls-remote, clone: release/ship pushes, rune pushes, PR fetches, and the multi-machine fleet claims in claims.py), keyed by the remote's host, shared across processes (lane pilots, runner, ship all run as separate processes), default cap small and env-tunable, so one host never sees more than N at once while other hosts proceed. Reading 2 (ruled out): a thread-pool limit inside serve.py as the capture's line reference says; serve.py no longer has that pool (line 2112 is lane-start code) and the real concurrency is many processes, so an in-process pool cap would not bound anything.
## Assumptions (confidence)
## Acceptance criteria
- [ ] N+1 concurrent callers on one remote host never hold more than the cap (default 2) slots at once, while a second host proceeds unblocked, across threads and separate processes — verify with `python3 plugin/tests/run.py test_remote_cap`
- [ ] core._git and claims.Claims._git take a slot only for network subcommands (push, fetch, pull, ls-remote, clone) keyed by the remote's host (file:// and local paths key by their own name), a local command takes none, and a slot wait past the timeout proceeds and logs rather than hangs — verify with `python3 plugin/tests/run.py test_remote_cap test_claims_remote test_push_scope`
- [ ] SAMPO_REMOTE_CAP sets the cap (0 or off disables it) and a sensitive or FOREMAN_NO_NET run is unchanged; docs name the knob — verify with `python3 plugin/tests/run.py test_remote_cap test_docs`
## Non-goals
## Approach (options → choice → why)
Option 1: one new module (remotecap.py) with a cross-process counting semaphore built from N flock files in a shared state folder, keyed by remote host; core._git and claims.Claims._git wrap network subcommands in it; likely outcome: covers all callers through the two git runners, bounded cost on the hot path because only network subcommands resolve a host. Option 2: use-what-exists: reuse the global agent cap / budget machinery (T-8376, T-7920); likely outcome: those count agents, not hosts, so remote calls to one host stay unbounded. Option 3: do-less: cap only release/rune pushes; fails if: fleet claims and PR fetches still burst one host, which is the multi-machine case. Option 4: in-process threading.Semaphore per host; fails if: separate processes (the usual case) each hold their own semaphore so the real concurrency is unbounded. Choice 1 (80%): cross-process flock semaphore wired into the two git runners covers every caller and survives crashes since the kernel drops flocks on exit.
## Risks and rollback
Risk: a stuck slot holder blocks a host; flocks drop when the process exits and the wait is bounded (proceeds with a logged note), so it degrades to today behavior. Risk: host resolution adds a git call to hot paths; only network subcommands pay it. Rollback: SAMPO_REMOTE_CAP=0 disables it; one new module plus two small wraps, revertable by one merge revert.
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_remote_cap.py first (red): threads and subprocesses contend for one host's slots and a peak counter never exceeds the cap; a second host is not delayed; local git takes no slot; the cap env and off switch  <- CURRENT
2. [ ] Add plugin/lib/sampo/remotecap.py: host_of(remote or url), slot(host) context manager over N flock files in a shared state folder, cap from SAMPO_REMOTE_CAP (default 2), bounded wait that proceeds with a logged note
3. [ ] Wire it into core._git and claims.Claims._git for network subcommands only (resolve the remote URL via git remote get-url when the argument is a remote name), and rune.py push; document the knob in the docs and the env-switch list; run the listed tests and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T16:44:21Z created
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A per-remote-host limit inside `plugin/lib/sampo/serve.py`: every operation that touches a remote (git push, fetch or ls-remote, and `gh`/forge API calls) takes a slot keyed by that remote, waits when the cap is reached, and leaves other remotes unaffected. The cap has a default and is configurable.
- The same limit enforced across all processes on the machine (serve, the CLI, `train.py`, lanes), because rate limits are per account or host, not per Python process. That needs a file-lock semaphore rather than a `threading` one.
- A cap on serve's request handling only: requests that target one remote queue before they occupy a pool worker. This covers HTTP-initiated actions and not background or CLI pushes.
- Rate-limit protection in general, with backoff or retry on 429 and secondary-limit responses. This goes beyond the DONE-WHEN, which asks only for a concurrency cap.
Approaches:
- A shared helper such as `remote_slot(key)` in its own module, wrapping the lowest-level subprocess runners for `git push`/`fetch` and `gh`. It holds N `flock` slot files per key in a user-level state directory, so it covers threads and processes, and the kernel frees slots when a process dies. This…
- An in-process registry in `serve.py`: `dict[key, threading.BoundedSemaphore]` guarded by a lock and acquired around each remote call. It is simplest and meets the named test, but misses pushes made by the CLI and the train.
- A per-remote queue with a dispatcher in front of the `serve.py:2112` pool, submitting a job only when its remote has a free slot. Waiting jobs then never hold workers, at the cost of restructuring how work is submitted.
- Key derivation, whichever limiter is used: resolve the remote name through `git remote get-url --push` and normalise to the host, so SSH, HTTPS and `gh` API calls to one forge share a budget. The alternative is keying on the full repo URL, which does not match the "to one host" context.
Failure modes:
- The pool at `serve.py:2112` may serve HTTP connections, not remote jobs (check this first). Blocking on a semaphore inside a worker then lets one saturated remote fill the pool and stall other remotes and local requests, which breaks "other remotes proceed".
- The key is wrong: `origin` in two repos points to different hosts, or one host appears as `git@host:o/r`, `ssh://`, an HTTPS URL with credentials, or an `insteadOf` alias. `api.github.com` and `github.com` also need to map together, local-path remotes need a rule, and credentials must not end up in…
- A slot is held too long or taken twice: a hung `git push` or credential prompt with no timeout keeps it forever, or an outer operation and its inner `gh` call both acquire the same key and deadlock at cap 1. An existing repo or merge lock held while waiting for a slot can also stall unrelated work.
- The `remote_cap` test passes against the helper alone while real call sites (`train.py`, `lanes.py`, `cli.py`, direct `subprocess` calls) bypass it. The test should drive a real entry point and observe peak concurrency per remote, plus overlap between two remotes.
## Dissent
- [ ] rival reading: The same limit enforced across all processes on the machine (serve, the CLI, `train.py`, lanes), because rate limits are per account or host, not per Python process. That needs a file-lock semaphore rather than a `threading` one.
- [ ] rival reading: A cap on serve's request handling only: requests that target one remote queue before they occupy a pool worker. This covers HTTP-initiated actions and not background or CLI pushes.
- [ ] rival reading: Rate-limit protection in general, with backoff or retry on 429 and secondary-limit responses. This goes beyond the DONE-WHEN, which asks only for a concurrency cap.
- [ ] rival approach: A shared helper such as `remote_slot(key)` in its own module, wrapping the lowest-level subprocess runners for `git push`/`fetch` and `gh`. It holds N `flock` slot files per key in a user-level state directory, so it covers threads and processes, and the kernel frees slots when a process dies. This…
- [ ] rival approach: An in-process registry in `serve.py`: `dict[key, threading.BoundedSemaphore]` guarded by a lock and acquired around each remote call. It is simplest and meets the named test, but misses pushes made by the CLI and the train.
- [ ] rival approach: A per-remote queue with a dispatcher in front of the `serve.py:2112` pool, submitting a job only when its remote has a free slot. Waiting jobs then never hold workers, at the cost of restructuring how work is submitted.
- [ ] rival approach: Key derivation, whichever limiter is used: resolve the remote name through `git remote get-url --push` and normalise to the host, so SSH, HTTPS and `gh` API calls to one forge share a budget. The alternative is keying on the full repo URL, which does not match the "to one host" context.
